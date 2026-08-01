"""
Abstract Base Class for Provider-Based Social Media Publishers.
"""

from abc import ABC, abstractmethod
from backend.src.schemas.publishing import PublishingItemPayload, PublishResult


class BaseSocialPublisher(ABC):
    """Abstract interface that all platform social publisher providers must implement."""

    @property
    @abstractmethod
    def platform_name(self) -> str:
        """Returns uppercase platform identifier (e.g. INSTAGRAM, FACEBOOK)."""
        pass

    @abstractmethod
    async def publish(self, payload: PublishingItemPayload) -> PublishResult:
        """Executes social media publishing for the given platform payload."""
        pass
