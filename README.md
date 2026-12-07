# Jobfinder : assistant IA de recherche d'emploi sur Azure

Jobfinder centralise des offres d'emploi venues de sources différentes, les nettoie et les classe automatiquement avec un LLM, puis permet de les retrouver en posant une question en langage naturel, par exemple *« une alternance data à Paris en télétravail au-dessus de 35 k€ »*.

Projet réalisé dans le cadre du Master Big Data & IA à ESTIAM Paris (2026).

## Le problème

Les offres arrivent dans des formats hétérogènes (JSON, CSV, texte brut), avec des doublons d'un site à l'autre et des intitulés peu fiables. Trier et filtrer tout ça à la main prend du temps, et les moteurs de recherche classiques comprennent mal une demande formulée comme on la dirait à quelqu'un.

## Ce que fait l'application

| Étape | Ce qui se passe |
|---|---|
| **Import** | Parser multi-format (JSON imbriqué, CSV), traitement unitaire ou par lots |
| **Extraction** | Le LLM extrait les champs structurés (poste, entreprise, contrat, salaire, compétences), avec des regex en secours |
| **Classification** | Classement par domaine (Data & IA, Dev, DevOps/Cloud, Marketing…) et type de contrat, avec un score de confiance |
| **Validation humaine** | Sous le seuil de confiance (0.80 par défaut), l'offre est signalée pour validation manuelle |
| **Déduplication** | Hash pour les doublons exacts, puis similarité vectorielle pour les quasi-doublons |
| **Indexation** | Stockage dans Azure Blob Storage, indexation dans Azure AI Search |
| **Recherche conversationnelle** | Le LLM traduit la question en filtres structurés (domaine, contrat, compétences, salaire minimum), en tenant compte de l'historique de la conversation, puis répond en une phrase |
| **Dashboard** | Statistiques sur les offres indexées |

Quelques choix à noter :

- **Pas d'hallucination de filtres** : le LLM ne peut renvoyer que des valeurs d'une liste fermée, et tout filtre invalide est ignoré côté code.
- **Mode démo sans Azure** : avec `USE_MOCK_AZURE=true`, les services Azure sont simulés. L'application tourne en local sans compte ni clé.

## Architecture

```
React (Vite + Tailwind)
        │  /api/v1
        ▼
FastAPI ── Azure OpenAI ─── extraction, classification, chat
   │
   ├──── Azure AI Search ─── indexation et recherche filtrée
   └──── Azure Blob Storage ─ offres brutes et traitées
```

## Stack

**Backend** : Python, FastAPI, Pydantic, pandas, scikit-learn
**IA & Cloud** : Azure OpenAI, Azure AI Search, Azure Blob Storage
**Frontend** : React, Vite, Tailwind CSS

## Lancer le projet

### Backend

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac / Linux
pip install -r requirements.txt

cp .env.example .env           # USE_MOCK_AZURE=true pour tester sans Azure
uvicorn app.main:app --reload
```

API : http://localhost:8000, documentation interactive : http://localhost:8000/docs

### Frontend

```bash
cd job-classifier-frontend
npm install
npm run dev
```

Application : http://localhost:5173

### Données de test

`data/sample_jobs.json` contient des offres d'exemple à importer depuis la page Upload.

## Principales routes

| Méthode | Route | Rôle |
|---|---|---|
| POST | `/api/v1/jobs/process` | Traiter une offre |
| POST | `/api/v1/jobs/batch/process` | Traiter un lot d'offres |
| POST | `/api/v1/jobs/upload-file` | Importer un fichier JSON / CSV |
| POST | `/api/v1/jobs/chat` | Recherche en langage naturel |
| GET | `/api/v1/jobs/search` | Recherche avec filtres |
| POST | `/api/v1/jobs/{id}/validate` | Validation manuelle d'une offre |
| GET | `/api/v1/jobs/stats` | Statistiques |

## Auteur

**Gaetan Tchanko**, ingénieur Data & IA
[LinkedIn](https://www.linkedin.com/in/gaetan-tchanko-a5492b211/)
