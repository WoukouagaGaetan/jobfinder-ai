import os
import logging
from typing import Optional
from app.config import get_settings
from openai import AzureOpenAI
from azure.storage.blob import BlobServiceClient
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
logger = logging.getLogger(__name__)

class AzureClientManager:
    """
    Gestion centralisée des clients Azure.
    Utilise les mocks si USE_MOCK_AZURE=true
    """
    
    _instance: Optional['AzureClientManager'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self.settings = get_settings()
        self._openai_client = None
        self._blob_service = None
        self._search_client = None
        self._initialized = True
        
        # Déterminer si on utilise les mocks
        self.use_mock = self.settings.use_mock_azure or os.getenv("USE_MOCK_AZURE", "").lower() == "true"
        
        if self.use_mock:
            logger.warning("⚠️  MODE MOCK ACTIVÉ - Utilisation de clients Azure simulés")
        else:
            logger.info("✅ MODE PRODUCTION - Utilisation de vrais clients Azure")
    
    @property
    def openai(self):
        """Client Azure OpenAI (ou mock)"""
        if self._openai_client is None:
            if self.use_mock:
                from app.core.mock_azure import MockAzureOpenAI
                self._openai_client = MockAzureOpenAI(
                    api_key=self.settings.azure_openai_key,
                    api_version=self.settings.azure_openai_api_version,
                    azure_endpoint=self.settings.azure_openai_endpoint
                )
            else:
                from openai import AzureOpenAI
                self._openai_client = AzureOpenAI(
                    api_key=self.settings.azure_openai_key,
                    api_version=self.settings.azure_openai_api_version,
                    azure_endpoint=self.settings.azure_openai_endpoint
                )
            logger.info("Azure OpenAI client créé")
        return self._openai_client
    
    @property
    def blob_storage(self):
        """Client Azure Blob Storage (ou mock)"""
        if self._blob_service is None:
            if self.use_mock:
                from app.core.mock_azure import MockBlobServiceClient
                self._blob_service = MockBlobServiceClient.from_connection_string(
                    self.settings.azure_storage_connection_string
                )
            else:
                from azure.storage.blob import BlobServiceClient
                self._blob_service = BlobServiceClient.from_connection_string(
                    self.settings.azure_storage_connection_string
                )
            
            self._ensure_containers_exist()
            logger.info("Azure Blob Storage client créé")
        return self._blob_service
    
    @property
    def search(self):
        """Client Azure AI Search (ou mock)"""
        if self._search_client is None:
            if self.use_mock:
                from app.core.mock_azure import MockSearchClient, MockAzureKeyCredential
                self._search_client = MockSearchClient(
                    endpoint=self.settings.azure_search_endpoint,
                    index_name=self.settings.azure_search_index_name,
                    credential=MockAzureKeyCredential(self.settings.azure_search_key)
                )
            else:
                from azure.search.documents import SearchClient
                from azure.core.credentials import AzureKeyCredential
                self._search_client = SearchClient(
                    endpoint=self.settings.azure_search_endpoint,
                    index_name=self.settings.azure_search_index_name,
                    credential=AzureKeyCredential(self.settings.azure_search_key)
                )
            logger.info("Azure AI Search client créé")
        return self._search_client
    
    def _ensure_containers_exist(self):
        """Crée les containers Blob si nécessaire"""
        for container_name in [
            self.settings.azure_storage_container_raw,
            self.settings.azure_storage_container_processed
        ]:
            try:
                container_client = self._blob_service.get_container_client(container_name)
                if not container_client.exists():
                    container_client.create_container()
                    logger.info(f"Container créé: {container_name}")
            except Exception as e:
                logger.warning(f"Container {container_name} check failed: {e}")
    
    def health_check(self) -> dict:
        """Vérifie la santé de toutes les connexions"""
        health = {
            "openai": "unknown",
            "blob_storage": "unknown",
            "search": "unknown",
            "mode": "mock" if self.use_mock else "production"
        }
        
        # Test OpenAI
        try:
            self.openai.models.list()
            health["openai"] = "healthy"
        except Exception as e:
            health["openai"] = f"unhealthy: {str(e)[:50]}"
        
        # Test Blob Storage
        try:
            list(self.blob_storage.list_containers())
            health["blob_storage"] = "healthy"
        except Exception as e:
            health["blob_storage"] = f"unhealthy: {str(e)[:50]}"
        
        # Test Search
        try:
            self.search.get_document_count()
            health["search"] = "healthy"
        except Exception as e:
            health["search"] = f"unhealthy: {str(e)[:50]}"
        
        return health

# Singleton instance
azure_clients = AzureClientManager()