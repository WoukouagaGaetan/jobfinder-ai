import json
import logging
from typing import Dict, Any
from app.core.azure_client import azure_clients
from app.core.prompt_templates import (
    CLASSIFICATION_SYSTEM_PROMPT,
    CLASSIFICATION_USER_PROMPT_TEMPLATE
)
from app.models.job_offer import (
    RawJobOffer, 
    ClassificationResult, 
    JobDomain, 
    ContractType, 
    ExperienceLevel
)
from app.config import get_settings
from pydantic import ValidationError

logger = logging.getLogger(__name__)

class JobClassifier:
    """Service de classification intelligente d'offres d'emploi"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client = azure_clients.openai
        self.confidence_threshold = self.settings.confidence_threshold
    
    async def classify(self, job: RawJobOffer) -> ClassificationResult:
        """
        Classifie une offre d'emploi.
        
        Args:
            job: Offre brute à classifier
            
        Returns:
            ClassificationResult avec scores de confiance
        """
        try:
            logger.info(f"Classifying job: {job.id}")
            
            # Construire le prompt
            user_prompt = CLASSIFICATION_USER_PROMPT_TEMPLATE.format(
                title=job.title,
                company=job.company or "Non spécifié",
                description=job.description[:2000],  # Limiter
                location=job.location or "Non spécifié"
            )
            
            # Appel à Azure OpenAI (ou mock)
            response = self.client.chat.completions.create(
                model=self.settings.azure_openai_deployment_name,
                messages=[
                    {"role": "system", "content": CLASSIFICATION_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            # Parser la réponse
            raw_result = response.choices[0].message.content
            logger.debug(f"Raw OpenAI response: {raw_result}")
            
            result_dict = json.loads(raw_result)
            
            # Validation et construction
            classification = self._build_classification_result(result_dict, job)
            
            logger.info(
                f"Job {job.id} classified: {classification.domain} "
                f"(confidence: {classification.domain_confidence:.2f})"
            )
            
            return classification
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            return self._fallback_classification(job, "Invalid JSON response")
        
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return self._fallback_classification(job, f"Validation error: {str(e)}")
        
        except Exception as e:
            logger.error(f"Classification failed for job {job.id}: {e}")
            return self._fallback_classification(job, str(e))
    
    def _build_classification_result(
        self, 
        result_dict: Dict[str, Any],
        job: RawJobOffer
    ) -> ClassificationResult:
        """Construit et valide un ClassificationResult"""
        
        domain_confidence = float(result_dict.get("domain_confidence", 0))
        contract_confidence = float(result_dict.get("contract_confidence", 0))
        experience_confidence = float(result_dict.get("experience_confidence", 0))
        
        needs_review = result_dict.get("needs_review", False)
        review_reasons = result_dict.get("review_reasons", [])
        
        # Règles de validation
        if domain_confidence < self.confidence_threshold:
            needs_review = True
            review_reasons.append(f"Confiance domaine faible ({domain_confidence:.2f})")
        
        if contract_confidence < 0.7:
            needs_review = True
            review_reasons.append(f"Confiance contrat faible ({contract_confidence:.2f})")
        
        if len(job.description) < 100:
            needs_review = True
            review_reasons.append("Description trop courte (<100 chars)")
        
        # Mapping vers enums
        try:
            domain = JobDomain(result_dict["domain"])
        except (KeyError, ValueError):
            domain = JobDomain.OTHER
            needs_review = True
            review_reasons.append("Domaine invalide")
        
        try:
            contract = ContractType(result_dict["contract_type"])
        except (KeyError, ValueError):
            contract = ContractType.UNKNOWN
        
        try:
            experience = ExperienceLevel(result_dict["experience_level"])
        except (KeyError, ValueError):
            experience = ExperienceLevel.UNKNOWN
        
        return ClassificationResult(
            domain=domain,
            domain_confidence=domain_confidence,
            contract_type=contract,
            contract_confidence=contract_confidence,
            experience_level=experience,
            experience_confidence=experience_confidence,
            key_skills=result_dict.get("key_skills", [])[:15],
            reasoning=result_dict.get("reasoning", "")[:500],
            needs_human_review=needs_review,
            review_reasons=review_reasons
        )
    
    def _fallback_classification(
        self, 
        job: RawJobOffer, 
        error_reason: str
    ) -> ClassificationResult:
        """Classification de secours en cas d'erreur"""
        logger.warning(f"Using fallback classification for job {job.id}")
        
        return ClassificationResult(
            domain=JobDomain.OTHER,
            domain_confidence=0.0,
            contract_type=ContractType.UNKNOWN,
            contract_confidence=0.0,
            experience_level=ExperienceLevel.UNKNOWN,
            experience_confidence=0.0,
            key_skills=[],
            reasoning=f"Classification automatique échouée: {error_reason}",
            needs_human_review=True,
            review_reasons=["Erreur système", error_reason]
        )
    
    async def classify_batch(self, jobs: list[RawJobOffer]) -> list[ClassificationResult]:
        """Classifie plusieurs offres"""
        results = []
        for job in jobs:
            result = await self.classify(job)
            results.append(result)
        return results