import logging
import hashlib
import unicodedata
from typing import List, Optional
from app.core.azure_client import azure_clients
from app.models.job_offer import ProcessedJobOffer, JobDomain, ContractType
from app.config import get_settings

logger = logging.getLogger(__name__)


class SearchService:
    """Gestion de l'indexation et recherche dans Azure AI Search."""
    
    def __init__(self):
        self.settings = get_settings()
        self.search_client = azure_clients.search
    
    async def index_job(self, job: ProcessedJobOffer) -> bool:
        """Indexe une offre traitée dans Azure Search."""
        try:
            document = self._build_document(job)
            
            logger.info(f"📤 Indexing: {document['id']}")
            # DEBUG : Afficher le document complet
            import json
            logger.info(f"📋 Document complet:")
            for key, value in document.items():
             logger.info(f"   {key}: {type(value).__name__} = {repr(value)[:100]}")
            
            result = self.search_client.upload_documents(documents=[document])
            
            if result[0].succeeded:
                logger.info(f"✅ Indexed job {document['id']}")
                return True
            else:
                logger.error(f"❌ Index failed: {result[0].error_message}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Indexing failed: {e}")
            return False
    
    def _build_document(self, job: ProcessedJobOffer) -> dict:
        """Construit le document pour Azure Search avec types corrects."""
        
        # Formatter la date pour Azure Search
        def fmt_date(dt):
            if dt is None:
                return None
            iso = dt.isoformat()
            if not iso.endswith('Z') and '+' not in iso:
                return iso + 'Z'
            return iso
        
        # Convertir les skills en liste de strings propre
        def clean_skills(skills):
            if not skills:
                return []
            result = []
            for s in skills:
                if s and isinstance(s, str) and s.strip():
                    result.append(s.strip())
            return result
        
        # Récupérer le salaire proprement
        def get_salary(value):
            if value is None or value == "" or value == "":
                return None
            try:
                f = float(value)
                return f if f > 0 else None
            except (ValueError, TypeError):
                return None
        
        # Construire le document
        doc = {}
        
        # ID obligatoire
        doc["id"] = str(job.raw_job.id)
        
        # Texte
        if job.raw_job.title:
            doc["title"] = str(job.raw_job.title)
        if job.raw_job.company:
            doc["company"] = str(job.raw_job.company)
        if job.raw_job.description:
            doc["description"] = str(job.raw_job.description)
        if job.raw_job.location:
            doc["location"] = str(job.raw_job.location)
        
        # Classification (strings simples)
        doc["domain"] = str(job.classification.domain.value)
        doc["contract_type"] = str(job.classification.contract_type.value)
        doc["experience_level"] = str(job.classification.experience_level.value)
        
        # Confiance (double)
        if job.classification.domain_confidence is not None:
            doc["domain_confidence"] = float(job.classification.domain_confidence)
        
        # Skills (listes de strings)
        req_skills = clean_skills(job.extracted_data.required_skills)
        key_skills = clean_skills(job.classification.key_skills)
        
        doc["required_skills"] = req_skills
        doc["key_skills"] = key_skills
        
        # Salaire
        sal_min = get_salary(job.extracted_data.salary_min)
        sal_max = get_salary(job.extracted_data.salary_max)
        if sal_min is not None:
            doc["salary_min"] = sal_min
        if sal_max is not None:
            doc["salary_max"] = sal_max
        
        # Remote et city
        if job.extracted_data.remote_policy:
            doc["remote_policy"] = str(job.extracted_data.remote_policy)
        if job.extracted_data.city:
            doc["city"] = str(job.extracted_data.city)
        
        # Dates
        scraped = fmt_date(job.raw_job.scraped_at)
        processed = fmt_date(job.processed_at)
        if scraped:
            doc["scraped_at"] = scraped
        if processed:
            doc["processed_at"] = processed
        
        # Statuts (TOUT en string)
        doc["processing_status"] = str(job.processing_status.value)
        doc["needs_review"] = "true" if job.classification.needs_human_review else "false"
        doc["is_duplicate"] = "true" if job.is_duplicate else "false"
        
        # Texte searchable
        parts = [str(job.raw_job.title or "")]
        if job.raw_job.company:
            parts.append(str(job.raw_job.company))
        if job.raw_job.description:
            parts.append(str(job.raw_job.description)[:500])
        parts.extend(key_skills)
        doc["searchable_text"] = " ".join(parts)
        
        # Hash
        doc["job_hash"] = self._compute_hash(job.raw_job)
        
        return doc
    
    @staticmethod
    def _compute_hash(job) -> str:
        """Hash pour déduplication"""
        title = (job.title or "").lower()
        company = (job.company or "").lower()
        
        title = ''.join(
            c for c in unicodedata.normalize('NFD', title)
            if unicodedata.category(c) != 'Mn'
        )
        company = ''.join(
            c for c in unicodedata.normalize('NFD', company)
            if unicodedata.category(c) != 'Mn'
        )
        
        return hashlib.sha256(f"{title}|{company}".encode()).hexdigest()
    
    async def search_jobs(
        self,
        query: Optional[str] = None,
        domain: Optional[JobDomain] = None,
        contract_type: Optional[ContractType] = None,
        skills: Optional[List[str]] = None,
        min_confidence: float = 0.0,
        top: int = 10
    ) -> List[dict]:
        """Recherche d'offres avec filtres."""
        try:
            filters = []
            
            if domain:
                filters.append(f"domain eq '{domain.value}'")
            if contract_type:
                filters.append(f"contract_type eq '{contract_type.value}'")
            if min_confidence > 0:
                filters.append(f"domain_confidence ge {min_confidence}")
            
            filter_expr = " and ".join(filters) if filters else None
            
            results = self.search_client.search(
                search_text=query if query else "*",
                filter=filter_expr,
                top=top,
                order_by=["processed_at desc"]
            )
            
            result_list = []
            for r in results:
                doc = dict(r)
                doc.pop("@search.score", None)
                doc.pop("@search.highlights", None)
                result_list.append(doc)
            
            logger.info(f"🔍 Found {len(result_list)} results")
            return result_list
            
        except Exception as e:
            logger.error(f"❌ Search failed: {e}")
            return []
    
    async def get_statistics(self) -> dict:
        """Statistiques globales."""
        try:
            total = self.search_client.get_document_count()
            
            results = self.search_client.search(
                search_text="*",
                facets=["domain", "contract_type"],
                top=0
            )
            
            facets = {}
            try:
                raw = results.get_facets()
                if raw:
                    for name, items in raw.items():
                        facets[name] = {
                            str(item["value"]): item["count"]
                            for item in items
                        }
            except Exception:
                pass
            
            return {
                "total_jobs": total,
                "by_domain": facets.get("domain", {}),
                "by_contract": facets.get("contract_type", {}),
                "needs_review_count": 0
            }
            
        except Exception as e:
            logger.error(f"❌ Stats failed: {e}")
            return {
                "total_jobs": 0,
                "by_domain": {},
                "by_contract": {},
                "needs_review_count": 0
            }