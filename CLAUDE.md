# Job Search Assistant — Claude Code Memory

## Project Overview
Multi-agent AI system for alternance job search (IDF + Lille metro).
Scrapes offers, matches with CV via RAG, generates scores/roadmaps/cover letters.

## Architecture
- **Orchestrator**: LangGraph StateGraph with conditional edges
- **RAG**: ChromaDB + BM25 hybrid search + cross-encoder reranker
- **LLM**: Ollama llama3.1:8b (local) with Groq fallback
- **Scrapers**: France Travail API only (OAuth2, official)
  → WTTJ + JobTeaser disabled (bot detection)
  → Indeed RSS + La Bonne Alternance disabled (deprecated endpoints)

## Stack
- Python 3.12+ with uv package manager
- LangGraph + LangChain + Ollama
- FastAPI backend (port 8000)
- Streamlit UI (port 8501)
- ChromaDB vector store
- SQLite + SQLAlchemy async

## Key Commands
- `make install`     → install all dependencies
- `make dev-api`     → start FastAPI server
- `make dev-ui`      → start Streamlit UI
- `make ingest-cv`   → ingest CV into RAG
- `make test`        → run all tests
- `make docker-up`   → start all services via Docker

## Code Conventions
- Python type hints everywhere
- Async/await for all I/O operations
- Pydantic models for data validation
- snake_case for variables/functions, PascalCase for classes
- Docstrings on every public function and class
- Max line length: 100 chars

## Agent State Schema
AgentState (TypedDict):
  - jobs: list[JobPost]
  - cv_context: list[Document]
  - extracted_skills: dict[str, list[str]]
  - match_results: list[MatchResult]
  - current_job_id: str | None
  - errors: list[str]

## Score Logic
- score < 30  → save only (no advice, no letter)
- 30 <= score < 50 → save + career advice
- score >= 50 → save + career advice + cover letter

## Target Locations
- Île-de-France: departments 75, 77, 78, 91, 92, 93, 94, 95
- Lille metro: communes Lille(59350), Lesquin(59273), Lézennes(59359),
  Villeneuve-d'Ascq(59220), Roubaix(59512), Tourcoing(59599)
- Contract type: alternance only (typeContrat=E on France Travail API)

## Important Files
- config.py → all env vars via pydantic-settings
- db/models.py → SQLAlchemy async models (jobs, job_analyses, cv_documents)
- agents/orchestrator.py → LangGraph graph definition
- rag/pipeline.py → main RAG entry point

## Do NOT modify
- data/ directory contents (CV files, chroma_db)
- .env file (use .env.example as reference)
