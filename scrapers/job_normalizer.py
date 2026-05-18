"""Normalisation des offres brutes vers un format unifié JobPost."""

from __future__ import annotations

import html
import re
import uuid
from datetime import datetime

from agents import JobPost

ALTERNANCE_KEYWORDS = [
    "alternance", "alternant", "apprentissage", "apprenti",
    "contrat pro", "professionnalisation",
]

AI_DATA_KEYWORDS = [
    "data scientist", "data science", "machine learning", "deep learning",
    "intelligence artificielle", "ia ", " ai ", "nlp", "llm",
    "data analyst", "data engineer", "mlops", "rag", "langgraph",
    "computer vision", "data", "python",
]


def clean_html(text: str) -> str:
    """Supprime les balises HTML et décode les entités."""
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_alternance(text: str) -> bool:
    text_lower = text.lower()
    return any(kw in text_lower for kw in ALTERNANCE_KEYWORDS)


def is_ai_data_related(title: str, description: str) -> bool:
    combined = (title + " " + description[:500]).lower()
    return any(kw in combined for kw in AI_DATA_KEYWORDS)


def normalize_job(
    title: str,
    company: str,
    location: str,
    url: str,
    description: str,
    source: str,
    posted_at: datetime | None = None,
    contract_type: str = "alternance",
) -> JobPost | None:
    """Normalise une offre brute en JobPost.

    Returns None si l'offre ne correspond pas aux critères alternance + AI/Data.
    """
    description = clean_html(description)
    title = clean_html(title)

    if not is_ai_data_related(title, description):
        return None

    return JobPost(
        id=str(uuid.uuid4()),
        title=title.strip(),
        company=company.strip(),
        location=location.strip(),
        url=url.strip(),
        raw_description=description,
        source=source,
        contract_type=contract_type,
        posted_at=posted_at.isoformat() if posted_at else None,
    )
