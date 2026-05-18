# 08 — API FastAPI

Base URL : `http://localhost:8000`

Documentation auto-générée : `http://localhost:8000/docs` (Swagger UI)

## Architecture de l'API

L'API utilise :
- **FastAPI lifespan** (`@asynccontextmanager`) pour initialiser la DB au démarrage
- **BackgroundTasks** pour exécuter le pipeline sans bloquer la réponse HTTP
- **`search_store`** : dict en mémoire `{search_id: {status, job_count, message}}`
  pour le polling du statut du pipeline
- **Dépendance `get_db()`** : session SQLAlchemy async injectée par `Depends()`

## Endpoints

---

### GET /health

Vérification de l'état de l'API.

**Réponse** :
```json
{"status": "ok", "version": "1.0.0"}
```

---

### POST /api/search

Lance le pipeline multi-agents en arrière-plan.

**Body** :
```json
{
  "query": "data scientist alternance",
  "max_jobs": 20,
  "min_score": 0.0
}
```

**Réponse (immédiate)** :
```json
{
  "search_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "job_count": 0,
  "message": "Pipeline démarré"
}
```

Le pipeline s'exécute en arrière-plan. Utiliser `/api/search/{id}/status`
pour suivre la progression.

---

### GET /api/search/{search_id}/status

Polling du statut du pipeline.

**Réponse** :
```json
{
  "search_id": "550e8400-...",
  "status": "running",
  "job_count": 0,
  "message": "Pipeline en cours..."
}
```

Valeurs de `status` :
- `pending` : en attente de démarrage
- `running` : pipeline en cours d'exécution
- `done` : terminé avec succès
- `error` : erreur fatale (détails dans `message`)

**Erreur 404** si `search_id` inconnu.

---

### GET /api/jobs

Liste des offres avec leurs scores.

**Paramètres** :
| Paramètre | Défaut | Description |
|---|---|---|
| `min_score` | `0.0` | Score minimum de filtrage |
| `limit` | `50` | Nombre maximum d'offres retournées |
| `offset` | `0` | Décalage pour la pagination |

**Réponse** :
```json
[
  {
    "id": "uuid",
    "title": "Data Scientist Alternant H/F",
    "company": "Entreprise non precisee",
    "location": "75 - Paris",
    "source": "france_travail",
    "match_score": 52.2,
    "summary": "Bon match sur Python et ML..."
  }
]
```

**Comportement de fallback** : si aucune `JobAnalysis` n'existe (JOIN vide),
retourne toutes les offres triées par `scraped_at DESC` sans score.

---

### GET /api/jobs/{job_id}

Détail complet d'une offre avec son analyse.

**Réponse** :
```json
{
  "id": "uuid",
  "title": "Data Scientist Alternant H/F",
  "company": "Entreprise non precisee",
  "location": "75 - Paris",
  "url": "https://candidat.francetravail.fr/...",
  "source": "france_travail",
  "raw_description": "Texte complet de l'offre...",
  "match_score": 52.2,
  "matching_skills": ["Python", "SQL", "Machine Learning"],
  "missing_skills": ["Spark", "Kafka"],
  "summary": "Bonne correspondance sur les compétences data...",
  "roadmap": "Semaines 1-2 : Apprendre Spark...",
  "cover_letter": "Élève ingénieur à Polytech Lille..."
}
```

**Erreur 404** si `job_id` inconnu.

---

### POST /api/ingest-cv

Upload et ingestion d'un document dans le pipeline RAG.

**Form-data** : champ `file` (multipart/form-data)

Formats acceptés : `.pdf`, `.tex`, `.md`, `.txt`

Le fichier est sauvegardé dans `data/cv/master/` puis ingéré dans ChromaDB.

**Réponse** :
```json
{"message": "Ingested 8 chunks", "file": "nouveau_cv.tex"}
```

**Erreur 400** si le format de fichier n'est pas supporté.

---

### GET /api/stats

Statistiques globales pour le tableau de bord.

**Réponse** :
```json
{
  "total_jobs": 29,
  "analyzed_jobs": 28,
  "avg_score": 35.2,
  "top_matches": [
    {"title": "DATA ANALYST / DATA SCIENTIST", "company": "XXX", "score": 52.2},
    {"title": "Spécialiste Gouvernance Donnée", "company": "XXX", "score": 50.4},
    {"title": "Data analyst - Clichy", "company": "XXX", "score": 50.4}
  ]
}
```

## Modèles Pydantic

```python
class SearchRequest(BaseModel):
    query: str = "data scientist alternance"
    max_jobs: int = 20
    min_score: float = 0.0

class JobSummary(BaseModel):
    id: str
    title: str
    company: str
    location: str
    source: str
    match_score: float | None
    summary: str | None

class JobDetail(JobSummary):
    url: str
    raw_description: str | None
    matching_skills: list[str]
    missing_skills: list[str]
    roadmap: str | None
    cover_letter: str | None
```
