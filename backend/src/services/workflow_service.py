"""
Workflow Business Logic Service Layer.
"""

from datetime import datetime, timezone
from typing import Any, Sequence
import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.workflow import ExecutionStatus, WorkflowDefinition, WorkflowExecution
from backend.src.repositories.workflow import WorkflowExecutionRepository, WorkflowRepository
from backend.src.schemas.workflow import DAGStructure, WorkflowDefinitionCreate
from backend.src.workflow.engine import WorkflowEngine


class WorkflowService:
    """Service orchestrating Workflow Definitions and Executions."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.wf_repo = WorkflowRepository(session)
        self.exec_repo = WorkflowExecutionRepository(session)

    async def create_definition(self, wf_in: WorkflowDefinitionCreate) -> WorkflowDefinition:
        """Validates DAG structure and persists new WorkflowDefinition."""
        # Validate DAG topology
        WorkflowEngine(wf_in.dag_structure)

        wf_def = WorkflowDefinition(
            name=wf_in.name,
            description=wf_in.description,
            is_active=True,
            dag_structure=wf_in.dag_structure.model_dump(),
        )
        return await self.wf_repo.create(wf_def)

    async def list_definitions(self, skip: int = 0, limit: int = 100) -> Sequence[WorkflowDefinition]:
        """Lists active workflow definitions."""
        return await self.wf_repo.get_multi(skip=skip, limit=limit)

    async def get_definition(self, wf_id: uuid.UUID) -> WorkflowDefinition:
        """Retrieves single workflow definition by ID."""
        wf_def = await self.wf_repo.get_by_id(wf_id)
        if not wf_def:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workflow definition '{wf_id}' not found.",
            )
        return wf_def

    async def execute_workflow(
        self, wf_id: uuid.UUID, initial_context: dict[str, Any]
    ) -> WorkflowExecution:
        """Triggers asynchronous DAG workflow execution run."""
        wf_def = await self.get_definition(wf_id)
        dag_structure = DAGStructure(**wf_def.dag_structure)

        # Create execution tracking record in DB
        execution = WorkflowExecution(
            workflow_id=wf_def.id,
            status=ExecutionStatus.RUNNING,
            initial_context=initial_context,
            started_at=datetime.now(timezone.utc),
        )
        execution = await self.exec_repo.create(execution)

        engine = WorkflowEngine(dag_structure, session=self.session)
        try:
            final_context = await engine.execute(execution.id, initial_context)
            execution.status = ExecutionStatus.COMPLETED
            execution.final_context = final_context
            execution.finished_at = datetime.now(timezone.utc)
        except Exception as exc:
            execution.status = ExecutionStatus.FAILED
            execution.error_message = str(exc)
            execution.finished_at = datetime.now(timezone.utc)
            await self.exec_repo.update(execution)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Workflow execution failed: {exc}",
            ) from exc

        await self.exec_repo.update(execution)
        return execution

    async def get_execution_history(self, execution_id: uuid.UUID) -> WorkflowExecution:
        """Retrieves workflow execution run and attached node logs."""
        execution = await self.exec_repo.get_with_logs(execution_id)
        if not execution:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workflow execution '{execution_id}' not found.",
            )
        return execution
