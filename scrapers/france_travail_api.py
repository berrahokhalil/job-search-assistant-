"""Scraper France Travail — API officielle OAuth2 pour les offres d'alternance."""

from __future__ import annotations

import asyncio
import httpx
from datetime import datetime
from loguru import logger

from config import settings
from agents import JobPost
from scrapers.job_normalizer import normalize_job

TOKEN_URL = "https://entreprise.francetravail.fr/connexion/oauth2/access_token"
API_BASE = "https://api.francetravail.io/partenaire/offresdemploi/v2"

IDF_DEPARTMENTS = ["75", "92", "93"]
LILLE_COMMUNES = ["59350", "59220"]

AI_DATA_KEYWORDS = [
    "data scientist", "machine learning", "intelligence artificielle",
    "data engineer", "nlp", "deep learning", "mlops", "data analyst",
]


async def get_access_token(client: httpx.AsyncClient) -> str | None:
    """Obtient un token Bearer OAuth2 depuis France Travail."""
    if not settings.france_travail_client_id:
        logger.warning("France Travail credentials not configured — skipping")
        return None
    try:
        resp = await client.post(
            TOKEN_URL,
            params={"realm": "/partenaire"},
            data={
                "grant_type": "client_credentials",
                "client_id": settings.france_travail_client_id,
                "client_secret": settings.france_travail_client_secret,
                "scope": "api_offresdemploiv2 o2dsoffre",
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()["access_token"]
    except Exception as e:
        logger.error(f"France Travail auth failed: {e}")
        return None


async def search_offers(
    client: httpx.AsyncClient,
    token: str,
    keyword: str,
    location_type: str,
    location_code: str,
    max_results: int = 50,
) -> list[dict]:
    """Interroge l'API France Travail pour un mot-clé et une localisation."""
    # typeContrat=E retourne 400 sur cette API — on filtre via le mot-cle "alternance"
    params = {
        "motsCles": f"alternance {keyword}",
        "range": f"0-{max_results - 1}",
        "sort": "1",
    }
    if location_type == "departement":
        params["departement"] = location_code
    else:
        params["commune"] = location_code
        params["distance"] = 20

    try:
        resp = await client.get(
            f"{API_BASE}/offres/search",
            params=params,
            headers={"Authorization": f"Bearer {token}"},
            timeout=20,
        )
        if resp.status_code in (200, 206):
            return resp.json().get("resultats", [])
        return []
    except Exception as e:
        logger.error(f"France Travail search error ({location_code}): {e}")
        return []


def _parse_offer(offer: dict) -> JobPost | None:
    posted_at = None
    if "dateCreation" in offer:
        try:
            posted_at = datetime.fromisoformat(
                offer["dateCreation"].replace("Z", "+00:00")
            )
        except ValueError:
            pass

    return normalize_job(
        title=offer.get("intitule", ""),
        company=offer.get("entreprise", {}).get("nom", "Entreprise non precisee"),
        location=offer.get("lieuTravail", {}).get("libelle", ""),
        url=offer.get("origineOffre", {}).get("urlOrigine", ""),
        description=offer.get("description", ""),
        source="france_travail",
        posted_at=posted_at,
    )


async def scrape_france_travail(max_per_query: int = 30) -> list[JobPost]:
    """Scrape les offres alternance AI/Data pour IDF + Lille metro.

    Boucle sur mots-cles x localisations avec deduplication par URL.
    """
    jobs: dict[str, JobPost] = {}

    async with httpx.AsyncClient() as client:
        token = await get_access_token(client)
        if not token:
            return []

        for keyword in AI_DATA_KEYWORDS[:3]:
            for dept in IDF_DEPARTMENTS:
                offers = await search_offers(
                    client, token, keyword, "departement", dept, max_per_query
                )
                for offer in offers:
                    job = _parse_offer(offer)
                    if job and job.url and job.url not in jobs:
                        jobs[job.url] = job
                await asyncio.sleep(0.15)

            for commune in LILLE_COMMUNES:
                offers = await search_offers(
                    client, token, keyword, "commune", commune, max_per_query
                )
                for offer in offers:
                    job = _parse_offer(offer)
                    if job and job.url and job.url not in jobs:
                        jobs[job.url] = job
                await asyncio.sleep(0.15)

    logger.info(f"France Travail: {len(jobs)} unique jobs found")
    return list(jobs.values())
