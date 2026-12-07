import json
import logging
from datetime import datetime
from typing import Optional
from app.core.azure_client import azure_clients
from app.models.job_offer import RawJobOffer, ProcessedJobOffer
from app.config import get_settings

logger = logging.getLogger(__name__)

class StorageService:
    """Gestion du stockage dans Azure Blob Storage"""
    
    def __init__(self):
        self.settings = get_settings()
        self.blob_service = azure_clients.blob_storage
    
    async def save_raw_job(self, job: RawJobOffer) -> str:
        """
        Sauvegarde une offre brute.
        Returns: URL du blob
        """
        try:
            container_client = self.blob_service.get_container_client(
                self.settings.azure_storage_container_raw
            )
            
            date_partition = job.scraped_at.strftime("%Y-%m-%d")
            blob_name = f"{date_partition}/{job.id}.json"
            
            blob_client = container_client.get_blob_client(blob_name)
            
            data = job.model_dump_json(indent=2)
            blob_client.upload_blob(
                data, 
                overwrite=True,
                metadata={
                    "job_id": job.id,
                    "scraped_at": job.scraped_at.isoformat(),
                    "source": job.source_url
                }
            )
            
            logger.info(f"Saved raw job {job.id} to blob: {blob_name}")
            return blob_client.url
            
        except Exception as e:
            logger.error(f"Failed to save raw job {job.id}: {e}")
            raise
    
    async def save_processed_job(self, job: ProcessedJobOffer) -> str:
        """Sauvegarde une offre traitée"""
        try:
            container_client = self.blob_service.get_container_client(
                self.settings.azure_storage_container_processed
            )
            
            date_partition = job.processed_at.strftime("%Y-%m-%d")
            blob_name = f"{date_partition}/{job.raw_job.id}.json"
            
            blob_client = container_client.get_blob_client(blob_name)
            
            data = job.model_dump_json(indent=2)
            blob_client.upload_blob(
                data,
                overwrite=True,
                metadata={
                    "job_id": job.raw_job.id,
                    "processed_at": job.processed_at.isoformat(),
                    "status": job.processing_status.value,
                    "needs_review": str(job.classification.needs_human_review)
                }
            )
            
            logger.info(f"Saved processed job {job.raw_job.id}")
            return blob_client.url
            
        except Exception as e:
            logger.error(f"Failed to save processed job: {e}")
            raise
    
    async def get_raw_job(self, job_id: str, date: Optional[datetime] = None) -> Optional[RawJobOffer]:
        """Récupère une offre brute"""
        try:
            container_client = self.blob_service.get_container_client(
                self.settings.azure_storage_container_raw
            )
            
            if date:
                date_partitions = [date.strftime("%Y-%m-%d")]
            else:
                from datetime import timedelta
                date_partitions = [
                    (datetime.utcnow() - timedelta(days=i)).strftime("%Y-%m-%d")
                    for i in range(7)
                ]
            
            for date_partition in date_partitions:
                blob_name = f"{date_partition}/{job_id}.json"
                blob_client = container_client.get_blob_client(blob_name)
                
                if blob_client.exists():
                    data = blob_client.download_blob().readall()
                    return RawJobOffer.model_validate_json(data)
            
            logger.warning(f"Raw job {job_id} not found")
            return None
            
        except Exception as e:
            logger.error(f"Failed to get raw job {job_id}: {e}")
            return None