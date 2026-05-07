from __future__ import annotations

import argparse
import asyncio
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import AsyncIterator

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.cache import delete_cached_value, drug_cache_key, get_redis_client
from app.core.config import get_settings
from app.core.database import get_engine, get_session_maker
from app.models.drug import Drug
from app.schemas.drug import DrugSyncPayload

from .scraper import scrape_and_parse_registry


@dataclass(slots=True)
class SyncResult:
    created: int = 0
    updated: int = 0
    skipped: int = 0

    @property
    def processed(self) -> int:
        return self.created + self.updated + self.skipped


def create_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        sync_nafdac_registry,
        CronTrigger(hour=2, minute=0),
        id="nafdac-registry-sync",
        replace_existing=True,
        max_instances=1,
        misfire_grace_time=900,
    )
    return scheduler


async def upsert_drug(session: AsyncSession, payload: DrugSyncPayload) -> tuple[Drug, str]:
    statement = select(Drug).where(Drug.nafdac_number == payload.nafdac_number)
    result = await session.execute(statement)
    drug = result.scalar_one_or_none()

    action = "created"
    if drug is None:
        drug = Drug(nafdac_number=payload.nafdac_number)
        session.add(drug)
    else:
        action = "updated"

    drug.drug_name = payload.drug_name
    drug.manufacturer = payload.manufacturer
    drug.status = payload.status
    drug.expiry_date = payload.expiry_date
    drug.batch_number = payload.batch_number
    drug.active_ingredient = payload.active_ingredient
    drug.pack_size = payload.pack_size
    drug.barcode = payload.barcode
    drug.source_url = payload.source_url
    drug.is_verified = payload.is_verified

    await session.flush()
    return drug, action


async def invalidate_drug_cache(identifier: str) -> None:
    try:
        await delete_cached_value(drug_cache_key(identifier))
    except Exception:
        return


async def sync_nafdac_registry(
    session_maker: async_sessionmaker[AsyncSession] | None = None,
    *,
    source_url: str | None = None,
    source_path: str | None = None,
) -> SyncResult:
    settings = get_settings()
    session_maker = session_maker or get_session_maker()
    result = SyncResult()

    if source_url is None:
        source_url = settings.nafdac_registry_url

    if source_url is None:
        # The README documents the registry source as the NAFDAC website. In environments
        # without a configured external source, the sync job exits cleanly instead of failing.
        return result

    parsed_records = await scrape_and_parse_registry(source_url, source_path)

    async with session_maker() as session:
        for payload in parsed_records:
            try:
                _, action = await upsert_drug(session, payload)
            except Exception:
                result.skipped += 1
                continue

            await invalidate_drug_cache(payload.nafdac_number)
            if action == "created":
                result.created += 1
            else:
                result.updated += 1

        await session.commit()

    return result


async def run_sync_job_once() -> SyncResult:
    settings = get_settings()
    source_url = settings.nafdac_registry_url
    if not source_url:
        return SyncResult()
    return await sync_nafdac_registry(source_url=source_url)


@asynccontextmanager
async def lifespan_scheduler() -> AsyncIterator[AsyncIOScheduler]:
    scheduler = create_scheduler()
    scheduler.start()
    try:
        yield scheduler
    finally:
        scheduler.shutdown(wait=False)


async def _main() -> int:
    parser = argparse.ArgumentParser(description="Run the NAFDAC sync job")
    parser.add_argument("--run-once", action="store_true", help="Run a single sync pass and exit")
    args = parser.parse_args()

    if args.run_once:
        result = await run_sync_job_once()
        print(
            f"Sync completed: created={result.created}, updated={result.updated}, skipped={result.skipped}, processed={result.processed}"
        )
        return 0

    scheduler = create_scheduler()
    scheduler.start()
    try:
        while True:
            await asyncio.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown(wait=False)
        return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))
