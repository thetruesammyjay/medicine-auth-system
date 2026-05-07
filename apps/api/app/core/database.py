from collections.abc import AsyncGenerator
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from .config import get_settings


class Base(DeclarativeBase):
	"""Base class for SQLAlchemy ORM models."""


@lru_cache(maxsize=1)
def get_engine() -> AsyncEngine:
	settings = get_settings()
	return create_async_engine(
		settings.database_url,
		echo=settings.is_debug,
		pool_pre_ping=True,
		future=True,
	)


@lru_cache(maxsize=1)
def get_session_maker() -> async_sessionmaker[AsyncSession]:
	return async_sessionmaker(
		bind=get_engine(),
		class_=AsyncSession,
		expire_on_commit=False,
	)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
	session_maker = get_session_maker()
	async with session_maker() as session:
		yield session


async def init_db() -> None:
	async with get_engine().begin() as connection:
		await connection.run_sync(Base.metadata.create_all)


async def dispose_db() -> None:
	await get_engine().dispose()
