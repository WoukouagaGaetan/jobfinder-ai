import json
import logging
import re
from typing import Optional
from app.core.azure_client import azure_clients
from app.core.prompt_templates import EXTRACTION_SYSTEM_PROMPT
from app.models.job_offer import RawJobOffer, ExtractedData
from app.config import get_settings

logger = logging.getLogger(__name__)

class DataExtractor:
    """Service d'extraction de données structurées"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client = azure_clients.openai
    
    async def extract(self, job: RawJobOffer) -> ExtractedData:
        """
        Extrait les données structurées d'une offre.
        Stratégie hybride : LLM + Regex
        """
        try:
            logger.info(f"Extracting data from job: {job.id}")
            
            # Pré-extraction regex
            regex_hints = self._regex_pre_extraction(job.description)
            
            # Appel LLM
            user_prompt = f"""Analyse cette offre :

TITRE : {job.title}
DESCRIPTION : {job.description[:2500]}
LOCALISATION : {job.location or "Non spécifié"}

Indices détectés : {json.dumps(regex_hints, ensure_ascii=False)}

Extrais les informations en JSON."""

            response = self.client.chat.completions.create(
                model=self.settings.azure_openai_deployment_name,
                messages=[
                    {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            raw_result = response.choices[0].message.content
            result_dict = json.loads(raw_result)
            
            # Post-processing
            extracted = self._post_process_extraction(result_dict, regex_hints)
            
            logger.info(f"Extracted data for {job.id}: skills={len(extracted.required_skills)}")
            
            return extracted
            
        except Exception as e:
            logger.error(f"Extraction failed for job {job.id}: {e}")
            return self._empty_extraction()
    
    def _regex_pre_extraction(self, text: str) -> dict:
        """Extraction regex de patterns évidents"""
        hints = {}
        
        # Salaire
        salary_patterns = [
            r'(\d{2,3})\s*(?:000|k)\s*€?\s*(?:-|à)\s*(\d{2,3})\s*(?:000|k)\s*€?',
            r'(\d{2,3})\s*k€\s*(?:-|à)\s*(\d{2,3})\s*k€',
        ]
        
        for pattern in salary_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                hints["salary_range"] = match.groups()
                break
        
        # Remote
        if re.search(r'\b(full\s*remote|100%\s*remote|télétravail\s*complet)\b', text, re.IGNORECASE):
            hints["remote_policy"] = "full"
        elif re.search(r'\b(hybrid|télétravail\s*partiel|2-3\s*jours)\b', text, re.IGNORECASE):
            hints["remote_policy"] = "hybrid"
        
        return hints
    
    def _post_process_extraction(self, llm_result: dict, regex_hints: dict) -> ExtractedData:
        """Valide et normalise les données extraites"""
        
        salary_min = llm_result.get("salary_min")
        salary_max = llm_result.get("salary_max")
        
        # Si LLM n'a rien trouvé, utiliser regex
        if not salary_min and "salary_range" in regex_hints:
            try:
                salary_min = float(regex_hints["salary_range"][0]) * 1000
                salary_max = float(regex_hints["salary_range"][1]) * 1000
            except (ValueError, IndexError):
                pass
        
        # Normalisation
        if salary_min and salary_min < 1000:
            salary_min *= 1000
        if salary_max and salary_max < 1000:
            salary_max *= 1000
        
        remote_policy = llm_result.get("remote_policy") or regex_hints.get("remote_policy")
        
        required_skills = [s.strip() for s in llm_result.get("required_skills", []) if s.strip()]
        nice_to_have = [s.strip() for s in llm_result.get("nice_to_have_skills", []) if s.strip()]
        
        return ExtractedData(
            salary_min=salary_min,
            salary_max=salary_max,
            salary_currency=llm_result.get("salary_currency", "EUR"),
            remote_policy=remote_policy,
            city=llm_result.get("city"),
            country=llm_result.get("country", "France"),
            required_skills=required_skills[:20],
            nice_to_have_skills=nice_to_have[:15],
            education_level=llm_result.get("education_level"),
            languages=llm_result.get("languages", []),
            company_size=llm_result.get("company_size"),
            industry=llm_result.get("industry")
        )
    
    def _empty_extraction(self) -> ExtractedData:
        """Extraction vide en cas d'erreur"""
        return ExtractedData()