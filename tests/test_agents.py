"""Tests des agents LangGraph — orchestrateur, extracteur de compétences et matcher CV."""

from __future__ import annotations

import pytest

from agents.orchestrator import AgentState, JobSearchOrchestrator
from agents.skill_extractor import SkillExtractorAgent
from agents.cv_matcher import CVMatcherAgent


class TestOrchestrator:
    """Tests de l'orchestrateur LangGraph."""

    @pytest.mark.asyncio
    async def test_run_returns_populated_state(self, sample_job: dict) -> None:
        """Vérifie que le pipeline retourne un état avec des résultats."""
        # TODO: implement
        pass

    def test_route_by_score_low(self) -> None:
        """Vérifie que score < 30 route vers 'save_only'."""
        # TODO: implement
        pass

    def test_route_by_score_medium(self) -> None:
        """Vérifie que 30 <= score < 50 route vers 'advice'."""
        # TODO: implement
        pass

    def test_route_by_score_high(self) -> None:
        """Vérifie que score >= 50 route vers 'cover_letter'."""
        # TODO: implement
        pass


class TestSkillExtractor:
    """Tests de l'agent d'extraction de compétences."""

    @pytest.mark.asyncio
    async def test_extract_skills_returns_dict(self) -> None:
        """Vérifie que l'extraction retourne un dict avec les clés attendues."""
        # TODO: implement
        pass


class TestCVMatcher:
    """Tests de l'agent de matching CV/offre."""

    @pytest.mark.asyncio
    async def test_compute_match_score_in_range(self) -> None:
        """Vérifie que le score de matching est compris entre 0 et 100."""
        # TODO: implement
        pass
