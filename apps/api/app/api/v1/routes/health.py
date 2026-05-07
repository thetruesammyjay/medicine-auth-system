from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import CacheNotConfiguredError, ping_cache
from app.core.config import get_settings
from app.core.database import get_db

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    message: str
    environment: str
    database: str
    cache: str


@router.get("", response_model=HealthResponse)
async def health_check(session: AsyncSession = Depends(get_db)):
    """
    Check if the API is running correctly.
    """
    settings = get_settings()

    database_status = "unhealthy"
    try:
        await session.execute(text("SELECT 1"))
        database_status = "healthy"
    except Exception:
        database_status = "unhealthy"

    try:
        cache_status = "healthy" if await ping_cache() else "unhealthy"
    except CacheNotConfiguredError:
        cache_status = "not-configured"

    return HealthResponse(
        status="ok",
        message="Medicine Auth API is operational",
        environment=settings.environment,
        database=database_status,
        cache=cache_status,
    )
