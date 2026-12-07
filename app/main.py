from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import router
from app.config import get_settings
import logging
from logging.handlers import RotatingFileHandler
import sys

# ============= LOGGING SETUP =============

def setup_logging():
    """Configuration du logging"""
    settings = get_settings()
    
    # Format
    log_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler (avec couleurs si possible)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(log_format)
    
    # File handler (rotating)
    try:
        file_handler = RotatingFileHandler(
            'app.log',
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setFormatter(log_format)
        handlers = [console_handler, file_handler]
    except Exception as e:
        print(f"⚠️  Couldn't create file handler: {e}")
        handlers = [console_handler]
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.log_level))
    
    # Supprimer les handlers existants
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Ajouter nos handlers
    for handler in handlers:
        root_logger.addHandler(handler)
    
    # Réduire le niveau de logs pour les libs tierces
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("azure").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)

setup_logging()
logger = logging.getLogger(__name__)

# ============= FASTAPI APP =============

app = FastAPI(
    title="JobClassifier AI",
    description="""
    🤖 **Backend intelligent pour classification automatique d'offres d'emploi**
    
    Ce système utilise Azure AI pour :
    - Classifier automatiquement les offres par domaine, type de contrat, niveau d'expérience
    - Extraire les données structurées (salaire, compétences, etc.)
    - Détecter les doublons
    - Indexer pour recherche avancée
    
    **Mode actuel** : MOCK (développement local sans Azure)
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ============= CORS (UNE SEULE FOIS) =============

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite dev server
        "http://localhost:3000",  # Alternative React port
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============= ROUTES =============

app.include_router(router, prefix="/api/v1", tags=["jobs"])

# ============= EVENTS =============

@app.on_event("startup")
async def startup_event():
    """Initialisation au démarrage"""
    logger.info("=" * 60)
    logger.info("🚀 JobClassifier AI starting up...")
    logger.info("=" * 60)
    
    settings = get_settings()
    logger.info(f"📋 Environment: {settings.environment}")
    logger.info(f"📋 Log level: {settings.log_level}")
    logger.info(f"📋 Use mock Azure: {settings.use_mock_azure}")
    
    # Health check des services Azure
    from app.core.azure_client import azure_clients
    logger.info("🏥 Checking Azure services health...")
    health = azure_clients.health_check()
    
    for service, status in health.items():
        emoji = "✅" if "healthy" in str(status) else "❌"
        logger.info(f"{emoji} {service}: {status}")
    
    logger.info("=" * 60)
    logger.info("✨ Server ready!")
    logger.info("📚 Documentation: http://localhost:8000/docs")
    logger.info("🎨 Frontend: http://localhost:5173")
    logger.info("=" * 60)

@app.on_event("shutdown")
async def shutdown_event():
    """Nettoyage à l'arrêt"""
    logger.info("👋 JobClassifier AI shutting down...")

# ============= ROOT ENDPOINT =============

@app.get("/", tags=["root"])
async def root():
    """Endpoint racine avec infos système"""
    settings = get_settings()
    
    return {
        "service": "JobClassifier AI",
        "version": "1.0.0",
        "status": "running",
        "mode": "mock" if settings.use_mock_azure else "production",
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc"
        },
        "endpoints": {
            "process_job": "POST /api/v1/jobs/process",
            "search_jobs": "GET /api/v1/jobs/search",
            "statistics": "GET /api/v1/jobs/stats",
            "health": "GET /api/v1/health"
        },
        "cors": {
            "enabled": True,
            "allowed_origins": [
                "http://localhost:5173",
                "http://localhost:3000"
            ]
        }
    }

# ============= MAIN (pour lancement direct) =============

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )