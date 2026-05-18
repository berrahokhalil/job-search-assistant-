# 09 — Base de données SQLite

Fichier : `data/jobs.db`
ORM : SQLAlchemy 2.0 async avec `aiosqlite`
Toutes les colonnes utilisent la syntaxe `Mapped[type]` + `mapped_column()`
(style SQLAlchemy 2.0).

## Schéma

### Table `jobs`

| Colonne | Type SQLAlchemy | Contrainte | Description |
|---|---|---|---|
| `id` | `String(36)` | PK | UUID généré automatiquement |
| `source` | `String(50)` | NOT NULL | `france_travail` \| `test` \| ... |
| `title` | `String(300)` | NOT NULL | Titre du poste |
| `company` | `String(200)` | NOT NULL | Nom de l'entreprise |
| `location` | `String(200)` | nullable | Localisation textuelle |
| `url` | `String(500)` | UNIQUE, NOT NULL | URL de l'offre (clé de déduplication) |
| `raw_description` | `Text` | nullable | Description complète nettoyée du HTML |
| `extracted_skills` | `JSON` | défaut `[]` | Liste de skills extraits par le LLM |
| `contract_type` | `String(50)` | défaut `"alternance"` | Type de contrat |
| `posted_at` | `DateTime` | nullable | Date de publication (depuis l'API) |
| `scraped_at` | `DateTime` | `server_default=func.now()` | Date d'ingestion |
| `is_processed` | `Boolean` | défaut `False` | True après passage dans le pipeline |

### Table `job_analyses`

| Colonne | Type SQLAlchemy | Contrainte | Description |
|---|---|---|---|
| `id` | `String(36)` | PK | UUID généré automatiquement |
| `job_id` | `String(36)` | FK → jobs.id, NOT NULL | Référence à l'offre |
| `match_score` | `Float` | NOT NULL | Score de matching 0-100 |
| `matching_skills` | `JSON` | défaut `[]` | Compétences trouvées dans le profil |
| `missing_skills` | `JSON` | défaut `[]` | Compétences absentes du profil |
| `summary` | `Text` | nullable | Résumé LLM 2 phrases |
| `roadmap` | `Text` | nullable | Plan 6 semaines (si score ≥ 30) |
| `cover_letter` | `Text` | nullable | Lettre de motivation (si score ≥ 50) |
| `adapted_cv_path` | `String(500)` | nullable | Chemin CV LaTeX adapté (fonctionnalité future) |
| `created_at` | `DateTime` | `server_default=func.now()` | Date de création |

### Table `cv_documents`

| Colonne | Type SQLAlchemy | Contrainte | Description |
|---|---|---|---|
| `id` | `String(36)` | PK | UUID généré automatiquement |
| `filename` | `String(300)` | NOT NULL | Nom du fichier source |
| `chunk_id` | `String(200)` | NOT NULL | ID du chunk dans ChromaDB |
| `content` | `Text` | NOT NULL | Contenu textuel du chunk |
| `doc_type` | `String(50)` | NOT NULL | `cv` \| `project` \| `experience` \| `certification` \| `methodology` \| `profile` |
| `source_path` | `String(500)` | nullable | Chemin fichier original dans `data/` |
| `ingested_at` | `DateTime` | `server_default=func.now()` | Date d'ingestion |

## Relations SQLAlchemy

```python
# Dans Job :
analyses: Mapped[list[JobAnalysis]] = relationship(
    "JobAnalysis", back_populates="job", cascade="all, delete-orphan"
)

# Dans JobAnalysis :
job: Mapped[Job] = relationship("Job", back_populates="analyses")
```

```
jobs (1) ──────────────── (N) job_analyses
```

La relation est `cascade="all, delete-orphan"` : supprimer un `Job`
supprime automatiquement ses `JobAnalysis` associées.

## Initialisation

```python
from db import init_db

await init_db()
# → Crée les 3 tables si elles n'existent pas (CREATE TABLE IF NOT EXISTS)
```

## Session async

```python
from db import AsyncSessionLocal

async with AsyncSessionLocal() as session:
    # Requête
    result = await session.execute(select(Job).where(Job.is_processed == False))
    jobs = result.scalars().all()

    # Écriture
    session.add(new_analysis)
    await session.commit()
```

`AsyncSessionLocal` est créé avec `async_sessionmaker(engine, expire_on_commit=False)`.
Le `expire_on_commit=False` évite les erreurs de lazy-loading après commit.

## Requête principale de l'API `/api/jobs`

```python
select(Job, JobAnalysis)
    .outerjoin(JobAnalysis, Job.id == JobAnalysis.job_id)
    .where(JobAnalysis.match_score >= min_score)
    .order_by(desc(JobAnalysis.match_score))
    .offset(offset)
    .limit(limit)
```

L'`outerjoin` retourne aussi les offres sans analyse (score = null).
