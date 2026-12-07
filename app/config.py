from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    # Azure OpenAI
    azure_openai_endpoint: str
    azure_openai_key: str
    azure_openai_deployment_name: str = "gpt-4"
    azure_openai_api_version: str = "2024-02-15-preview"
    
    # Azure AI Search
    azure_search_endpoint: str
    azure_search_key: str
    azure_search_index_name: str = "job-offers-index"
    
    # Azure Storage
    azure_storage_connection_string: str
    azure_storage_container_raw: str = "raw-jobs"
    azure_storage_container_processed: str = "processed-jobs"
    
    # Application
    environment: str = "development"
    log_level: str = "INFO"
    confidence_threshold: float = 0.80
    batch_size: int = 10
    
    # Mock mode pour développement local
    use_mock_azure: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    return Settings()