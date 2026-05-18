"""Tests des scrapers — normalisation des offres et déduplication."""

from __future__ import annotations

import pytest
from datetime import datetime

from scrapers.job_normalizer import JobNormalizer, RawJobOffer


class TestJobNormalizer:
    """Tests de la normalisation et déduplication des offres."""

    def test_normalize_returns_job_post_schema(self) -> None:
        """Vérifie que normalize() retourne un dict conforme au schéma JobPost."""
        normalizer = JobNormalizer()
        raw = RawJobOffer(
            title="Dev Python alternance",
            company="Acme",
            location="Paris",
            description="Description test",
            url="https://example.com/job/1",
            source="france_travail",
            published_at=datetime.utcnow(),
        )
        # TODO: implement
        pass

    def test_normalize_batch_deduplicates_by_url(self) -> None:
        """Vérifie que les doublons URL sont supprimés lors du traitement en lot."""
        # TODO: implement
        pass


class TestFranceTravailScraper:
    """Tests du scraper France Travail API."""

    @pytest.mark.asyncio
    async def test_fetch_offers_uses_alternance_contract(self) -> None:
        """Vérifie que les requêtes utilisent bien typeContrat=E."""
        # TODO: implement
        pass
