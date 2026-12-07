from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class ContractType(str, Enum):
    CDI = "CDI"
    CDD = "CDD"
    STAGE = "Stage"
    ALTERNANCE = "Alternance"
    FREELANCE = "Freelance"
    INTERIM = "Intérim"
    UNKNOWN = "Unknown"

class ExperienceLevel(str, Enum):
    JUNIOR = "Junior (0-2 ans)"
    INTERMEDIATE = "Intermédiaire (2-5 ans)"
    SENIOR = "Senior (5-10 ans)"
    EXPERT = "Expert (10+ ans)"
    UNKNOWN = "Unknown"

class JobDomain(str, Enum):
    IT_DEVELOPMENT = "IT - Développement"
    IT_DATA = "IT - Data & IA"
    IT_DEVOPS = "IT - DevOps/Cloud"
    IT_SECURITY = "IT - Sécurité"
    IT_SUPPORT = "IT - Support/Admin"
    FINANCE = "Finance"
    MARKETING = "Marketing/Communication"
    SALES = "Commercial/Vente"
    HR = "Ressources Humaines"
    LEGAL = "Juridique"
    OPERATIONS = "Operations/Logistique"
    CONSULTING = "Conseil"
    OTHER = "Autre"

class ProcessingStatus(str, Enum):
    RAW = "raw"
    PROCESSING = "processing"
    CLASSIFIED_AUTO = "classified_auto"
    NEEDS_REVIEW = "needs_review"
    VALIDATED = "validated"
    REJECTED = "rejected"

class RawJobOffer(BaseModel):
    """Offre brute après scraping"""
    id: str
    source_url: str
    scraped_at: datetime
    title: str
    company: Optional[str] = None
    description: str
    location: Optional[str] = None
    raw_metadata: Dict[str, Any] = Field(default_factory=dict)

class ClassificationResult(BaseModel):
    """Résultat de classification"""
    domain: JobDomain
    domain_confidence: float = Field(..., ge=0.0, le=1.0)
    
    contract_type: ContractType
    contract_confidence: float = Field(..., ge=0.0, le=1.0)
    
    experience_level: ExperienceLevel
    experience_confidence: float = Field(..., ge=0.0, le=1.0)
    
    key_skills: List[str] = Field(default_factory=list)
    reasoning: str  # Explication du modèle
    
    needs_human_review: bool = False
    review_reasons: List[str] = Field(default_factory=list)

class ExtractedData(BaseModel):
    """Données structurées extraites"""
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "EUR"
    
    remote_policy: Optional[str] = None  # "full", "hybrid", "on-site"
    city: Optional[str] = None
    country: str = "France"
    
    required_skills: List[str] = Field(default_factory=list)
    nice_to_have_skills: List[str] = Field(default_factory=list)
    
    education_level: Optional[str] = None
    languages: List[Dict[str, str]] = Field(default_factory=list)
    
    company_size: Optional[str] = None
    industry: Optional[str] = None

class ProcessedJobOffer(BaseModel):
    """Offre complètement traitée"""
    # Données d'origine
    raw_job: RawJobOffer
    
    # Résultats de classification
    classification: ClassificationResult
    
    # Données extraites
    extracted_data: ExtractedData
    
    # Métadonnées de traitement
    processed_at: datetime = Field(default_factory=datetime.utcnow)
    processing_status: ProcessingStatus
    processing_duration_ms: Optional[float] = None
    
    # Déduplication
    is_duplicate: bool = False
    duplicate_of: Optional[str] = None  # ID de l'offre originale
    similarity_score: Optional[float] = None
    
    # Feedback humain (si présent)
    human_validation: Optional[Dict[str, Any]] = None

class BatchProcessingRequest(BaseModel):
    """Request pour traitement en batch"""
    job_ids: List[str]
    priority: int = Field(default=0, ge=0, le=10)
    callback_url: Optional[str] = None

class BatchProcessingResponse(BaseModel):
    """Response du batch processing"""
    batch_id: str
    total_jobs: int
    status: str
    started_at: datetime
    estimated_completion: Optional[datetime] = None