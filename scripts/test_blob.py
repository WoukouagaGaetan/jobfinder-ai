from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")

try:
    blob_service = BlobServiceClient.from_connection_string(connection_string)
    
    # Lister les containers
    containers = list(blob_service.list_containers())
    
    print(f"✅ Connexion réussie!")
    print(f"📦 Containers trouvés: {len(containers)}")
    for container in containers:
        print(f"   - {container['name']}")
    
except Exception as e:
    print(f"❌ Erreur: {e}")