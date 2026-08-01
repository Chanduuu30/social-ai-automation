"""
Common Reusable SQLAlchemy Model Mixins.

Provides UUID primary keys, UTC timestamp tracking, soft deletion flags,
and audit trail columns for domain models.
"""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Uuid
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

# Multi-dialect UUID column type (PostgreSQL native UUID in prod, standard Uuid in SQLite/testing)
UUID_TYPE = Uuid().with_variant(PG_UUID(as_uuid=True), "postgresql")


def generate_uuid() -> uuid.UUID:
    """Generates a cryptographically secure random UUID4."""
    return uuid.uuid4()


def utc_now() -> datetime:
    """Returns current datetime in UTC timezone."""
    return datetime.now(timezone.utc)


class UUIDMixin:
    """Mixin providing a primary key UUID v4 column."""

    id: Mapped[uuid.UUID] = mapped_column(
        UUID_TYPE,
        primary_key=True,
        default=generate_uuid,
        index=True,
        doc="Unique identifier (UUID v4)",
    )


class TimestampMixin:
    """Mixin providing UTC created_at and updated_at timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
        index=True,
        doc="Timestamp when record was created (UTC)",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
        doc="Timestamp when record was last updated (UTC)",
    )


class SoftDeleteMixin:
    """Mixin providing soft-deletion state columns."""

    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
        doc="Flag indicating if record has been soft deleted",
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        default=None,
        nullable=True,
        doc="Timestamp when record was soft deleted (UTC)",
    )

    def soft_delete(self) -> None:
        """Marks entity as soft deleted."""
        self.is_deleted = True
        self.deleted_at = utc_now()

    def restore(self) -> None:
        """Restores a soft-deleted entity."""
        self.is_deleted = False
        self.deleted_at = None
