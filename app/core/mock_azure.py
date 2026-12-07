"""
Clients Azure MOCKÉS pour développement local sans compte Azure.
À remplacer par les vrais clients quand vous aurez les credentials.
"""

import json
import logging
from typing import List, Dict, Any, Optional
import time
import random

logger = logging.getLogger(__name__)

# ============= MOCK AZURE OPENAI =============

class MockAzureOpenAI:
    """Mock du client Azure OpenAI"""
    
    def __init__(self, api_key: str, api_version: str, azure_endpoint: str):
        self.api_key = api_key
        self.api_version = api_version
        self.azure_endpoint = azure_endpoint
        logger.info("🔧 MOCK Azure OpenAI client créé")
    
    class Chat:
        class Completions:
            @staticmethod
            def create(model: str, messages: List[Dict], temperature: float = 0.1, 
                      max_tokens: int = 800, response_format: Dict = None):
                """Simule un appel à GPT-4"""
                
                # Extraire le prompt utilisateur
                user_message = next((m["content"] for m in messages if m["role"] == "user"), "")
                
                # Simuler une classification basique
                mock_response = MockAzureOpenAI._generate_mock_classification(user_message)
                
                # Simuler latence réseau
                time.sleep(0.3)
                
                class Choice:
                    class Message:
                        content = json.dumps(mock_response, ensure_ascii=False)
                    message = Message()
                
                class Response:
                    choices = [Choice()]
                
                logger.info(f"🤖 Mock OpenAI response: {mock_response.get('domain', 'N/A')}")
                return Response()
        
        completions = Completions()
    
    chat = Chat()
    
    class Embeddings:
        @staticmethod
        def create(model: str, input: str):
            """Simule génération d'embeddings"""
            # Générer un vecteur aléatoire de dimension 1536 (taille d'Ada-002)
            generated_embedding = [random.random() for _ in range(1536)]
            
            class EmbeddingData:
                def __init__(self, emb):
                    self.embedding = emb
            
            class EmbeddingResponse:
                def __init__(self, emb):
                    self.data = [EmbeddingData(emb)]
            
            time.sleep(0.1)
            return EmbeddingResponse(generated_embedding)
    
    embeddings = Embeddings()
    
    class Models:
        @staticmethod
        def list():
            """Simule listing des modèles"""
            return ["gpt-4", "gpt-35-turbo", "text-embedding-ada-002"]
    
    models = Models()
    
    @staticmethod
    def _generate_mock_classification(text: str) -> Dict:
        """Génère une classification mockée basée sur des mots-clés"""
        text_lower = text.lower()
        
        # Détection de domaine par mots-clés
        if any(word in text_lower for word in ["développeur", "developer", "react", "python", "javascript", "full stack", "backend", "frontend"]):
            domain = "IT - Développement"
            confidence = 0.92
        elif any(word in text_lower for word in ["data scientist", "machine learning", "ml", "ia", "data analyst", "deep learning"]):
            domain = "IT - Data & IA"
            confidence = 0.88
        elif any(word in text_lower for word in ["devops", "kubernetes", "docker", "cloud", "sre", "aws", "azure"]):
            domain = "IT - DevOps/Cloud"
            confidence = 0.85
        elif any(word in text_lower for word in ["marketing", "communication", "seo", "community manager"]):
            domain = "Marketing/Communication"
            confidence = 0.87
        elif any(word in text_lower for word in ["commercial", "vente", "sales", "business developer"]):
            domain = "Commercial/Vente"
            confidence = 0.86
        else:
            domain = "Autre"
            confidence = 0.60
        
        # Détection de contrat
        if "cdi" in text_lower:
            contract = "CDI"
            contract_conf = 0.95
        elif "stage" in text_lower:
            contract = "Stage"
            contract_conf = 0.90
        elif "cdd" in text_lower:
            contract = "CDD"
            contract_conf = 0.90
        elif "alternance" in text_lower:
            contract = "Alternance"
            contract_conf = 0.92
        elif "freelance" in text_lower:
            contract = "Freelance"
            contract_conf = 0.88
        else:
            contract = "Unknown"
            contract_conf = 0.50
        
        # Détection d'expérience
        if any(word in text_lower for word in ["junior", "0-2 ans", "débutant", "stagiaire"]):
            experience = "Junior (0-2 ans)"
            exp_conf = 0.85
        elif any(word in text_lower for word in ["3-5 ans", "confirmé", "2-5 ans"]):
            experience = "Intermédiaire (2-5 ans)"
            exp_conf = 0.88
        elif any(word in text_lower for word in ["senior", "5-10 ans", "expert", "lead"]):
            experience = "Senior (5-10 ans)"
            exp_conf = 0.90
        else:
            experience = "Unknown"
            exp_conf = 0.40
        
        # Skills basiques
        skills = []
        skill_keywords = ["python", "react", "node.js", "sql", "docker", "kubernetes", 
                         "aws", "azure", "javascript", "typescript", "java", "flutter",
                         "postgresql", "mongodb", "git", "linux"]
        for skill in skill_keywords:
            if skill in text_lower:
                skills.append(skill.title() if skill != "sql" else "SQL")
        
        # Déterminer si revue nécessaire
        needs_review = confidence < 0.80 or contract_conf < 0.70 or exp_conf < 0.60
        review_reasons = []
        
        if confidence < 0.80:
            review_reasons.append(f"Confiance domaine faible ({confidence:.2f})")
        if contract_conf < 0.70:
            review_reasons.append(f"Confiance contrat faible ({contract_conf:.2f})")
        if exp_conf < 0.60:
            review_reasons.append(f"Confiance expérience faible ({exp_conf:.2f})")
        
        return {
            "domain": domain,
            "domain_confidence": confidence,
            "contract_type": contract,
            "contract_confidence": contract_conf,
            "experience_level": experience,
            "experience_confidence": exp_conf,
            "key_skills": skills[:10],
            "reasoning": f"Classification basée sur détection de mots-clés. Domaine détecté: {domain}. Mots-clés trouvés pour le contrat: {contract}.",
            "needs_review": needs_review,
            "review_reasons": review_reasons,
            # Pour l'extraction (si le prompt demande d'autres choses)
            "salary_min": None,
            "salary_max": None,
            "salary_currency": "EUR",
            "remote_policy": "hybrid" if "télétravail" in text_lower or "remote" in text_lower else None,
            "city": None,
            "country": "France",
            "required_skills": skills[:7],
            "nice_to_have_skills": skills[7:12] if len(skills) > 7 else [],
            "education_level": None,
            "languages": [],
            "company_size": None,
            "industry": None
        }


