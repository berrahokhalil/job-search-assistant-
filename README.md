# Job Search Assistant

Multi-agent AI system for alternance job search (IDF + Lille metro).

## Features
- Scrapes offers from France Travail, La Bonne Alternance, Indeed, WTTJ, JobTeaser
- Matches offers with your CV via hybrid RAG (ChromaDB + BM25 + cross-encoder reranker)
- Generates match scores, career roadmaps, and cover letters
- FastAPI backend + Streamlit dashboard

## Quick Start

```bash
# Install dependencies
make install

# Pull LLM models
make ollama-pull

# Ingest your CV
cp your-cv.pdf data/cv/
make ingest-cv

# Start the app
make dev-api   # FastAPI on :8000
make dev-ui    # Streamlit on :8501
```

## Stack
- Python 3.12+ / uv
- LangGraph + LangChain + Ollama (llama3.1:8b)
- ChromaDB + BM25 hybrid search
- FastAPI + Streamlit
- SQLite + SQLAlchemy async

## Configuration
Copy `.env.example` to `.env` and fill in your credentials.
