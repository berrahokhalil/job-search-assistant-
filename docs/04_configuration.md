# 04 — Configuration

Toutes les variables sont chargées depuis le fichier `.env`
via `pydantic-settings` dans `config.py`.
La classe `Settings` hérite de `BaseSettings` et valide chaque variable
au démarrage.

## Variables d'environnement

### LLM

| Variable | Défaut | Description |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | URL du serveur Ollama |
| `OLLAMA_MODEL` | `llama3.1:8b` | Modèle LLM principal |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Modèle d'embeddings Ollama |
| `GROQ_API_KEY` | *(vide)* | Clé Groq — si remplie, active le fallback cloud |

> **Logique de fallback LLM** (`agents/__init__.py:get_llm()`) :
> si `GROQ_API_KEY` est non-vide, le système utilise
> `ChatGroq(model="llama-3.1-8b-instant")` au lieu de
> `ChatOllama(model=settings.ollama_model)`.
> Groq est ~50× plus rapide (1s vs 49s/requête) mais nécessite
> une connexion internet et envoie les données à Groq Inc.

### APIs de scraping

| Variable | Description | Obtention |
|---|---|---|
| `FRANCE_TRAVAIL_CLIENT_ID` | Client ID OAuth2 | francetravail.io → Mon application |
| `FRANCE_TRAVAIL_CLIENT_SECRET` | Secret OAuth2 | francetravail.io → Mon application |

> **Activer l'API** : sur francetravail.io, créer une application
> et ajouter le scope **"Offres d'emploi v2"** (`api_offresdemploiv2`).
> Limite de taux : 10 appels/seconde (le code applique 150ms de délai).

### Stockage

| Variable | Défaut | Description |
|---|---|---|
| `CHROMA_PERSIST_DIR` | `./data/chroma_db` | Dossier ChromaDB (créé automatiquement) |
| `DATABASE_URL` | `sqlite+aiosqlite:///./data/jobs.db` | URL SQLite async |

### Application

| Variable | Défaut | Description |
|---|---|---|
| `LOG_LEVEL` | `INFO` | Niveau de logs (DEBUG/INFO/WARNING/ERROR/CRITICAL) |
| `API_HOST` | `0.0.0.0` | Hôte FastAPI |
| `API_PORT` | `8000` | Port FastAPI |

## Propriétés calculées (`config.py`)

Ces propriétés sont calculées automatiquement par pydantic `@computed_field` :

```python
settings.use_groq_fallback  # bool — True si GROQ_API_KEY non-vide
settings.chroma_dir_path    # Path — vers data/chroma_db/
settings.data_dir           # Path — vers data/
```

## Validators automatiques

- `OLLAMA_BASE_URL` : le slash final est supprimé (`rstrip("/")`)
- `CHROMA_PERSIST_DIR` : le dossier est créé s'il n'existe pas (`mkdir(parents=True)`)
- `LOG_LEVEL` : validé contre `{DEBUG, INFO, WARNING, ERROR, CRITICAL}`

## Exemple de fichier `.env`

```ini
# LLM — choisir l'un ou l'autre
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx

# France Travail API (obligatoire pour le scraping)
FRANCE_TRAVAIL_CLIENT_ID=PAR_xxxxxxxxxxxxxxxxxxxxxxxx
FRANCE_TRAVAIL_CLIENT_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Optionnel — valeurs par défaut suffisent en local
LOG_LEVEL=INFO
```

## Accès à la configuration dans le code

```python
from config import settings

# Exemple dans un agent
llm_model = settings.ollama_model        # "llama3.1:8b"
use_groq = settings.use_groq_fallback    # True/False
data_path = settings.data_dir / "cv"     # Path("./data/cv")
```
