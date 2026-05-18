"""Test combiné : France Travail + WTTJ + JobTeaser via scraper_agent."""

import asyncio
from collections import Counter

from scrapers.scraper_agent import run_all_scrapers


async def main() -> None:
    print("Running scraper (France Travail API)...")
    print("")

    jobs = await run_all_scrapers(max_per_query=20)

    print(f"\n{'='*55}")
    print(f"TOTAL: {len(jobs)} new unique alternance AI/Data jobs")
    print(f"{'='*55}")

    by_source = Counter(j.source for j in jobs)
    print("\nBy source:")
    for src, count in by_source.items():
        print(f"  {src:<20}: {count} jobs")

    by_location = Counter(
        j.location.split("-")[0].strip() if "-" in j.location
        else j.location[:20]
        for j in jobs
    )
    print("\nTop locations:")
    for loc, count in by_location.most_common(5):
        print(f"  {loc:<20}: {count} jobs")

    print("\nSample results:")
    for job in jobs[:8]:
        print(f"  [{job.source:<14}] {job.title[:40]:<40} | {job.company[:20]}")

    print("\nAll scrapers done")


if __name__ == "__main__":
    asyncio.run(main())
