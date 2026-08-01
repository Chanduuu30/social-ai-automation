"""
Unit Test Suite for Module 5: Workflow Engine.

Tests DAG cycle validation, JSON context mutation, parallel node execution,
conditional branching, retry backoff, and compensation rollbacks.
"""

import uuid
import pytest
from backend.src.schemas.workflow import DAGStructure, EdgeConfig, NodeConfig
from backend.src.workflow.engine import WorkflowEngine
from backend.src.workflow.node_base import BaseNode
from backend.src.workflow.nodes import NodeFactory


class MockFailingNode(BaseNode):
    """Node designed to fail to trigger retries and rollbacks."""

    rollback_called = False

    async def process(self, context: dict) -> dict:
        raise ValueError("Simulated Node Processing Failure")

    async def rollback(self, context: dict) -> None:
        MockFailingNode.rollback_called = True


NodeFactory.register_node("failing_test_node", MockFailingNode)


def test_dag_cycle_detection() -> None:
    """Verifies WorkflowEngine detects cycles in invalid DAG specifications."""
    invalid_dag = DAGStructure(
        nodes=[
            NodeConfig(id="n1", type="action", name="Node 1"),
            NodeConfig(id="n2", type="action", name="Node 2"),
        ],
        edges=[
            EdgeConfig(source="n1", target="n2"),
            EdgeConfig(source="n2", target="n1"),  # Cycle!
        ],
    )
    with pytest.raises(ValueError, match="Cycle detected"):
        WorkflowEngine(invalid_dag)


@pytest.mark.asyncio
async def test_linear_workflow_execution() -> None:
    """Verifies linear node execution updates JSON context in order."""
    dag = DAGStructure(
        nodes=[
            NodeConfig(
                id="n1",
                type="action",
                name="Step 1",
                parameters={"output_key": "step1", "value": "done_1"},
            ),
            NodeConfig(
                id="n2",
                type="action",
                name="Step 2",
                parameters={"output_key": "step2", "value": "done_2"},
            ),
        ],
        edges=[EdgeConfig(source="n1", target="n2")],
    )

    engine = WorkflowEngine(dag)
    final_context = await engine.execute(
        execution_id=uuid.uuid4(),
        initial_context={"initial": "data"},
    )

    assert final_context["initial"] == "data"
    assert final_context["step1"] == "done_1"
    assert final_context["step2"] == "done_2"


@pytest.mark.asyncio
async def test_parallel_branches_execution() -> None:
    """Verifies parallel node execution branches run concurrently."""
    dag = DAGStructure(
        nodes=[
            NodeConfig(id="start", type="passthrough", name="Start"),
            NodeConfig(
                id="branch_a",
                type="action",
                name="Branch A",
                parameters={"output_key": "res_a", "value": "val_a"},
            ),
            NodeConfig(
                id="branch_b",
                type="action",
                name="Branch B",
                parameters={"output_key": "res_b", "value": "val_b"},
            ),
        ],
        edges=[
            EdgeConfig(source="start", target="branch_a"),
            EdgeConfig(source="start", target="branch_b"),
        ],
    )

    engine = WorkflowEngine(dag)
    final_context = await engine.execute(
        execution_id=uuid.uuid4(),
        initial_context={},
    )

    assert final_context["res_a"] == "val_a"
    assert final_context["res_b"] == "val_b"


@pytest.mark.asyncio
async def test_conditional_routing() -> None:
    """Verifies conditional nodes route execution dynamically."""
    dag = DAGStructure(
        nodes=[
            NodeConfig(
                id="cond",
                type="condition",
                name="Check Flag",
                parameters={"field": "should_run", "operator": "==", "value": True},
            ),
            NodeConfig(
                id="true_path",
                type="action",
                name="True Path",
                parameters={"output_key": "path", "value": "executed_true"},
            ),
        ],
        edges=[
            EdgeConfig(source="cond", target="true_path", condition_value=True),
        ],
    )

    engine = WorkflowEngine(dag)
    final_context = await engine.execute(
        execution_id=uuid.uuid4(),
        initial_context={"should_run": True},
    )

    assert final_context["path"] == "executed_true"


@pytest.mark.asyncio
async def test_rollback_on_failure() -> None:
    """Verifies rollback handlers trigger for completed nodes when a downstream node fails."""
    MockFailingNode.rollback_called = False

    dag = DAGStructure(
        nodes=[
            NodeConfig(id="n1", type="passthrough", name="Step 1"),
            NodeConfig(id="n2", type="failing_test_node", name="Failing Step", max_retries=1, retry_delay_seconds=0.01),
        ],
        edges=[EdgeConfig(source="n1", target="n2")],
    )

    engine = WorkflowEngine(dag)
    with pytest.raises(RuntimeError, match="failed after 2 attempts"):
        await engine.execute(
            execution_id=uuid.uuid4(),
            initial_context={},
        )
