"""
Workflow Engine Pydantic Validation Schemas.
"""

from datetime import datetime
from typing import Any
import uuid
from pydantic import BaseModel, ConfigDict, Field
from backend.src.models.workflow import ExecutionStatus


class NodeConfig(BaseModel):
    """Workflow Graph Node Configuration."""

    id: str = Field(description="Unique node identifier in DAG graph")
    type: str = Field(description="Registered node handler type (e.g. 'action', 'condition', 'parallel')")
    name: str = Field(description="Human readable node title")
    parameters: dict[str, Any] = Field(default_factory=dict, description="Node parameters and runtime settings")
    max_retries: int = Field(default=3, ge=0, description="Max retry attempts on failure")
    retry_delay_seconds: float = Field(default=1.0, ge=0.0, description="Delay between retries")


class EdgeConfig(BaseModel):
    """Workflow Graph Edge Configuration connecting nodes."""

    source: str = Field(description="Source node ID")
    target: str = Field(description="Target node ID")
    condition_value: bool | str | None = Field(default=None, description="Optional condition match value")


class DAGStructure(BaseModel):
    """Complete DAG Graph Specification."""

    nodes: list[NodeConfig]
    edges: list[EdgeConfig]


class WorkflowDefinitionCreate(BaseModel):
    """Schema for creating a new workflow definition."""

    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    dag_structure: DAGStructure


class WorkflowDefinitionResponse(BaseModel):
    """Schema for workflow definition responses."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str | None
    is_active: bool
    dag_structure: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class WorkflowExecuteRequest(BaseModel):
    """Schema for triggering workflow execution."""

    initial_context: dict[str, Any] = Field(default_factory=dict, description="JSON input context")


class NodeLogResponse(BaseModel):
    """Schema for individual node execution audit logs."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    node_id: str
    node_type: str
    status: ExecutionStatus
    input_data: dict[str, Any]
    output_data: dict[str, Any] | None
    error_details: str | None
    attempt_count: int
    duration_ms: int
    executed_at: datetime


class WorkflowExecutionResponse(BaseModel):
    """Schema for workflow execution instance results."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workflow_id: uuid.UUID
    status: ExecutionStatus
    initial_context: dict[str, Any]
    final_context: dict[str, Any] | None
    error_message: str | None
    started_at: datetime
    finished_at: datetime | None
    node_logs: list[NodeLogResponse] = []
