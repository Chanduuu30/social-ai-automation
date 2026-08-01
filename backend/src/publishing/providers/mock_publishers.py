"""
Mock Provider Implementations for Instagram, Facebook, LinkedIn, and Twitter/X.

Designed for provider-based extension without calling paid APIs.
"""

from datetime import datetime, timezone
import uuid

from backend.src.publishing.base import BaseSocialPublisher
from backend.src.schemas.publishing import PublishingItemPayload, PublishResult


class MockInstagramPublisher(BaseSocialPublisher):
    """Mock publisher provider for Instagram Graph API."""

    @property
    def platform_name(self) -> str:
        return "INSTAGRAM"

    async def publish(self, payload: PublishingItemPayload) -> PublishResult:
        if not payload.caption_text:
            return PublishResult(
                success=False,
                platform=self.platform_name,
                error_message="Instagram caption text cannot be empty.",
            )

        external_id = f"ig_post_{uuid.uuid4().hex[:12]}"
        return PublishResult(
            success=True,
            platform=self.platform_name,
            external_post_id=external_id,
            published_at=datetime.now(timezone.utc),
        )


class MockFacebookPublisher(BaseSocialPublisher):
    """Mock publisher provider for Facebook Page Feed API."""

    @property
    def platform_name(self) -> str:
        return "FACEBOOK"

    async def publish(self, payload: PublishingItemPayload) -> PublishResult:
        external_id = f"fb_post_{uuid.uuid4().hex[:12]}"
        return PublishResult(
            success=True,
            platform=self.platform_name,
            external_post_id=external_id,
            published_at=datetime.now(timezone.utc),
        )


class MockLinkedInPublisher(BaseSocialPublisher):
    """Mock publisher provider for LinkedIn UGC Post API."""

    @property
    def platform_name(self) -> str:
        return "LINKEDIN"

    async def publish(self, payload: PublishingItemPayload) -> PublishResult:
        external_id = f"li_ugc_{uuid.uuid4().hex[:12]}"
        return PublishResult(
            success=True,
            platform=self.platform_name,
            external_post_id=external_id,
            published_at=datetime.now(timezone.utc),
        )


class MockTwitterPublisher(BaseSocialPublisher):
    """Mock publisher provider for Twitter/X Tweet API."""

    @property
    def platform_name(self) -> str:
        return "TWITTER"

    async def publish(self, payload: PublishingItemPayload) -> PublishResult:
        # Validate Twitter length limit (280 chars)
        content_len = len(payload.caption_text)
        if content_len > 280:
            return PublishResult(
                success=False,
                platform=self.platform_name,
                error_message=f"Tweet length ({content_len} chars) exceeds 280 character limit.",
            )

        external_id = f"tweet_{uuid.uuid4().hex[:12]}"
        return PublishResult(
            success=True,
            platform=self.platform_name,
            external_post_id=external_id,
            published_at=datetime.now(timezone.utc),
        )
