from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from upstash_redis import AsyncRedis

from .config import get_settings


class CacheNotConfiguredError(RuntimeError):
	"""Raised when Redis credentials are missing."""


def _serialize(value: Any) -> str:
	return json.dumps(value, default=str)


def _deserialize(value: Any) -> Any:
	if value is None:
		return None
	if isinstance(value, bytes):
		value = value.decode("utf-8")
	if isinstance(value, str):
		try:
			return json.loads(value)
		except json.JSONDecodeError:
			return value
	return value


@lru_cache(maxsize=1)
def get_redis_client() -> AsyncRedis:
	settings = get_settings()
	if not settings.redis_rest_url or not settings.redis_rest_token:
		raise CacheNotConfiguredError(
			"Redis is not configured. Set UPSTASH_REDIS_REST_URL and UPSTASH_REDIS_REST_TOKEN."
		)

	return AsyncRedis(settings.redis_rest_url, settings.redis_rest_token)


def drug_cache_key(identifier: str) -> str:
	return f"drug:{identifier.strip().upper()}"


async def get_cached_value(key: str) -> Any:
	client = get_redis_client()
	return _deserialize(await client.get(key))


async def set_cached_value(key: str, value: Any, ttl_seconds: int | None = None) -> None:
	client = get_redis_client()
	serialized = _serialize(value)
	await client.set(key, serialized)
	if ttl_seconds is not None:
		await client.expire(key, ttl_seconds)


async def delete_cached_value(key: str) -> None:
	client = get_redis_client()
	await client.delete(key)


async def ping_cache() -> bool:
	client = get_redis_client()
	try:
		await client.ping()
		return True
	except Exception:
		return False
