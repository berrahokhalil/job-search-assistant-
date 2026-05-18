"""Validation du scraper France Travail : auth OAuth2 + collecte d'offres."""

import asyncio
from collections import Counter

import httpx

from scrapers.france_travail_api import get_access_token, scrape_france_travail


async def main() -> None:
    print("Step 1: Testing OAuth2 authentication...")
    async with httpx.AsyncClient() as client:
        token = await get_access_token(client)
        if token:
            print(f"  OK Token obtained: {token[:20]}...")
        else:
            print("  FAIL Auth failed — check FRANCE_TRAVAIL_CLIENT_ID and SECRET in .env")
            return

    print("\nStep 2: Scraping alternance AI/Data offers...")
    jobs = await scrape_france_travail(max_per_query=20)
    print(f"  OK {len(jobs)} jobs found")

    if jobs:
        print("\nTop 5 results:")
        for job in jobs[:5]:
            print(f"  - {job.title[:45]:<45} | {job.company[:25]:<25} | {job.location[:20]}")

    print("\nSources breakdown:")
    sources = Counter(j.source for j in jobs)
    for src, count in sources.items():
        print(f"  {src}: {count} jobs")


if __name__ == "__main__":
    asyncio.run(main())
