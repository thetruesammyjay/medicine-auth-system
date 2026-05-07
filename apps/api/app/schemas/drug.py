from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DrugBase(BaseModel):
    nafdac_number: str = Field(..., min_length=1, max_length=64)
    drug_name: str = Field(..., min_length=1, max_length=255)
    manufacturer: str = Field(..., min_length=1, max_length=255)
    status: str = Field(default="active", max_length=64)
    expiry_date: date | None = None
    batch_number: str | None = Field(default=None, max_length=128)
    active_ingredient: str | None = Field(default=None, max_length=255)
    pack_size: str | None = Field(default=None, max_length=128)
    barcode: str | None = Field(default=None, max_length=128)
    source_url: str | None = Field(default=None, max_length=512)
    is_verified: bool = True

    @field_validator("nafdac_number", "drug_name", "manufacturer", "status", mode="before")
    @classmethod
    def strip_strings(cls, value: str) -> str:
        if not isinstance(value, str):
            raise TypeError("value must be a string")
        return value.strip()

    @field_validator("nafdac_number", mode="after")
    @classmethod
    def normalize_identifier(cls, value: str) -> str:
        return value.upper()


class DrugCreate(DrugBase):
    pass


class DrugUpdate(BaseModel):
    nafdac_number: str | None = Field(default=None, min_length=1, max_length=64)
    drug_name: str | None = Field(default=None, min_length=1, max_length=255)
    manufacturer: str | None = Field(default=None, min_length=1, max_length=255)
    status: str | None = Field(default=None, max_length=64)
    expiry_date: date | None = None
    batch_number: str | None = Field(default=None, max_length=128)
    active_ingredient: str | None = Field(default=None, max_length=255)
    pack_size: str | None = Field(default=None, max_length=128)
    barcode: str | None = Field(default=None, max_length=128)
    source_url: str | None = Field(default=None, max_length=512)
    is_verified: bool | None = None

    @field_validator("nafdac_number", "drug_name", "manufacturer", "status", mode="before")
    @classmethod
    def strip_optional_strings(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise TypeError("value must be a string")
        return value.strip()

    @field_validator("nafdac_number", mode="after")
    @classmethod
    def normalize_optional_identifier(cls, value: str | None) -> str | None:
        return value.upper() if value else value


class DrugRead(DrugBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    last_synced_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class DrugLookupRequest(BaseModel):
    identifier: str = Field(..., min_length=1, max_length=64)

    @field_validator("identifier", mode="before")
    @classmethod
    def strip_identifier(cls, value: str) -> str:
        if not isinstance(value, str):
            raise TypeError("identifier must be a string")
        return value.strip()

    @field_validator("identifier", mode="after")
    @classmethod
    def normalize_identifier(cls, value: str) -> str:
        return value.upper()


class DrugVerificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    verified: bool
    nafdac_number: str
    drug_name: str | None = None
    manufacturer: str | None = None
    status: str | None = None
    expiry: date | None = None
    batch_number: str | None = None
    active_ingredient: str | None = None
    pack_size: str | None = None
    source_url: str | None = None


class DrugSyncPayload(DrugBase):
    """Payload shape used by the sync/scraper pipeline before persistence."""


__all__ = [
    "DrugBase",
    "DrugCreate",
    "DrugLookupRequest",
    "DrugRead",
    "DrugSyncPayload",
    "DrugUpdate",
    "DrugVerificationResponse",
]
