from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any, Mapping

from app.schemas.drug import DrugSyncPayload


_FIELD_ALIASES: dict[str, tuple[str, ...]] = {
    "nafdac_number": ("nafdac_number", "nafdac no", "nafdac no.", "registration number", "reg number", "registration no", "id"),
    "drug_name": ("drug_name", "drug name", "name", "product name"),
    "manufacturer": ("manufacturer", "manufactured by", "holder", "company"),
    "status": ("status", "approval status", "reg status"),
    "expiry_date": ("expiry_date", "expiry", "expiry date", "expiration date"),
    "batch_number": ("batch_number", "batch no", "batch no.", "batch"),
    "active_ingredient": ("active_ingredient", "active ingredient", "ingredient"),
    "pack_size": ("pack_size", "pack size", "presentation", "strength"),
    "barcode": ("barcode", "barcode number", "ean", "gtin"),
    "source_url": ("source_url", "source url", "url", "link"),
}


def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    return re.sub(r"\s+", " ", text)


def normalize_status(value: Any) -> str:
    text = normalize_text(value).lower()
    if not text:
        return "active"
    if "approve" in text or "active" in text:
        return "active"
    if "suspend" in text:
        return "suspended"
    if "withdraw" in text:
        return "withdrawn"
    if "expired" in text:
        return "expired"
    return text


def parse_expiry_date(value: Any) -> date | None:
    text = normalize_text(value)
    if not text:
        return None

    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue

    # Fall back to ISO parser for modern date strings.
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None


def _pick_value(record: Mapping[str, Any], aliases: tuple[str, ...]) -> Any:
    for key, value in record.items():
        if normalize_text(key).lower() in aliases:
            return value
    return None


def normalize_drug_record(record: Mapping[str, Any]) -> DrugSyncPayload:
    if not isinstance(record, Mapping):
        raise TypeError("record must be a mapping")

    payload = {
        field: _pick_value(record, aliases)
        for field, aliases in _FIELD_ALIASES.items()
    }

    nafdac_number = normalize_text(payload.get("nafdac_number")).upper()
    drug_name = normalize_text(payload.get("drug_name"))
    manufacturer = normalize_text(payload.get("manufacturer"))

    if not nafdac_number:
        raise ValueError("NAFDAC number is required")
    if not drug_name:
        raise ValueError("drug name is required")
    if not manufacturer:
        raise ValueError("manufacturer is required")

    return DrugSyncPayload(
        nafdac_number=nafdac_number,
        drug_name=drug_name,
        manufacturer=manufacturer,
        status=normalize_status(payload.get("status")),
        expiry_date=parse_expiry_date(payload.get("expiry_date")),
        batch_number=normalize_text(payload.get("batch_number")) or None,
        active_ingredient=normalize_text(payload.get("active_ingredient")) or None,
        pack_size=normalize_text(payload.get("pack_size")) or None,
        barcode=(normalize_text(payload.get("barcode")).upper() or None),
        source_url=normalize_text(payload.get("source_url")) or None,
        is_verified=True,
    )


def parse_registry_records(records: list[Mapping[str, Any]]) -> list[DrugSyncPayload]:
    parsed_records: list[DrugSyncPayload] = []
    for record in records:
        try:
            parsed_records.append(normalize_drug_record(record))
        except (TypeError, ValueError):
            continue
    return parsed_records
