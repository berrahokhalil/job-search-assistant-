"""Validation rapide : crée les tables et vérifie que la DB répond."""

import asyncio

from sqlalchemy import select

from db import AsyncSessionLocal, init_db
from db.models import Job


async def main() -> None:
    await init_db()
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Job).limit(1))
        rows = result.fetchall()
        print("DB validation OK — tables created successfully")
        print(f"Jobs count: {len(rows)}")


if __name__ == "__main__":
    asyncio.run(main())
