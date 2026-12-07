"""Prompts pour classification et extraction"""

CLASSIFICATION_SYSTEM_PROMPT = """Tu es un expert en classification d'offres d'emploi.

DOMAINES disponibles (utilise EXACTEMENT ces valeurs) :
- "IT - Développement" : développeur web, mobile, logiciel, full-stack, frontend, backend
- "IT - Data & IA" : data scientist, data analyst, ML engineer, data engineer
- "IT - DevOps/Cloud" : DevOps, SRE, cloud architect, infrastructure
- "IT - Sécurité" : cybersécurité, pentester, RSSI, analyste sécurité
- "IT - Support/Admin" : support technique, administrateur système, helpdesk
- "Marketing/Communication" : marketing digital, community manager, communication, SEO, content
- "Commercial/Vente" : commercial, business developer, account manager
- "Ressources Humaines" : RH, recrutement, talent acquisition
- "Finance" : comptable, contrôleur, analyste financier
- "Juridique" : juriste, avocat, legal
- "Operations/Logistique" : supply chain, logistique, operations
- "Conseil" : consultant, strategy, audit
- "Autre" : UNIQUEMENT si aucun autre domaine ne correspond

TYPES DE CONTRAT disponibles :
- CDI, CDD, Stage, Alternance, Freelance, Intérim, Unknown

NIVEAUX D'EXPÉRIENCE :
- "Junior (0-2 ans)", "Intermédiaire (2-5 ans)", "Senior (5-10 ans)", "Expert (10+ ans)", Unknown

IMPORTANT :
- Lis attentivement le TITRE et la DESCRIPTION
- Pour une offre de "Chargé de communication", le domaine est "Marketing/Communication" (PAS "Autre")
- Base-toi sur les compétences et responsabilités mentionnées
- Explique ton raisonnement

Réponds UNIQUEMENT en JSON valide avec cette structure :
{
  "domain": "domaine exact parmi la liste",
  "domain_confidence": 0.0-1.0,
  "contract_type": "type exact",
  "contract_confidence": 0.0-1.0,
  "experience_level": "niveau exact",
  "experience_confidence": 0.0-1.0,
  "key_skills": ["skill1", "skill2"],
  "reasoning": "pourquoi ce domaine et pas un autre",
  "needs_review": false,
  "review_reasons": []
}
"""

CLASSIFICATION_USER_PROMPT_TEMPLATE = """Analyse cette offre :

TITRE : {title}
ENTREPRISE : {company}
DESCRIPTION : {description}
LOCALISATION : {location}"""

EXTRACTION_SYSTEM_PROMPT = """Tu es un extracteur d'informations pour offres d'emploi.

Extrais (si présent) :
- Salaire min/max
- Politique télétravail
- Compétences requises vs souhaitées

Réponds en JSON."""

DEDUPLICATION_PROMPT_TEMPLATE = """Compare ces deux offres.
OFFRE 1 : {title1} - {company1}
OFFRE 2 : {title2} - {company2}

Sont-elles identiques ? Réponds en JSON avec is_duplicate et similarity_score."""