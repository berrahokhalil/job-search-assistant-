"""Noeud LangGraph de scraping — wrapper autour de scrapers.scraper_agent."""

from __future__ import annotations

from loguru import logger

from agents import AgentState
from scrapers.scraper_agent import run_all_scrapers


async def scraper_node(state: AgentState) -> AgentState:
    """Noeud LangGraph — scrape les offres fraîches et les injecte dans l'état.

    Ignore le scraping si des offres sont déjà présentes (run caché ou mock).
    """
    if state.get("jobs"):
        logger.info("ScraperNode: jobs already in state, skipping scrape")
        return state

    errors = list(state.get("errors", []))
    try:
        jobs = await run_all_scrapers(max_per_query=20)
        logger.info(f"ScraperNode: {len(jobs)} new jobs loaded")
        return {**state, "jobs": jobs, "errors": errors}
    except Exception as e:
        errors.append(f"ScraperNode error: {e}")
        logger.error(f"ScraperNode failed: {e}")
        return {**state, "jobs": [], "errors": errors}
