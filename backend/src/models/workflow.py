"""
Workflow Engine ORM Models.

Stores workflow definitions, execution run states, and detailed per-node execution logs.
"""

from datetime import datetime
from enum import Enum as PyEnum
import uuid
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, SoftDeleteMixin, utc_now

# Multi-dialect JSON column type (PostgreSQL JSONB in prod, standard JSON in SQLite/testing)
JSON_TYPE = JSON().with_variant(JSONB, "postgresql")


class ExecutionStatus(str, PyEnum):
    """Workflow and Node execution state enum."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"
    CANCELLED = "CANCELLED"


class WorkflowDefinition(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """Workflow Definition storing graph layout, nodes configuration, and edges."""

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    
    # Store DAG nodes and edges as JSON
    dag_structure: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)

    executions: Mapped[list["WorkflowExecution"]] = relationship(
        "WorkflowExecution", back_populates="definition", cascade="all, delete-orphan", lazy="selectin"
    )


class WorkflowExecution(Base, UUIDMixin, TimestampMixin):
    """Workflow Execution Instance recording a specific run."""

    workflow_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("workflow_definition.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[ExecutionStatus] = mapped_column(
        Enum(ExecutionStatus), default=ExecutionStatus.PENDING, nullable=False, index=True
    )
    
    initial_context: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)
    final_context: Mapped[dict | None] = mapped_column(JSON_TYPE, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    definition: Mapped[WorkflowDefinition] = relationship("WorkflowDefinition", back_populates="executions")
    node_logs: Mapped[list["NodeExecutionLog"]] = relationship(
        "NodeExecutionLog", back_populates="execution", cascade="all, delete-orphan", lazy="selectin"
    )


class NodeExecutionLog(Base, UUIDMixin):
    """Detailed per-node execution audit log within a workflow run."""

    execution_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("workflow_execution.id", ondelete="CASCADE"), nullable=False, index=True
    )
    node_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    node_type: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[ExecutionStatus] = mapped_column(
        Enum(ExecutionStatus), default=ExecutionStatus.PENDING, nullable=False
    )
    
    input_data: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)
    output_data: Mapped[dict | None] = mapped_column(JSON_TYPE, nullable=True)
    error_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    attempt_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    execution: Mapped[WorkflowExecution] = relationship("WorkflowExecution", back_populates="node_logs")
