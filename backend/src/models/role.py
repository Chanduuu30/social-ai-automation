"""
Role ORM Model Definition.
"""

from sqlalchemy import String, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin
from backend.src.models.permission import Permission, role_permissions

# Association table mapping Users <-> Roles
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", ForeignKey("user.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", ForeignKey("role.id", ondelete="CASCADE"), primary_key=True),
)


class Role(Base, UUIDMixin, TimestampMixin):
    """Role model defining access tiers (e.g. 'Admin', 'Editor', 'Viewer')."""

    name: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)

    permissions: Mapped[list[Permission]] = relationship(
        "Permission", secondary=role_permissions, back_populates="roles", lazy="selectin"
    )
    users: Mapped[list["User"]] = relationship(  # type: ignore # noqa: F821
        "User", secondary=user_roles, back_populates="roles", lazy="selectin"
    )
