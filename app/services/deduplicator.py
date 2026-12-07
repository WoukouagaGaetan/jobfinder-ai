import logging
import hashlib
from typing import Optional, Tuple
from app.core.azure_client import azure_clients
from app.models.job_offer import RawJobOffer
from app.config import get_settings

logger = logging.getLogger(__name__)

class JobDeduplicator:
    """Service de détection de doublons"""
    
    def __init__(self):
        self.settings = get_settings()
        self.openai_client = azure_clients.openai
        self.search_client = azure_clients.search
        self.similarity_threshold = 0.85
    
    async def check_duplicate(
        self, 
        job: RawJobOffer
    ) -> Tuple[bool, Optional[str], float]:
        """
        Vérifie si une offre est un doublon.
        
        Returns:
            (is_duplicate, duplicate_of_id, similarity_score)
        """
        try:
            logger.info(f"Checking duplicates for job: {job.id}")
            
            # Niveau 1 : Hash exact
            exact_match_id = await self._check_exact_hash(job)
            if exact_match_id:
                logger.info(f"Exact hash match found: {exact_match_id}")
                return True, exact_match_id, 1.0
            
            # Niveau 2 : Similarité vectorielle (mockée pour l'instant)
            similar_jobs = await self._vector_similarity_search(job)
            
            if similar_jobs:
                best_match = similar_jobs[0]
                score = best_match.get("@search.score", 0)
                
                if score >= self.similarity_threshold:
                    logger.info(f"Similarity match found: {best_match['id']} (score: {score})")
                    return True, best_match["id"], score
            
            logger.info(f"No duplicate found for job {job.id}")
            return False, None, 0.0
            
        except Exception as e:
            logger.error(f"Duplicate check failed for job {job.id}: {e}")
            return False, None, 0.0
    
    async def _check_exact_hash(self, job: RawJobOffer) -> Optional[str]:
        """Vérifie les doublons exacts via hash"""
        normalized_title = self._normalize_text(job.title)
        normalized_company = self._normalize_text(job.company or "")
        
        hash_input = f"{normalized_title}|{normalized_company}"
        job_hash = hashlib.sha256(hash_input.encode()).hexdigest()
        
        try:
            results = self.search_client.search(
                search_text="",
                filter=f"job_hash eq '{job_hash}'",
                top=1
            )
            
            for result in results:
                if result["id"] != job.id:
                    return result["id"]
        except Exception as e:
            logger.warning(f"Hash search failed: {e}")
        
        return None
    
    async def _vector_similarity_search(self, job: RawJobOffer) -> list:
        logger.info("⚠️ Vector search skipped - no embedding model deployed")
        return []
        """Recherche par similarité vectorielle
        try:
            # Générer embedding
            embedding_text = f"{job.title}\n{job.description[:1000]}"
            
            embedding_response = self.openai_client.embeddings.create(
                model="text-embedding-ada-002",
                input=embedding_text
            )
            
            # Note: En mode mock, ça génère un vecteur aléatoire
            # En production, on utiliserait ce vecteur pour rechercher dans l'index
            
            # Recherche simplifiée pour le mock
            results = self.search_client.search(
                search_text=job.title[:50],  # Recherche textuelle simple
                top=5
            )
            
            filtered = []
            for result in results:
                if result["id"] != job.id:
                    filtered.append(result)
            
            return filtered
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []
    """
    @staticmethod
    def _normalize_text(text: str) -> str:
        """Normalise le texte pour comparaison"""
        import unicodedata
        
        text = text.lower()
        text = ''.join(
            c for c in unicodedata.normalize('NFD', text)
            if unicodedata.category(c) != 'Mn'
        )
        text = ''.join(c if c.isalnum() else ' ' for c in text)
        text = ' '.join(text.split())
        
        return text