from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File, Query
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
import json
import uuid
import logging

from app.models.job_offer import (
    RawJobOffer, 
    ProcessedJobOffer, 
    ProcessingStatus,
    JobDomain,
    ContractType,
    BatchProcessingRequest,
    BatchProcessingResponse
)
from app.services.classifier import JobClassifier
from app.services.extractor import DataExtractor
from app.services.deduplicator import JobDeduplicator
from app.services.storage import StorageService
from app.services.search import SearchService
from app.services.intelligent_parser import intelligent_parser

logger = logging.getLogger(__name__)

router = APIRouter()

# Services singletons
classifier = JobClassifier()
extractor = DataExtractor()
deduplicator = JobDeduplicator()
storage = StorageService()
search = SearchService()


# ============= HEALTH CHECK =============

@router.get("/health")
async def health_check():
    """🏥 Health check complet du système."""
    from app.core.azure_client import azure_clients
    
    health = azure_clients.health_check()
    
    overall_status = "healthy" if all(
        "healthy" in str(status) for status in health.values()
    ) else "degraded"
    
    return {
        "status": overall_status,
        "services": health,
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }


# ============= STATISTIQUES =============

@router.get("/jobs/stats")
async def get_statistics():
    """📊 Statistiques globales sur les offres traitées."""
    stats = await search.get_statistics()
    return stats


# ============= RECHERCHE CLASSIQUE =============

@router.get("/jobs/search")
async def search_jobs(
    query: Optional[str] = Query(None, description="Full-text search"),
    domain: Optional[JobDomain] = Query(None),
    contract_type: Optional[ContractType] = Query(None),
    skills: Optional[str] = Query(None, description="Comma-separated skills"),
    min_confidence: float = Query(0.0, ge=0.0, le=1.0),
    top: int = Query(10, ge=1, le=100)
):
    """🔍 Recherche d'offres avec filtres avancés."""
    skills_list = skills.split(",") if skills else None
    
    results = await search.search_jobs(
        query=query,
        domain=domain,
        contract_type=contract_type,
        skills=skills_list,
        min_confidence=min_confidence,
        top=top
    )
    
    return results


# ============= RECHERCHE PAR CHAT IA (MÉMOIRE + SUPER PROMPT) =============

# Modèles pour l'historique du chat
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = []

