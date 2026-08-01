"""
User Database Repository Implementation.
"""

from select import select
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.user import User
from backend.src.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository handling custom User database queries."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> User | None:
        """Retrieves a single user by email address."""
        stmt = select(User).where(User.email == email.strip().lower(), User.is_deleted == False)  # noqa: E712
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
