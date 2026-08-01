"""
Workflow Engine REST API Controllers.
"""

from typing import Sequence
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_async_session
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.models.workflow import WorkflowDefinition, WorkflowExecution
from backend.src.schemas.workflow import (
    WorkflowDefinitionCreate,
    WorkflowDefinitionResponse,
    WorkflowExecuteRequest,
    WorkflowExecutionResponse,
)
from backend.src.services.workflow_service import WorkflowService

router = APIRouter(prefix="/workflows", tags=["Workflow Engine"])


@router.post(
    "/",
    response_model=WorkflowDefinitionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new workflow definition",
)
async def create_workflow(
    wf_in: WorkflowDefinitionCreate,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> WorkflowDefinition:
    """Creates a new node-based DAG workflow definition."""
    service = WorkflowService(session)
    return await service.create_definition(wf_in)


@router.get(
    "/",
    response_model=list[WorkflowDefinitionResponse],
    summary="List all workflow definitions",
)
async def list_workflows(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> Sequence[WorkflowDefinition]:
    """Lists registered workflow definitions."""
    service = WorkflowService(session)
    return await service.list_definitions(skip=skip, limit=limit)


@router.post(
    "/{workflow_id}/execute",
    response_model=WorkflowExecutionResponse,
    summary="Trigger workflow DAG execution",
)
async def execute_workflow(
    workflow_id: uuid.UUID,
    payload: WorkflowExecuteRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> WorkflowExecution:
    """Triggers execution of a workflow DAG using provided JSON initial context."""
    service = WorkflowService(session)
    return await service.execute_workflow(workflow_id, payload.initial_context)


@router.get(
    "/executions/{execution_id}",
    response_model=WorkflowExecutionResponse,
    summary="Get workflow execution run history and node logs",
)
async def get_execution_history(
    execution_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> WorkflowExecution:
    """Retrieves status, context, and per-node execution audit logs for a workflow run."""
    service = WorkflowService(session)
    return await service.get_execution_history(execution_id)