# ============= MOCK BLOB STORAGE =============

class MockBlobServiceClient:
    """Mock du Blob Storage"""
    
    # Stockage partagé entre toutes les instances (simulation)
    _shared_storage: Dict[str, Dict[str, Any]] = {}
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        logger.info("🔧 MOCK Blob Storage client créé")
    
    @classmethod
    def from_connection_string(cls, connection_string: str):
        return cls(connection_string)
    
    def get_container_client(self, container_name: str):
        if container_name not in MockBlobServiceClient._shared_storage:
            MockBlobServiceClient._shared_storage[container_name] = {}
        
        return MockContainerClient(
            container_name, 
            MockBlobServiceClient._shared_storage[container_name]
        )
    
    def list_containers(self, max_results: int = None):
        containers = list(MockBlobServiceClient._shared_storage.keys())
        if max_results:
            containers = containers[:max_results]
        return [{"name": name} for name in containers]


class MockContainerClient:
    """Mock du Container Client"""
    
    def __init__(self, name: str, storage: Dict):
        self.name = name
        self._storage = storage
    
    def exists(self) -> bool:
        return True
    
    def create_container(self):
        logger.info(f"📦 Mock container créé: {self.name}")
    
    def get_blob_client(self, blob_name: str):
        return MockBlobClient(blob_name, self._storage)


