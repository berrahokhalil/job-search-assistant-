"""Validation rapide des scrapers : Indeed RSS, Bonne Alternance, France Travail."""

import asyncio

from scrapers.indeed_rss import scrape_indeed_rss
from scrapers.bonne_alternance_api import scrape_bonne_alternance
from scrapers.france_travail_api import scrape_france_travail


async def main() -> None:
    print("Test 1: Indeed RSS (no auth needed)...")
    jobs = await scrape_indeed_rss()
    print(f"  -> {len(jobs)} jobs found")
    if jobs:
        print(f"     Sample: {jobs[0].title} @ {jobs[0].company}")

    print("\nTest 2: La Bonne Alternance API (no auth needed)...")
    jobs2 = await scrape_bonne_alternance()
    print(f"  -> {len(jobs2)} jobs found")
    if jobs2:
        print(f"     Sample: {jobs2[0].title} @ {jobs2[0].company}")

    print("\nTest 3: France Travail API (requires credentials in .env)...")
    jobs3 = await scrape_france_travail()
    print(f"  -> {len(jobs3)} jobs found")

    total = len(jobs) + len(jobs2) + len(jobs3)
    print(f"\nTotal: {total} jobs across all sources")
    print("Note: WTTJ and JobTeaser scrapers require 'make install' (playwright chromium)")


if __name__ == "__main__":
    asyncio.run(main())
