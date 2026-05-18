# 02 — Architecture technique

## Vue macro

```
┌─────────────────────────────────────────────────────────┐
│                    Interface Streamlit                   │
│                    (localhost:8501)                      │
└─────────────────────┬───────────────────────────────────┘
                      │ HTTP
┌─────────────────────▼───────────────────────────────────┐
│                    FastAPI Backend                       │
│                    (localhost:8000)                      │
└──────┬──────────────┬──────────────┬────────────────────┘
       │              │              │
       ▼              ▼              ▼
  LangGraph       ChromaDB        SQLite
  Orchestrator    (RAG store)    (jobs.db)
       │
┌──────┴──────────────────────────────┐
│         5 Agents en séquence        │
│  Scraper → Skills → Match →         │
│  Advisor → CoverLetter              │
└─────────────────────────────────────┘
       │
┌──────▼──────────┐
│  Ollama / Groq  │
│  llama3.1:8b    │
└─────────────────┘
```

## Stack technologique complète

### IA / Agents

| Technologie | Version | Rôle |
|---|---|---|
| LangGraph | ≥0.2 | Orchestration du workflow multi-agents |
| LangChain | ≥0.3 | Abstraction LLM, prompts, chaînes |
| Ollama | 0.23+ | LLM local (llama3.1:8b) |
| Groq API | ≥0.11 | LLM cloud rapide (llama-3.1-8b-instant) |
| langchain-groq | ≥0.2 | Intégration LangChain ↔ Groq |

### RAG

| Technologie | Version | Rôle |
|---|---|---|
| ChromaDB | ≥0.5 | Base vectorielle persistante |
| sentence-transformers | ≥3.0 | Embeddings (all-MiniLM-L6-v2) |
| rank-bm25 | ≥0.2.2 | Recherche sparse BM25 |
| cross-encoder/ms-marco-MiniLM-L6-v2 | — | Reranker de précision |

### Backend / Data

| Technologie | Version | Rôle |
|---|---|---|
| FastAPI | ≥0.115 | API REST avec BackgroundTasks |
| SQLAlchemy | ≥2.0 | ORM async (mapped_column, Mapped) |
| SQLite + aiosqlite | ≥0.20 | Base de données locale async |
| pydantic-settings | ≥2.5 | Configuration via .env + validation |

### Frontend

| Technologie | Version | Rôle |
|---|---|---|
| Streamlit | ≥1.38 | Interface utilisateur 5 pages |
| Plotly | ≥5.22 | Radar chart compétences matchées/manquantes |
| httpx | ≥0.27 | Client HTTP async (scraping + UI → API) |

### Scraping

| Technologie | Rôle |
|---|---|
| httpx (AsyncClient) | Requêtes async vers France Travail API |
| feedparser | (désactivé) Flux RSS Indeed |

## Structure des dossiers

```
job-search-assistant/
├── agents/          # Les 5 agents LangGraph + orchestrateur
│   ├── __init__.py          # JobPost, MatchResult, AgentState, get_llm()
│   ├── orchestrator.py      # StateGraph, build_graph(), run_pipeline()
│   ├── scraper_agent.py     # Nœud scraper LangGraph
│   ├── skill_extractor.py   # Extraction compétences via LLM
│   ├── cv_matcher.py        # Score matching CV vs offre
│   ├── career_advisor.py    # Génération roadmap 6 semaines
│   └── cover_letter_gen.py  # Génération lettre de motivation
├── rag/             # Pipeline RAG (chunker, embedder, retriever, reranker)
│   ├── __init__.py          # Document dataclass
│   ├── chunker.py           # CVChunker + ProjectChunker
│   ├── embedder.py          # all-MiniLM-L6-v2 + ChromaDB ingestion
│   ├── pipeline.py          # HybridRetriever (dense + BM25 + RRF)
│   └── reranker.py          # CrossEncoderReranker + RAGPipeline
├── scrapers/        # Scrapers par source
│   ├── scraper_agent.py     # run_all_scrapers() — dispatcher
│   ├── france_travail_api.py # Scraper principal (actif)
│   └── job_normalizer.py    # Normalisation + filtre AI/Data
├── api/             # FastAPI (endpoints REST)
│   └── main.py
├── ui/              # Streamlit (interface)
│   └── app.py
├── db/              # SQLAlchemy models + engine async
│   ├── __init__.py          # AsyncSessionLocal, init_db()
│   └── models.py            # Job, JobAnalysis, CVDocument
├── data/
│   ├── profile/             # Profil Khalil (RAG)
│   ├── cv/master/           # CV LaTeX source
│   ├── cv/adapted/          # CVs générés par agent (futur)
│   ├── cover_letters/       # Lettres générées
│   ├── projects/            # Fiches projets (RAG)
│   ├── experiences/         # Fiches expériences (RAG)
│   ├── certifications/      # Fiches certifications (RAG)
│   ├── chroma_db/           # Base vectorielle (auto-géré)
│   └── jobs.db              # SQLite (auto-géré)
├── scripts/         # Scripts de validation et test
├── docker/          # Dockerfiles
├── tests/           # Tests pytest
├── config.py        # Configuration centrale (pydantic-settings)
├── pyproject.toml   # Dépendances et config outils
├── CLAUDE.md        # Mémoire Claude Code
└── docker-compose.yml
```
