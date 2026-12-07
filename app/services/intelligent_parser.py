"""
Parser intelligent qui utilise GPT-4 pour comprendre
n'importe quel format de fichier contenant des offres d'emploi.
"""

import json
import csv
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from app.core.azure_client import azure_clients
from app.models.job_offer import RawJobOffer
from app.config import get_settings
import hashlib

logger = logging.getLogger(__name__)


class IntelligentParser:
    """Parser intelligent multi-format"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client = azure_clients.openai
    
    async def parse_file(self, file_content: str, filename: str) -> List[RawJobOffer]:
        """Parse n'importe quel fichier"""
        logger.info(f"📁 Parsing file: {filename} ({len(file_content)} chars)")
        
        # Détecter le format
        file_format = self._detect_format(filename, file_content)
        logger.info(f"🔍 Detected format: {file_format}")
        
        # Parser selon le format
        if file_format == "json":
            raw_data = await self._parse_json(file_content)
        elif file_format == "csv":
            raw_data = await self._parse_csv(file_content)
        else:
            raw_data = await self._parse_text(file_content)
        
        # Normaliser
        jobs = []
        for idx, data in enumerate(raw_data):
            try:
                job = self._normalize_to_job_offer(data, idx)
                jobs.append(job)
                logger.info(f"  ✅ Job {idx+1}/{len(raw_data)}: {job.title[:50]}...")
            except Exception as e:
                logger.error(f"❌ Failed to normalize entry {idx}: {e}")
                continue
        
        logger.info(f"🎉 Successfully parsed {len(jobs)} jobs from {filename}")
        return jobs
    
    def _detect_format(self, filename: str, content: str) -> str:
        """Détecte le format du fichier"""
        ext = filename.lower().split('.')[-1]
        
        if ext in ['json', 'jsonl']:
            return "json"
        elif ext in ['csv', 'tsv']:
            return "csv"
        
        # Détection par contenu
        content_sample = content[:500].strip()
        if content_sample.startswith('[') or content_sample.startswith('{'):
            return "json"
        elif ',' in content_sample and '\n' in content_sample:
            return "csv"
        
        return "text"
    
    async def _parse_json(self, content: str) -> List[Dict]:
        """Parse JSON avec support des structures imbriquées"""
        try:
            data = json.loads(content)
            logger.info(f"✅ JSON parsed: {type(data)}")
            
            # Si c'est un dict, chercher la clé contenant les offres
            if isinstance(data, dict):
                for key in ['jobs', 'data', 'results', 'offers', 'items']:
                    if key in data and isinstance(data[key], list):
                        logger.info(f"✅ Found jobs in key '{key}': {len(data[key])} items")
                        return data[key]
                
                # Sinon, traiter comme un objet unique
                logger.info("⚠️ Single object, wrapping in list")
                return [data]
            
            # Si c'est déjà une liste
            if isinstance(data, list):
                logger.info(f"✅ Direct array: {len(data)} items")
                return data
            
            return []
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ Invalid JSON: {e}")
            return []
    
    async def _parse_csv(self, content: str) -> List[Dict]:
        """Parse CSV"""
        try:
            lines = content.strip().split('\n')
            delimiter = ',' if ',' in lines[0] else ';'
            reader = csv.DictReader(lines, delimiter=delimiter)
            return list(reader)
        except Exception as e:
            logger.error(f"❌ CSV parsing failed: {e}")
            return []
    
    async def _parse_text(self, content: str) -> List[Dict]:
        """Parse texte brut - simple fallback"""
        return [{"description": content, "title": "Offre importée"}]
    
    def _normalize_to_job_offer(self, data: Dict, index: int) -> RawJobOffer:
        """Normalise en RawJobOffer"""
        
        # Extraire les champs
        title = self._extract_field(data, [
            'title', 'job_title', 'titre', 'poste', 'intitule'
        ])
        
        company = self._extract_field(data, [
            'company', 'company_name', 'entreprise', 'employer'
        ])
        
        description = self._extract_field(data, [
            'description', 'desc', 'details', 'content'
        ])
        
        location = self._extract_field(data, [
            'location', 'lieu', 'ville', 'city'
        ])
        
        source_url = self._extract_field(data, [
            'source_url', 'url', 'link', 'lien'
        ])
        
        # Fallbacks
        if not title:
            title = "Offre sans titre"
        if not description:
            description = self._concatenate_text_fields(data)
        
        # Générer ID
        job_id = self._generate_job_id(data, index)
        
        return RawJobOffer(
            id=job_id,
            source_url=source_url or "imported-file",
            scraped_at=datetime.utcnow(),
            title=title,
            company=company,
            description=description or "Aucune description",
            location=location,
            raw_metadata=data
        )
    
    def _extract_field(self, data: Dict, possible_keys: List[str]) -> Optional[str]:
        """Extrait un champ avec plusieurs tentatives de clés"""
        for key in possible_keys:
            # Test exact
            if key in data and data[key]:
                value = data[key]
                if isinstance(value, str):
                    return value.strip()
                return str(value)
            
            # Test case-insensitive
            for data_key in data.keys():
                if data_key.lower() == key.lower() and data[data_key]:
                    value = data[data_key]
                    if isinstance(value, str):
                        return value.strip()
                    return str(value)
        
        return None
    
    def _concatenate_text_fields(self, data: Dict) -> str:
        """Concatène tous les champs texte"""
        parts = []
        ignored = ['id', 'scraped_at', 'date_posted']
        
        for key, value in data.items():
            if key.lower() in ignored:
                continue
            if isinstance(value, str) and len(value) > 10:
                parts.append(f"{key}: {value}")
        
        return "\n".join(parts) if parts else "Aucune description"
    
    def _generate_job_id(self, data: Dict, index: int) -> str:
        """Génère un ID unique"""
        # Essayer d'utiliser un ID existant
        for key in ['id', 'job_id', 'offer_id']:
            if key in data and data[key]:
                return str(data[key])
        
        # Sinon, hash du contenu
        content = json.dumps(data, sort_keys=True, ensure_ascii=False)
        hash_suffix = hashlib.md5(content.encode()).hexdigest()[:8]
        return f"job-imported-{index}-{hash_suffix}"


# Instance singleton
intelligent_parser = IntelligentParser()