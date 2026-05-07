from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import (
    CacheNotConfiguredError,
    drug_cache_key,
    get_cached_value,
    set_cached_value,
)
from app.core.config import get_settings
from app.models.drug import Drug
from app.schemas.drug import DrugVerificationResponse


class DrugNotFoundError(LookupError):
    """Raised when a drug cannot be found in the registry."""


def normalize_identifier(identifier: str) -> str:
    if not isinstance(identifier, str):
        raise TypeError("identifier must be a string")

    normalized = identifier.strip().upper()
    if not normalized:
        raise ValueError("identifier is required")

    return normalized


def drug_to_response(drug: Drug) -> DrugVerificationResponse:
    return DrugVerificationResponse(
        verified=True,
        nafdac_number=drug.nafdac_number,
        drug_name=drug.drug_name,
        manufacturer=drug.manufacturer,
        status=drug.status,
        expiry=drug.expiry,
        batch_number=drug.batch_number,
        active_ingredient=drug.active_ingredient,
        pack_size=drug.pack_size,
        source_url=drug.source_url,
    )


def build_verification_response(identifier: str, drug: Drug | None) -> DrugVerificationResponse:
    normalized = normalize_identifier(identifier)
    if drug is None:
        return DrugVerificationResponse(verified=False, nafdac_number=normalized)
    return drug_to_response(drug)


def response_payload_from_cache(payload: Any) -> DrugVerificationResponse | None:
    if payload is None:
        return None
    if isinstance(payload, DrugVerificationResponse):
        return payload
    if isinstance(payload, str):
        payload = json.loads(payload)
    if isinstance(payload, dict):
        return DrugVerificationResponse.model_validate(payload)
    return None


async def get_drug_by_identifier(session: AsyncSession, identifier: str) -> Drug | None:
    normalized = normalize_identifier(identifier)
    statement = select(Drug).where(
        or_(
            Drug.nafdac_number == normalized,
            Drug.barcode == normalized,
        )
    )
    result = await session.execute(statement)
    return result.scalar_one_or_none()


async def verify_drug_identifier(
    session: AsyncSession,
    identifier: str,
    *,
    use_cache: bool = True,
    cache_ttl_seconds: int | None = None,
) -> DrugVerificationResponse:
    settings = get_settings()
    normalized = normalize_identifier(identifier)
    cache_key = drug_cache_key(normalized)
    ttl_seconds = cache_ttl_seconds or settings.cache_ttl_seconds

    if use_cache:
        try:
            cached = await get_cached_value(cache_key)
            cached_response = response_payload_from_cache(cached)
            if cached_response is not None:
                return cached_response
        except CacheNotConfiguredError:
            pass

    drug = await get_drug_by_identifier(session, normalized)
    response = build_verification_response(normalized, drug)

    if use_cache:
        try:
            await set_cached_value(cache_key, response.model_dump(mode="json"), ttl_seconds)
        except CacheNotConfiguredError:
            pass

    return response


@dataclass(slots=True)
class VerificationResult:
    response: DrugVerificationResponse
    cache_key: str