@router.post("/jobs/chat")
async def chat_search(request: ChatRequest):
    """
    🤖 Recherche en langage naturel avec contexte.
    L'IA utilise l'historique de conversation et le Super Prompt pour extraire les filtres.
    """
    try:
        logger.info(f"💬 Chat query: {request.message} (History: {len(request.history)} msgs)")
        
        from app.core.azure_client import azure_clients
        from app.config import get_settings
        settings = get_settings()
        
        # Le "Super Prompt" ultime avec sécurité anti-hallucinations
        system_prompt = """Tu es un expert en analyse de requêtes de recherche d'emploi (Applicant Tracking System).
Ta mission est de traduire la demande d'un utilisateur, exprimée en langage naturel, en un objet JSON strict pour interroger une base de données de recrutement.
Prends en compte l'historique de la conversation pour comprendre le contexte de la question actuelle.

Voici les SEULS paramètres autorisés dans ton JSON final :
- "query" (chaîne) : Mots-clés pour la recherche texte. RÈGLES STRICTES :
    * INCLUS : Nom du poste, localisation (ex: "Paris", "Lyon"), mode de travail ("télétravail", "remote", "hybride").
    * GESTION DES ENTREPRISES : Si l'utilisateur mentionne une catégorie d'entreprises statique et connue (ex: CAC40, GAFAM, Big 4, Startups), remplace ce mot par une liste de noms pertinents (ex: "LVMH, TotalEnergies, Sanofi, L'Oréal"). ATTENTION : Si l'utilisateur demande des critères dynamiques temporels ou financiers (ex: "qui recrutent le plus en ce moment", "qui a le vent en poupe en bourse", "dont l'action a augmenté"), IGNORE totalement cette partie de la requête et ne génère aucun nom d'entreprise pour éviter les informations périmées.
    * EXCLUS TOTALEMENT : Les mots de liaison, pronoms, ou mots génériques (INTERDIT d'utiliser : "cherche", "les", "la", "un", "emploi", "offre", "job", "entreprise", "qui", "paie", "salaire").
- "domain" (chaîne) : Doit être EXACTEMENT l'une de ces valeurs : ["IT - Développement", "IT - Data & IA", "IT - DevOps/Cloud", "Marketing/Communication", "Commercial/Vente", "Ressources Humaines", "Finance", "Autre"].
- "contract_type" (chaîne) : Doit être EXACTEMENT l'une de ces valeurs : ["CDI", "CDD", "Stage", "Alternance", "Freelance"]. (Attention: Si l'utilisateur dit "pas de stage", n'inclus PAS de contrat).
- "skills" (chaîne) : Liste de compétences techniques ou soft skills, séparées par des virgules.
- "min_salary" (nombre) : Salaire minimum ANNUEL en euros. (Ex: "3000€/mois" -> 36000).
- "max_results" (entier) : Nombre de résultats souhaités (défaut: 20, max: 100).

INSTRUCTION FINALE CRITIQUE :
Ne renvoie STRICTEMENT RIEN D'AUTRE que l'objet JSON valide. Pas de texte avant, pas de texte après, pas de balises Markdown.
"""

        # Construction du prompt avec la mémoire (max 4 derniers messages pour ne pas surcharger)
        messages_for_ai = [{"role": "system", "content": system_prompt}]
        
        for msg in request.history[-4:]:
            messages_for_ai.append({"role": msg.role, "content": msg.content})
            
        messages_for_ai.append({"role": "user", "content": request.message})

        # Appel à Azure OpenAI pour générer les filtres
        response = azure_clients.openai.chat.completions.create(
            model=settings.azure_openai_deployment_name,
            messages=messages_for_ai,
            response_format={"type": "json_object"}
        )
        
        # 1. Nettoyage du JSON
        raw_content = response.choices[0].message.content
        if raw_content.startswith("```json"):
            raw_content = raw_content.replace("```json", "").replace("```", "").strip()
        elif raw_content.startswith("```"):
            raw_content = raw_content.replace("```", "").strip()
            
        filters = json.loads(raw_content)
        logger.info(f"🔍 Parsed filters: {filters}")
        
        # 2. Construction sécurisée des paramètres de recherche
        search_params = {}
        if "query" in filters and filters["query"]:
            search_params["query"] = filters["query"]
            
        if "domain" in filters:
            try:
                search_params["domain"] = JobDomain(filters["domain"])
            except ValueError:
                pass # Ignoré si invalide
                
        if "contract_type" in filters:
            try:
                search_params["contract_type"] = ContractType(filters["contract_type"])
            except ValueError:
                pass # Ignoré si invalide
                
        if "skills" in filters and filters["skills"]:
            if isinstance(filters["skills"], str):
                search_params["skills"] = [s.strip() for s in filters["skills"].split(",")]
            elif isinstance(filters["skills"], list):
                search_params["skills"] = filters["skills"]
                
        search_params["top"] = filters.get("max_results", 20)
        
        # Exécution de la recherche
        results = await search.search_jobs(**search_params)
        
        # 3. Filtrage STRICT par salaire si demandé
        if "min_salary" in filters and filters["min_salary"]:
            try:
                min_sal = float(filters["min_salary"])
                results = [
                    r for r in results 
                    if r.get("salary_min") and (float(str(r.get("salary_min")).replace(',', '.')) >= min_sal)
                ]
            except Exception as e:
                logger.error(f"Erreur de filtrage salaire: {e}")
        
        # 4. Générer une réponse humaine conversationnelle
        # On repasse l'historique pour que l'IA réponde avec la bonne continuité
        summary_system = "Tu es un assistant de recherche d'emploi empathique et direct. Réponds en français, sois concis (2 phrases max). Si aucun résultat, dis-le poliment et propose d'élargir."
        summary_messages = [{"role": "system", "content": summary_system}]
        
        for msg in request.history[-2:]: # Juste les 2 derniers pour le ton
            summary_messages.append({"role": msg.role, "content": msg.content})
            
        summary_prompt = f"L'utilisateur vient de dire : '{request.message}'. Avec ses critères, j'ai trouvé {len(results)} offres correspondantes. Fais une phrase courte pour lui annoncer ça."
        summary_messages.append({"role": "user", "content": summary_prompt})

        summary_response = azure_clients.openai.chat.completions.create(
            model=settings.azure_openai_deployment_name,
            messages=summary_messages,

        )
        
        summary = summary_response.choices[0].message.content
        
        return {
            "message": summary,
            "filters_applied": filters,
            "total_results": len(results),
            "results": results[:20] # On limite l'affichage à 20 pour la page web
        }
        
    except Exception as e:
        logger.error(f"❌ Chat search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= TRAITEMENT UNIQUE =============

@router.post("/jobs/process", response_model=ProcessedJobOffer)
async def process_single_job(job: RawJobOffer):
    """🎯 Traitement complet d'une offre."""
    start_time = datetime.utcnow()
    
    try:
        logger.info(f"Processing job: {job.id}")
        
        await storage.save_raw_job(job)
        
        is_duplicate, duplicate_of, similarity = await deduplicator.check_duplicate(job)
        
        if is_duplicate:
            logger.info(f"Job {job.id} is duplicate of {duplicate_of}")
        
        classification = await classifier.classify(job)
        extracted_data = await extractor.extract(job)
        
        if classification.needs_human_review:
            status = ProcessingStatus.NEEDS_REVIEW
        else:
            status = ProcessingStatus.CLASSIFIED_AUTO
        
        processing_duration = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        processed = ProcessedJobOffer(
            raw_job=job,
            classification=classification,
            extracted_data=extracted_data,
            processed_at=datetime.utcnow(),
            processing_status=status,
            processing_duration_ms=processing_duration,
            is_duplicate=is_duplicate,
            duplicate_of=duplicate_of,
            similarity_score=similarity
        )
        
        if not is_duplicate:
            await search.index_job(processed)
        
        await storage.save_processed_job(processed)
        
        logger.info(
            f"Job {job.id} processed in {processing_duration:.0f}ms. "
            f"Status: {status.value}"
        )
        
        return processed
        
    except Exception as e:
        logger.error(f"Failed to process job {job.id}: {e}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


# ============= UPLOAD FICHIER =============

@router.post("/jobs/upload-file")
async def upload_file(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """📤 Upload intelligent de fichier."""
    try:
        content = await file.read()
        
        try:
            text_content = content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                text_content = content.decode('latin-1')
            except Exception:
                raise HTTPException(status_code=400, detail="Encodage non supporté")
        
        logger.info(f"📁 Received file: {file.filename} ({len(text_content)} chars)")
        
        jobs = await intelligent_parser.parse_file(text_content, file.filename)
        
        if not jobs:
            raise HTTPException(status_code=400, detail="Aucune offre détectée")
        
        batch_id = str(uuid.uuid4())
        logger.info(f"✅ Parsed {len(jobs)} jobs (batch: {batch_id})")
        
        for job in jobs:
            await storage.save_raw_job(job)
        
        background_tasks.add_task(_process_bulk_batch, batch_id, jobs)
        
        return {
            "batch_id": batch_id,
            "total_jobs": len(jobs),
            "filename": file.filename,
            "status": "processing",
            "message": f"✅ {len(jobs)} offres détectées et en cours de traitement"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= BATCH PROCESSING =============

@router.post("/jobs/batch/process", response_model=BatchProcessingResponse)
async def process_batch(
    request: BatchProcessingRequest,
    background_tasks: BackgroundTasks
):
    """🚀 Traitement en batch."""
    batch_id = str(uuid.uuid4())
    
    background_tasks.add_task(
        _process_batch_by_ids, batch_id, request.job_ids, request.callback_url
    )
    
    return BatchProcessingResponse(
        batch_id=batch_id,
        total_jobs=len(request.job_ids),
        status="queued",
        started_at=datetime.utcnow()
    )


# ============= VALIDATION HUMAINE =============

@router.post("/jobs/{job_id}/validate")
async def validate_classification(
    job_id: str,
    validated_domain: JobDomain,
    validated_contract: ContractType,
    feedback: Optional[str] = None
):
    """✅ Validation humaine d'une classification."""
    logger.info(f"Human validation for job {job_id}")
    
    return {
        "status": "validated", 
        "job_id": job_id,
        "message": "Classification validée"
    }


# ============= GET JOB BY ID =============

@router.get("/jobs/{job_id}")
async def get_processed_job(job_id: str):
    """Récupère une offre traitée par son ID"""
    try:
        results = await search.search_jobs(query=job_id, top=1)
        if results:
            return results[0]
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============= BACKGROUND WORKERS =============

async def _process_batch_by_ids(batch_id: str, job_ids: List[str], callback_url: Optional[str]):
    """Background worker pour batch par IDs"""
    logger.info(f"Processing batch {batch_id}")
    
    for job_id in job_ids:
        try:
            raw_job = await storage.get_raw_job(job_id)
            if not raw_job:
                continue
            
            classification = await classifier.classify(raw_job)
            extracted_data = await extractor.extract(raw_job)
            is_duplicate, duplicate_of, similarity = await deduplicator.check_duplicate(raw_job)
            
            if is_duplicate:
                continue
            
            status = ProcessingStatus.NEEDS_REVIEW if classification.needs_human_review else ProcessingStatus.CLASSIFIED_AUTO
            
            processed = ProcessedJobOffer(
                raw_job=raw_job,
                classification=classification,
                extracted_data=extracted_data,
                processed_at=datetime.utcnow(),
                processing_status=status,
                is_duplicate=is_duplicate,
                duplicate_of=duplicate_of,
                similarity_score=similarity
            )
            
            await search.index_job(processed)
            await storage.save_processed_job(processed)
            
        except Exception as e:
            logger.error(f"Failed for {job_id}: {e}")
    
    logger.info(f"Batch {batch_id} completed")


async def _process_bulk_batch(batch_id: str, jobs: List[RawJobOffer]):
    """Background worker pour batch d'offres"""
    logger.info(f"🔄 Processing bulk batch {batch_id} with {len(jobs)} jobs")
    
    results = {"processed": 0, "failed": 0, "duplicates": 0, "needs_review": 0}
    
    for job in jobs:
        try:
            classification = await classifier.classify(job)
            extracted_data = await extractor.extract(job)
            is_duplicate, duplicate_of, similarity = await deduplicator.check_duplicate(job)
            
            if is_duplicate:
                results["duplicates"] += 1
                continue
            
            if classification.needs_human_review:
                status = ProcessingStatus.NEEDS_REVIEW
                results["needs_review"] += 1
            else:
                status = ProcessingStatus.CLASSIFIED_AUTO
            
            processed = ProcessedJobOffer(
                raw_job=job,
                classification=classification,
                extracted_data=extracted_data,
                processed_at=datetime.utcnow(),
                processing_status=status,
                is_duplicate=is_duplicate,
                duplicate_of=duplicate_of,
                similarity_score=similarity
            )
            
            await search.index_job(processed)
            await storage.save_processed_job(processed)
            results["processed"] += 1
            
        except Exception as e:
            logger.error(f"❌ Failed for {job.id}: {e}")
            results["failed"] += 1
    
    logger.info(f"🎉 Batch {batch_id} completed: {results}")