"""
Publisher Provider Factory Registry.
"""

from typing import Dict, Type
from backend.src.publishing.base import BaseSocialPublisher
from backend.src.publishing.providers.mock_publishers import (
    MockFacebookPublisher,
    MockInstagramPublisher,
    MockLinkedInPublisher,
    MockTwitterPublisher,
)


class PublisherRegistry:
    """Registry managing platform social publisher provider instances."""

    _providers: Dict[str, Type[BaseSocialPublisher]] = {
        "INSTAGRAM": MockInstagramPublisher,
        "FACEBOOK": MockFacebookPublisher,
        "LINKEDIN": MockLinkedInPublisher,
        "TWITTER": MockTwitterPublisher,
    }

    @classmethod
    def register(cls, platform: str, provider_cls: Type[BaseSocialPublisher]) -> None:
        """Dynamically registers a new platform publisher provider."""
        cls._providers[platform.upper()] = provider_cls

    @classmethod
    def get_publisher(cls, platform: str) -> BaseSocialPublisher:
        """Instantiates and returns the publisher provider for the given platform string."""
        platform_key = platform.upper()
        if platform_key not in cls._providers:
            raise KeyError(
                f"No publishing provider registered for platform '{platform}'. Available: {list(cls._providers.keys())}"
            )
        return cls._providers[platform_key]()
