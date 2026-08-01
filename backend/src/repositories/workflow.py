"""
Workflow Repository Layer.
"""

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.workflow import WorkflowDefinition, WorkflowExecution
from backend.src.repositories.base import BaseRepository


class WorkflowRepository(BaseRepository[WorkflowDefinition]):
    """Repository handling WorkflowDefinition operations."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(WorkflowDefinition, session)


class WorkflowExecutionRepository(BaseRepository[WorkflowExecution]):
    """Repository handling WorkflowExecution operations."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(WorkflowExecution, session)

    async def get_with_logs(self, execution_id: uuid.UUID) -> WorkflowExecution | None:
        """Retrieves a workflow execution with all attached node logs."""
        stmt = select(WorkflowExecution).where(WorkflowExecution.id == execution_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
