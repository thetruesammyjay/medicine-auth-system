from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Drug(Base):
    """Database model for a NAFDAC-registered medicine record."""

    __tablename__ = "drugs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nafdac_number: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    drug_name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    manufacturer: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(64), default="active", nullable=False)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    batch_number: Mapped[str | None] = mapped_column(String(128), nullable=True)
    active_ingredient: Mapped[str | None] = mapped_column(String(255), nullable=True)
    pack_size: Mapped[str | None] = mapped_column(String(128), nullable=True)
    barcode: Mapped[str | None] = mapped_column(String(128), unique=True, index=True, nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=True, server_default=func.true(), nullable=False)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            "Drug("
            f"id={self.id!r}, nafdac_number={self.nafdac_number!r}, "
            f"drug_name={self.drug_name!r}, manufacturer={self.manufacturer!r}"
            ")"
        )

    @property
    def expiry(self) -> date | None:
        """Compatibility alias for API responses and older code paths."""

        return self.expiry_date