class MockBlobClient:
    """Mock du Blob Client"""
    
    def __init__(self, name: str, storage: Dict):
        self.name = name
        self._storage = storage
        self.url = f"https://mockaccount.blob.core.windows.net/{name}"
    
    def upload_blob(self, data: str, overwrite: bool = True, metadata: Dict = None):
        self._storage[self.name] = {
            "data": data,
            "metadata": metadata or {}
        }
        logger.info(f"📤 Mock blob uploaded: {self.name}")
    
    def download_blob(self):
        class MockDownload:
            def __init__(self, data):
                self._data = data
            
            def readall(self):
                if isinstance(self._data, str):
                    return self._data.encode('utf-8')
                return self._data
        
        if self.name in self._storage:
            return MockDownload(self._storage[self.name]["data"])
        raise Exception(f"Blob {self.name} not found")
    
    def exists(self) -> bool:
        return self.name in self._storage


# ============= MOCK SEARCH CLIENT =============

class MockSearchClient:
    """Mock d'Azure AI Search"""
    
    # Documents partagés entre instances
    _shared_documents: List[Dict] = []
    
    def __init__(self, endpoint: str, index_name: str, credential):
        self.endpoint = endpoint
        self.index_name = index_name
        logger.info("🔧 MOCK Search client créé")
    
    def upload_documents(self, documents: List[Dict]):
        for doc in documents:
            # Remplacer si existe, sinon ajouter
            existing_idx = next(
                (i for i, d in enumerate(MockSearchClient._shared_documents) 
                 if d.get("id") == doc.get("id")), 
                None
            )
            if existing_idx is not None:
                MockSearchClient._shared_documents[existing_idx] = doc
            else:
                MockSearchClient._shared_documents.append(doc)
        
        logger.info(f"📊 Mock: {len(documents)} documents indexés (total: {len(MockSearchClient._shared_documents)})")
        
        class Result:
            succeeded = True
            error_message = None
        
        return [Result() for _ in documents]
    
    def search(self, search_text: str = None, filter: str = None, 
               top: int = 10, order_by: List[str] = None, 
               vector_queries: List = None, facets: List[str] = None):
        """Recherche mockée simple"""
        
        results = MockSearchClient._shared_documents.copy()
        
        # Filtrage basique
        if filter and " eq " in filter:
            try:
                parts = filter.split(" eq ")
                field = parts[0].strip()
                value = parts[1].strip("'\"")
                results = [d for d in results if str(d.get(field)) == value]
            except Exception as e:
                logger.warning(f"Filter parsing failed: {e}")
        
        # Recherche textuelle basique
        if search_text and search_text != "*" and search_text.strip():
            search_lower = search_text.lower()
            results = [
                d for d in results 
                if search_lower in d.get("title", "").lower() 
                or search_lower in d.get("description", "").lower()
                or search_lower in str(d.get("key_skills", [])).lower()
            ]
        
        # Limiter résultats
        results = results[:top]
        
        # Ajouter score mock
        for r in results:
            r["@search.score"] = 0.85 + random.random() * 0.15
        
        logger.info(f"🔍 Mock search: {len(results)} résultats")
        
        return results
    
    def get_document_count(self) -> int:
        return len(MockSearchClient._shared_documents)
    
    def get_facets(self):
        """Facets mockés"""
        facets = {}
        
        # Compter par domaine
        domain_counts = {}
        for doc in MockSearchClient._shared_documents:
            domain = doc.get("domain", "Unknown")
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
        
        facets["domain"] = [{"value": k, "count": v} for k, v in domain_counts.items()]
        
        return facets


# ============= MOCK CREDENTIAL =============

class MockAzureKeyCredential:
    """Mock credential"""
    def __init__(self, key: str):
        self.key = key