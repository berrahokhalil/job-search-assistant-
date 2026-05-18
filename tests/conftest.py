"""Fixtures pytest partagées entre tous les modules de tests."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

from api.main import app


@pytest.fixture
async def api_client() -> AsyncClient:
    """Client HTTP async pour tester les endpoints FastAPI."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def sample_job() -> dict:
    """Offre d'emploi exemple pour les tests."""
    return {
        "id": "test-job-001",
        "title": "Développeur Python en alternance",
        "company": "Acme Corp",
        "location": "Paris (75)",
        "description": "Nous recherchons un développeur Python...",
        "url": "https://example.com/job/001",
        "source": "france_travail",
        "contract_type": "alternance",
    }


@pytest.fixture
def sample_cv_text() -> str:
    """Texte de CV exemple pour les tests RAG."""
    return """
    Jean Dupont — Étudiant en Master Informatique
    Compétences : Python, FastAPI, Docker, PostgreSQL, Machine Learning
    Projets : API REST avec FastAPI, pipeline ML avec scikit-learn
    """
