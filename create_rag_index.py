from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchField,
    SearchFieldDataType,
)
from azure.core.credentials import AzureKeyCredential
import os
from dotenv import load_dotenv

load_dotenv()

endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
key = os.getenv("AZURE_SEARCH_KEY")
index_name = "job-offers-index2"

print(f"🔗 Endpoint: {endpoint}")

client = SearchIndexClient(endpoint=endpoint, credential=AzureKeyCredential(key))

# Supprimer l'ancien index
try:
    client.delete_index(index_name)
    print(f"🗑️  Ancien index supprimé")
except Exception:
    print(f"ℹ️  Pas d'ancien index")

# TOUS les champs avec types EXACTS
fields = [
    # Clé primaire
    SimpleField(name="id", type="Edm.String", key=True, filterable=True),
    
    # Texte searchable
    SearchableField(name="title", type="Edm.String"),
    SearchableField(name="company", type="Edm.String", filterable=True),
    SearchableField(name="description", type="Edm.String"),
    SearchableField(name="location", type="Edm.String", filterable=True),
    
    # Classification
    SimpleField(name="domain", type="Edm.String", filterable=True, facetable=True),
    SimpleField(name="contract_type", type="Edm.String", filterable=True, facetable=True),
    SimpleField(name="experience_level", type="Edm.String", filterable=True, facetable=True),
    SimpleField(name="domain_confidence", type="Edm.Double", filterable=True, sortable=True),
    
    # Skills - IMPORTANT : Collection(Edm.String) pour les listes
    SearchField(name="required_skills", type="Collection(Edm.String)", searchable=True, filterable=True),
    SearchField(name="key_skills", type="Collection(Edm.String)", searchable=True),
    
    # Données extraites
    SimpleField(name="salary_min", type="Edm.Double", filterable=True, sortable=True),
    SimpleField(name="salary_max", type="Edm.Double", filterable=True, sortable=True),
    SimpleField(name="remote_policy", type="Edm.String", filterable=True),
    SimpleField(name="city", type="Edm.String", filterable=True, facetable=True),
    
    # Dates
    SimpleField(name="scraped_at", type="Edm.DateTimeOffset", filterable=True, sortable=True),
    SimpleField(name="processed_at", type="Edm.DateTimeOffset", filterable=True, sortable=True),
    
    # Statuts - tout en String
    SimpleField(name="processing_status", type="Edm.String", filterable=True, facetable=True),
    SimpleField(name="needs_review", type="Edm.String", filterable=True, facetable=True),
    SimpleField(name="is_duplicate", type="Edm.String", filterable=True),
    
    # Recherche et hash
    SearchableField(name="searchable_text", type="Edm.String"),
    SimpleField(name="job_hash", type="Edm.String", filterable=True),
]

index = SearchIndex(name=index_name, fields=fields)

print(f"📋 Création avec {len(fields)} champs...")

try:
    result = client.create_or_update_index(index)
    print(f"\n🎉 Index '{result.name}' créé!")
    print(f"\n📋 Champs:")
    for field in result.fields:
        print(f"   {field.name}: {field.type}")
except Exception as e:
    print(f"\n❌ Erreur: {e}")