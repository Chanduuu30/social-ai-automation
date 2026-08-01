"""
Abstract Base Node Definition for Workflow Engine.

Defines the contract for node execution, retries, compensation rollbacks, and JSON context mutation.
"""

from abc import ABC, abstractmethod
import asyncio
import time
from typing import Any
from backend.src.core.logging import logger


class BaseNode(ABC):
    """Abstract Base Class for all executable workflow nodes."""

    def __init__(
        self,
        node_id: str,
        name: str,
        parameters: dict[str, Any] | None = None,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ) -> None:
        self.node_id = node_id
        self.name = name
        self.parameters = parameters or {}
        self.max_retries = max_retries
        self.retry_delay = retry_delay

    @abstractmethod
    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        """Core node business logic. Accepts JSON context, returns context mutation updates.

        Args:
            context: Shared immutable workflow JSON context dictionary.

        Returns:
            dict[str, Any]: Dictionary of keys/values to merge into global workflow context.
        """
        pass

    async def rollback(self, context: dict[str, Any]) -> None:
        """Compensation handler executed if a downstream node fails in the workflow DAG.

        Override in subclasses to perform cleanups (e.g. deleting created drafts, undoing transactions).
        """
        logger.info(f"Node [{self.node_id} ({self.name})] - No compensation rollback defined.")

    async def execute_with_retry(self, context: dict[str, Any]) -> tuple[dict[str, Any], int, int]:
        """Executes node logic with configured retries and backoff.

        Returns:
            Tuple of (output_updates, attempts_count, duration_ms)
        """
        attempts = 0
        last_exception: Exception | None = None
        start_time = time.perf_counter()

        while attempts <= self.max_retries:
            attempts += 1
            try:
                logger.debug(f"Executing Node [{self.node_id}] (Attempt {attempts}/{self.max_retries + 1})")
                result_updates = await self.process(context)
                duration_ms = int((time.perf_counter() - start_time) * 1000)
                return result_updates, attempts, duration_ms
            except Exception as exc:
                last_exception = exc
                logger.warning(
                    f"Node [{self.node_id}] failed on attempt {attempts}: {exc}. "
                    f"{'Retrying in ' + str(self.retry_delay) + 's...' if attempts <= self.max_retries else 'Max retries reached.'}"
                )
                if attempts <= self.max_retries:
                    await asyncio.sleep(self.retry_delay * (2 ** (attempts - 1)))  # Exponential backoff

        duration_ms = int((time.perf_counter() - start_time) * 1000)
        raise RuntimeError(f"Node [{self.node_id}] failed after {attempts} attempts: {last_exception}") from last_exception
