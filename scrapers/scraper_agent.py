"""Orchestrateur de scraping — France Travail uniquement."""

from __future__ import annotations

from loguru import logger
from sqlalchemy import select

from agents import JobPost
from db import AsyncSessionLocal, init_db
from db.models import Job
from scrapers.france_travail_api import scrape_france_travail


async def deduplicate_against_db(jobs: list[JobPost]) -> list[JobPost]:
    """Retire les offres déjà présentes en base (par URL)."""
    async with AsyncSessionLocal() as session:
        existing_urls = set(
            row[0] for row in
            await session.execute(select(Job.url))
        )
    new_jobs = [j for j in jobs if j.url not in existing_urls]
    logger.info(f"Dedup: {len(jobs)} total -> {len(new_jobs)} new jobs")
    return new_jobs


async def save_jobs_to_db(jobs: list[JobPost]) -> int:
    """Persiste les nouvelles offres dans SQLite."""
    async with AsyncSessionLocal() as session:
        for job in jobs:
            db_job = Job(
                id=job.id,
                source=job.source,
                title=job.title,
                company=job.company,
                location=job.location,
                url=job.url,
                raw_description=job.raw_description,
                contract_type=job.contract_type,
            )
            session.add(db_job)
        await session.commit()
    return len(jobs)


async def run_all_scrapers(max_per_query: int = 20) -> list[JobPost]:
    """Lance France Travail et retourne les offres dédupliquées.

    Source unique : stable, officielle, authentifiée OAuth2.
    """
    await init_db()

    logger.info("Starting France Travail scraper...")
    jobs = await scrape_france_travail(max_per_query=max_per_query)
    logger.info(f"France Travail: {len(jobs)} jobs collected")

    new_jobs = await deduplicate_against_db(jobs)

    if new_jobs:
        saved = await save_jobs_to_db(new_jobs)
        logger.info(f"Saved {saved} new jobs to database")
    else:
        logger.info("No new jobs to save — all already in database")

    return new_jobs
