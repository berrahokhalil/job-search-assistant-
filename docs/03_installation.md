# 03 — Guide d'installation

## Prérequis système

| Outil | Version minimum | Vérification |
|---|---|---|
| Python | 3.12+ | `python --version` |
| uv | 0.11+ | `uv --version` |
| Ollama | 0.23+ | `ollama --version` |
| Docker | 29+ | `docker --version` (optionnel) |
| Git | 2.40+ | `git --version` |

## Installation pas à pas

### 1. Cloner le projet

```bash
git clone https://github.com/berrahokhalil/job-search-assistant
cd job-search-assistant
```

### 2. Installer les dépendances Python

```bash
uv sync
```

Cette commande installe automatiquement tous les packages définis
dans `pyproject.toml` dans un environnement virtuel isolé (`.venv/`).

### 3. Télécharger les modèles Ollama

```bash
ollama pull llama3.1:8b       # LLM principal (~4.9 GB)
ollama pull nomic-embed-text  # Embeddings Ollama (~274 MB)
```

> **Note** : si `GROQ_API_KEY` est configuré dans `.env`,
> Ollama n'est utilisé que pour les embeddings — le LLM appelle Groq.
> Dans ce cas, seul `nomic-embed-text` est obligatoire.
> En pratique, le système utilise `all-MiniLM-L6-v2` via
> sentence-transformers (téléchargé automatiquement au premier run).

### 4. Configurer les variables d'environnement

```bash
cp .env.example .env
```

Éditez `.env` avec vos credentials (voir `docs/04_configuration.md`).

### 5. Créer les tables SQLite

Les tables sont créées automatiquement au démarrage de l'API via
`init_db()` dans le lifespan FastAPI. Pour les créer manuellement :

```bash
PYTHONPATH=. uv run python -c "
import asyncio
from db import init_db
asyncio.run(init_db())
print('Tables créées.')
"
```

### 6. Ingérer les documents dans le RAG

```bash
PYTHONPATH=. uv run python scripts/test_rag.py
```

Cette commande indexe tous les fichiers du dossier `data/`
dans ChromaDB (146 chunks au total pour le profil de base).

### 7. Lancer l'application

```bash
# Terminal 1 — API FastAPI (port 8000)
PYTHONPATH=. uv run uvicorn api.main:app --reload --port 8000

# Terminal 2 — Interface Streamlit (port 8501)
uv run streamlit run ui/app.py --server.port 8501
```

Ouvrez `http://localhost:8501` dans votre navigateur.

### 8. (Optionnel) Lancer avec Docker

```bash
docker compose up -d
# Interface disponible sur http://localhost:8501
# API disponible sur http://localhost:8000
```

## Commandes Make disponibles

```bash
make install     # uv sync
make dev-api     # uvicorn api.main:app --reload
make dev-ui      # streamlit run ui/app.py
make ingest-cv   # ingestion RAG
make test        # pytest tests/
make docker-up   # docker compose up -d
```

## Vérification de l'installation

```bash
# Tester la connexion LLM
PYTHONPATH=. uv run python -c "
from agents import get_llm
llm = get_llm()
resp = llm.invoke('Réponds juste: OK')
print(resp.content)
"

# Tester le RAG
PYTHONPATH=. uv run python scripts/test_rag.py

# Tester le pipeline complet (2 offres mock)
PYTHONPATH=. uv run python scripts/test_orchestrator.py
```
