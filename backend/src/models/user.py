"""
User ORM Model Definition.
"""

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, SoftDeleteMixin
from backend.src.models.role import Role, user_roles


class User(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """User account entity storing credentials, access flags, and role assignments."""

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    roles: Mapped[list[Role]] = relationship(
        "Role", secondary=user_roles, back_populates="users", lazy="selectin"
    )

    def has_permission(self, permission_name: str) -> bool:
        """Checks if user holds a specific permission through assigned roles."""
        if self.is_superuser:
            return True
        for role in self.roles:
            for perm in role.permissions:
                if perm.name == permission_name:
                    return True
        return False
