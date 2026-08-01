"""
Core Async DAG Workflow Execution Engine.

Validates DAG graph topology, handles parallel execution branches via asyncio.gather,
evaluates conditional routing, manages node retries, performs compensation rollbacks on failure,
and logs per-node execution audit history into PostgreSQL.
"""

import asyncio
from collections import defaultdict, deque
from datetime import datetime, timezone
from typing import Any
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.logging import logger
from backend.src.models.workflow import ExecutionStatus, NodeExecutionLog, WorkflowExecution
from backend.src.schemas.workflow import DAGStructure, NodeConfig
from backend.src.workflow.node_base import BaseNode
from backend.src.workflow.nodes import NodeFactory


class WorkflowEngine:
    """Async DAG Execution Engine."""

    def __init__(self, dag: DAGStructure, session: AsyncSession | None = None) -> None:
        self.dag = dag
        self.session = session
        self.nodes_map: dict[str, NodeConfig] = {node.id: node for node in dag.nodes}
        self.in_degree: dict[str, int] = {node.id: 0 for node in dag.nodes}
        self.adj_list: dict[str, list[str]] = defaultdict(list)
        self.edges_by_source: dict[str, list[Any]] = defaultdict(list)

        for edge in dag.edges:
            if edge.source not in self.nodes_map or edge.target not in self.nodes_map:
                raise ValueError(f"Invalid edge connecting non-existent nodes: {edge.source} -> {edge.target}")
            self.adj_list[edge.source].append(edge.target)
            self.in_degree[edge.target] += 1
            self.edges_by_source[edge.source].append(edge)

        self._validate_dag()

    def _validate_dag(self) -> None:
        """Validates that the graph is a valid Directed Acyclic Graph (DAG) with no cycles."""
        in_degree_copy = self.in_degree.copy()
        queue = deque([node_id for node_id, count in in_degree_copy.items() if count == 0])
        visited_count = 0

        while queue:
            node_id = queue.popleft()
            visited_count += 1
            for neighbor in self.adj_list[node_id]:
                in_degree_copy[neighbor] -= 1
                if in_degree_copy[neighbor] == 0:
                    queue.append(neighbor)

        if visited_count != len(self.nodes_map):
            raise ValueError("Invalid Workflow Graph: Cycle detected in DAG structure.")

    async def execute(
        self,
        execution_id: uuid.UUID,
        initial_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Executes the workflow graph with initial JSON context payload.

        Args:
            execution_id: WorkflowExecution DB primary key.
            initial_context: Initial JSON payload dictionary.

        Returns:
            dict[str, Any]: Final mutated JSON context.
        """
        logger.info(f"Starting Workflow Execution [{execution_id}] with {len(self.nodes_map)} nodes.")
        context = initial_context.copy()
        completed_nodes: list[tuple[BaseNode, dict[str, Any]]] = []
        pending_in_degree = self.in_degree.copy()
        
        # Start nodes with 0 incoming dependencies
        ready_nodes = [node_id for node_id, count in pending_in_degree.items() if count == 0]
        
        try:
            while ready_nodes:
                # Group current layer of ready nodes for parallel execution
                current_batch = ready_nodes
                ready_nodes = []

                logger.info(f"Executing parallel batch of nodes: {current_batch}")
                
                # Execute batch concurrently using asyncio.gather
                tasks = [
                    self._execute_single_node(node_id, context, execution_id)
                    for node_id in current_batch
                ]
                batch_results = await asyncio.gather(*tasks, return_exceptions=True)

                for node_id, result in zip(current_batch, batch_results):
                    if isinstance(result, Exception):
                        logger.error(f"Node [{node_id}] raised error during execution: {result}")
                        raise result
                    
                    node_instance, output_updates = result
                    context.update(output_updates)
                    completed_nodes.append((node_instance, output_updates))

                    # Resolve downstream target edges & evaluate conditional routing
                    for edge in self.edges_by_source[node_id]:
                        target_id = edge.target
                        
                        # Evaluate conditional edge filtering if edge specifies condition_value
                        if edge.condition_value is not None:
                            branch_res = output_updates.get("_branch_condition", True)
                            if branch_res != edge.condition_value:
                                logger.info(f"Skipping edge {node_id} -> {target_id} due to condition mismatch.")
                                self._skip_subgraph(target_id, pending_in_degree)
                                continue

                        pending_in_degree[target_id] -= 1
                        if pending_in_degree[target_id] == 0:
                            ready_nodes.append(target_id)

            logger.info(f"Workflow Execution [{execution_id}] completed successfully.")
            return context

        except Exception as workflow_exc:
            logger.error(f"Workflow Execution [{execution_id}] failed: {workflow_exc}. Triggering rollback...")
            await self._rollback_completed_nodes(completed_nodes, context)
            raise workflow_exc

    async def _execute_single_node(
        self,
        node_id: str,
        context: dict[str, Any],
        execution_id: uuid.UUID,
    ) -> tuple[BaseNode, dict[str, Any]]:
        """Executes a single node with retries and logs execution metrics to DB."""
        node_config = self.nodes_map[node_id]
        node_instance = NodeFactory.create_node(
            type_name=node_config.type,
            node_id=node_config.id,
            name=node_config.name,
            parameters=node_config.parameters,
            max_retries=node_config.max_retries,
            retry_delay=node_config.retry_delay_seconds,
        )

        input_snapshot = context.copy()
        output_data: dict[str, Any] = {}
        err_msg: str | None = None
        status = ExecutionStatus.COMPLETED

        try:
            output_data, attempts, duration_ms = await node_instance.execute_with_retry(input_snapshot)
        except Exception as exc:
            status = ExecutionStatus.FAILED
            err_msg = str(exc)
            attempts = node_config.max_retries + 1
            duration_ms = 0
            raise exc
        finally:
            if self.session is not None:
                log_entry = NodeExecutionLog(
                    execution_id=execution_id,
                    node_id=node_id,
                    node_type=node_config.type,
                    status=status,
                    input_data=input_snapshot,
                    output_data=output_data,
                    error_details=err_msg,
                    attempt_count=attempts,
                    duration_ms=duration_ms,
                    executed_at=datetime.now(timezone.utc),
                )
                self.session.add(log_entry)
                await self.session.flush()

        return node_instance, output_data

    async def _rollback_completed_nodes(
        self,
        completed_nodes: list[tuple[BaseNode, dict[str, Any]]],
        context: dict[str, Any],
    ) -> None:
        """Executes compensation rollbacks for previously completed nodes in reverse order."""
        for node_instance, _ in reversed(completed_nodes):
            try:
                logger.info(f"Rolling back Node [{node_instance.node_id}] ({node_instance.name})")
                await node_instance.rollback(context)
            except Exception as rollback_err:
                logger.error(f"Error during rollback of Node [{node_instance.node_id}]: {rollback_err}")

    def _skip_subgraph(self, target_id: str, pending_in_degree: dict[str, int]) -> None:
        """Decrements dependencies and skips downstream unreachable nodes when condition fails."""
        stack = [target_id]
        while stack:
            curr = stack.pop()
            pending_in_degree[curr] = -1  # Mark skipped
            for neighbor in self.adj_list[curr]:
                pending_in_degree[neighbor] -= 1
                if pending_in_degree[neighbor] == 0:
                    stack.append(neighbor)
