"""
Publishing Pipeline Service with Retry Handling, Queue Integration, and Status Auditing.
"""

from datetime import datetime, timezone
import logging
import uuid
from typing import Sequence
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.dashboard import PostApprovalStatus, PostItem
from backend.src.models.publishing import PublishingLog, PublishingStatus
from backend.src.publishing.registry import PublisherRegistry
from backend.src.repositories.dashboard import PostItemRepository
from backend.src.repositories.publishing import PublishingLogRepository
from backend.src.schemas.publishing import PublishingItemPayload, PublishResult

logger = logging.getLogger(__name__)


class PublishingPipelineService:
    """Service orchestrating content preparation, platform publishing dispatch, retries, and status tracking."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.log_repo = PublishingLogRepository(session)
        self.post_repo = PostItemRepository(session)

    async def publish_post(self, post_id: uuid.UUID) -> PublishingLog:
        """Executes full publishing pipeline for an approved PostItem."""
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise ValueError(f"Post with ID '{post_id}' not found.")

        if post.status != PostApprovalStatus.APPROVED:
            raise ValueError(f"Cannot publish post '{post_id}' with status '{post.status}'. Must be APPROVED.")

        # Create initial audit log in PUBLISHING status
        log = PublishingLog(
            post_id=post.id,
            platform=post.platform,
            status=PublishingStatus.PUBLISHING,
            attempts=1,
            max_retries=3,
            payload_snapshot={
                "topic": post.topic,
                "caption_text": post.caption_text,
                "translated_text": post.translated_text,
                "image_prompt": post.image_prompt,
            },
        )
        log = await self.log_repo.create(log)

        # Build payload object
        payload = PublishingItemPayload(
            post_id=post.id,
            platform=post.platform,
            topic=post.topic,
            caption_text=post.translated_text or post.caption_text,
            translated_text=post.translated_text,
            image_prompt=post.image_prompt,
        )

        # Dispatch to registered provider
        try:
            publisher = PublisherRegistry.get_publisher(post.platform)
            result: PublishResult = await publisher.publish(payload)

            if result.success:
                log.status = PublishingStatus.PUBLISHED
                log.external_post_id = result.external_post_id
                log.published_at = result.published_at or datetime.now(timezone.utc)
                post.status = PostApprovalStatus.PUBLISHED
                await self.post_repo.update(post)
            else:
                log.status = PublishingStatus.FAILED
                log.error_message = result.error_message

        except Exception as exc:
            logger.error("Publishing failed for post '%s': %s", post_id, str(exc))
            log.status = PublishingStatus.FAILED
            log.error_message = str(exc)

        return await self.log_repo.update(log)

    async def retry_failed_publish(self, log_id: uuid.UUID) -> PublishingLog:
        """Retries a failed publishing log execution with attempt incrementing."""
        log = await self.log_repo.get_by_id(log_id)
        if not log:
            raise ValueError(f"PublishingLog with ID '{log_id}' not found.")

        if log.status != PublishingStatus.FAILED:
            raise ValueError(f"Cannot retry log '{log_id}' with status '{log.status}'. Must be FAILED.")

        if log.attempts >= log.max_retries:
            raise ValueError(f"Maximum retry attempts ({log.max_retries}) reached for log '{log_id}'.")

        log.attempts += 1
        log.status = PublishingStatus.RETRYING
        await self.log_repo.update(log)

        # Re-dispatch payload
        post = await self.post_repo.get_by_id(log.post_id)
        if not post:
            raise ValueError(f"Post with ID '{log.post_id}' not found.")

        payload = PublishingItemPayload(
            post_id=post.id,
            platform=post.platform,
            topic=post.topic,
            caption_text=post.translated_text or post.caption_text,
            translated_text=post.translated_text,
            image_prompt=post.image_prompt,
        )

        try:
            publisher = PublisherRegistry.get_publisher(post.platform)
            result = await publisher.publish(payload)

            if result.success:
                log.status = PublishingStatus.PUBLISHED
                log.external_post_id = result.external_post_id
                log.published_at = result.published_at or datetime.now(timezone.utc)
                log.error_message = None
                post.status = PostApprovalStatus.PUBLISHED
                await self.post_repo.update(post)
            else:
                log.status = PublishingStatus.FAILED
                log.error_message = result.error_message
        except Exception as exc:
            log.status = PublishingStatus.FAILED
            log.error_message = str(exc)

        return await self.log_repo.update(log)

    async def list_history(
        self, status_filter: PublishingStatus | None = None, skip: int = 0, limit: int = 100
    ) -> Sequence[PublishingLog]:
        """Lists publishing execution history logs."""
        if status_filter:
            return await self.log_repo.get_by_status(status_filter, skip=skip, limit=limit)
        return await self.log_repo.get_multi(skip=skip, limit=limit)
