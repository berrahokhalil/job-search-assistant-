.PHONY: help install dev-api dev-ui start stop \
        ollama-pull ingest-cv test lint \
        docker-up docker-down docker-logs \
        docker-rebuild docker-status clean

# ── Default target ─────────────────────────────────
help:
	@echo ""
	@echo "╔══════════════════════════════════════════╗"
	@echo "║      Job Search Assistant — Commandes    ║"
	@echo "╠══════════════════════════════════════════╣"
	@echo "║  INSTALLATION                            ║"
	@echo "║  make install       → installer tout     ║"
	@echo "║  make ollama-pull   → modèles Ollama     ║"
	@echo "╠══════════════════════════════════════════╣"
	@echo "║  LANCEMENT (dev local)                   ║"
	@echo "║  make dev-api       → FastAPI  :8080     ║"
	@echo "║  make dev-ui        → Streamlit :8501    ║"
	@echo "║  make start         → les deux           ║"
	@echo "╠══════════════════════════════════════════╣"
	@echo "║  DONNÉES                                 ║"
	@echo "║  make ingest-cv     → indexer data/      ║"
	@echo "║  make run-pipeline  → analyser offres    ║"
	@echo "╠══════════════════════════════════════════╣"
	@echo "║  QUALITÉ                                 ║"
	@echo "║  make test          → tests pytest       ║"
	@echo "║  make lint          → ruff + mypy        ║"
	@echo "╠══════════════════════════════════════════╣"
	@echo "║  DOCKER                                  ║"
	@echo "║  make docker-up     → démarrer           ║"
	@echo "║  make docker-down   → arrêter            ║"
	@echo "║  make docker-logs   → voir les logs      ║"
	@echo "╚══════════════════════════════════════════╝"
	@echo ""

# ── Installation ───────────────────────────────────
install:
	uv sync
	@echo "✅ Dépendances installées"

ollama-pull:
	ollama pull llama3.1:8b
	ollama pull nomic-embed-text
	@echo "✅ Modèles Ollama téléchargés"

# ── Lancement local ────────────────────────────────
dev-api:
	@echo "🚀 FastAPI sur http://localhost:8080"
	PYTHONPATH=. uv run uvicorn api.main:app --reload --port 8080

dev-ui:
	@echo "🎨 Streamlit sur http://localhost:8501"
	uv run streamlit run ui/app.py --server.port 8501

start:
	@echo "🚀 Lancement API + UI en parallèle..."
	@echo "   API  → http://localhost:8080"
	@echo "   UI   → http://localhost:8501"
	@echo "   Ctrl+C pour arrêter"
	@PYTHONPATH=. uv run uvicorn api.main:app --port 8080 & \
	uv run streamlit run ui/app.py --server.port 8501

# ── Données ────────────────────────────────────────
ingest-cv:
	@echo "📚 Ingestion des documents dans ChromaDB..."
	PYTHONPATH=. uv run python scripts/test_rag.py

run-pipeline:
	@echo "🤖 Lancement du pipeline multi-agents..."
	PYTHONPATH=. uv run python scripts/test_orchestrator.py

validate-db:
	PYTHONPATH=. uv run python scripts/validate_db.py

# ── Qualité ────────────────────────────────────────
test:
	PYTHONPATH=. uv run pytest tests/ -v

lint:
	uv run ruff check .
	uv run mypy . --ignore-missing-imports

# ── Docker ─────────────────────────────────────────
docker-up:
	docker compose up -d
	@echo "✅ Services démarrés"
	@echo "   UI  → http://localhost:8501"
	@echo "   API → http://localhost:8000"

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

docker-logs-api:
	docker compose logs -f api

docker-rebuild:
	docker compose down
	docker compose build --no-cache
	docker compose up -d

docker-status:
	docker compose ps

# ── Nettoyage ──────────────────────────────────────
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Cache nettoyé"
