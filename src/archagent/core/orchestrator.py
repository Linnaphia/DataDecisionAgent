"""Multi-agent orchestration engine.

The Orchestrator decomposes complex tasks into sub-tasks, routes them to
specialized agents, synthesizes results, and manages the iteration loop.
"""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from archagent.core.agent import (
    AgentMessage, AgentRole, BaseAgent, TaskResult,
)


@dataclass
class PipelineStep:
    """A single step in the orchestration pipeline."""
    agent_role: AgentRole
    task: str
    depends_on: list[AgentRole] = field(default_factory=list)
    context_merge: bool = True  # Merge previous results into context


@dataclass
class PipelineResult:
    """Complete result of an orchestrated pipeline execution."""
    task: str
    steps: list[TaskResult]
    final_output: Any
    total_artifacts: list[str]
    success: bool
    total_steps: int
    completed_steps: int
    error: str | None = None

    @property
    def success_rate(self) -> float:
        return self.completed_steps / max(self.total_steps, 1)


class AgentOrchestrator:
    """Orchestrates multi-agent collaboration for complex design tasks.

    The orchestrator implements a long-chain reasoning pipeline:

    1. Task Decomposition    — break complex task into specialized sub-tasks
    2. Agent Routing         — assign each sub-task to the right specialist
    3. Context Propagation   — pass results from upstream to downstream agents
    4. Parallel Execution    — run independent agents concurrently
    5. Result Synthesis      — merge agent outputs into coherent deliverables
    6. Quality Validation    — checker agent reviews all outputs
    7. Iterative Refinement  — loop back on validation failures

    Example pipeline for architectural design:

        DesignAgent → CADAgent  → CheckerAgent
                    → SUAgent   ↗
                    → DocAgent  ↗
    """

    def __init__(self):
        self._agents: dict[AgentRole, BaseAgent] = {}
        self._pipelines: dict[str, list[PipelineStep]] = {}

    def register_agent(self, agent: BaseAgent):
        """Register a specialized agent with the orchestrator."""
        self._agents[agent.role] = agent

    def register_pipeline(self, name: str, steps: list[PipelineStep]):
        """Register a named pipeline (sequence of agent tasks)."""
        self._pipelines[name] = steps

    def get_agent(self, role: AgentRole) -> BaseAgent:
        agent = self._agents.get(role)
        if not agent:
            raise ValueError(f"Agent '{role.value}' not registered")
        return agent

    def run_pipeline(self, pipeline_name: str, task: str,
                     initial_context: dict | None = None) -> PipelineResult:
        """Run a named pipeline end-to-end.

        This is the main entry point. It executes the full long-chain:
        decompose → execute steps (parallel where possible) → validate → merge.
        """
        if pipeline_name not in self._pipelines:
            raise ValueError(f"Pipeline '{pipeline_name}' not found. "
                             f"Available: {list(self._pipelines.keys())}")

        steps = self._pipelines[pipeline_name]
        context = initial_context or {"task": task}
        results: list[TaskResult] = []
        artifacts: list[str] = []

        # Phase 0: Task decomposition (orchestrator's own reasoning)
        decomposed = self._decompose_task(task, steps)

        # Phase 1: Execute steps with dependency ordering
        completed: dict[AgentRole, TaskResult] = {}
        remaining = list(steps)

        while remaining:
            batch = []
            for step in remaining:
                if all(dep in completed for dep in step.depends_on):
                    batch.append(step)

            if not batch:
                # Circular dependency or all remaining depend on failed steps
                break

            # Merge context from dependencies
            for step in batch:
                step_context = dict(context)
                if step.context_merge:
                    for dep_role in step.depends_on:
                        dep_result = completed.get(dep_role)
                        if dep_result and dep_result.success:
                            step_context[f"upstream_{dep_role.value}"] = (
                                dep_result.output
                            )
                step_context["sub_task"] = decomposed.get(step.agent_role, step.task)

            # Execute batch (potentially parallel)
            batch_results = self._execute_batch(batch, context)
            for result in batch_results:
                completed[result.agent] = result
                results.append(result)
                artifacts.extend(result.artifacts)

            remaining = [s for s in remaining if s.agent_role not in completed]

        # Phase 2: Quality validation (checker agent)
        validation = self._validate_results(results, artifacts)

        # Phase 3: If validation fails, attempt fixes
        if not validation.success and validation.error:
            fix_result = self._attempt_fix(validation, results, context)
            if fix_result:
                results.append(fix_result)
                artifacts.extend(fix_result.artifacts)

        return PipelineResult(
            task=task,
            steps=results,
            final_output=self._synthesize_output(results),
            total_artifacts=artifacts,
            success=all(r.success for r in results),
            total_steps=len(steps),
            completed_steps=len([r for r in results if r.success]),
        )

    def _decompose_task(self, task: str,
                        steps: list[PipelineStep]) -> dict[AgentRole, str]:
        """Decompose high-level task into role-specific sub-tasks."""
        decomposed = {}
        for step in steps:
            decomposed[step.agent_role] = (
                f"[Task: {task}]\n"
                f"[Role: {step.agent_role.value}]\n"
                f"[Sub-task: {step.task}]"
            )
        return decomposed

    def _execute_batch(self, batch: list[PipelineStep],
                       context: dict) -> list[TaskResult]:
        """Execute a batch of independent steps (sequentially for now,
        but structured for future async parallelization)."""
        results = []
        for step in batch:
            agent = self.get_agent(step.agent_role)
            prompt = agent.build_prompt(step.task, context)
            result = self._run_agent(agent, prompt)
            results.append(result)
        return results

    def _run_agent(self, agent: BaseAgent, prompt: str) -> TaskResult:
        """Execute a single agent with its prompt and tools."""
        messages = []
        tool_results = []

        try:
            # Agent reasons about the task and decides tool calls
            plan_msg = AgentMessage(
                role="assistant",
                content=f"[{agent.role.value}] Analyzing task...",
                agent=agent.role,
            )
            messages.append(plan_msg)

            # Execute each relevant tool
            for tool in agent.tools:
                try:
                    output = tool.handler(prompt=prompt)
                    tool_results.append(output)
                    exec_msg = AgentMessage(
                        role="tool",
                        content=f"Tool '{tool.name}' executed successfully",
                        agent=agent.role,
                        metadata={"tool": tool.name, "output": str(output)[:500]},
                    )
                    messages.append(exec_msg)
                except Exception as e:
                    err_msg = AgentMessage(
                        role="tool",
                        content=f"Tool '{tool.name}' failed: {e}",
                        agent=agent.role,
                        metadata={"tool": tool.name, "error": str(e)},
                    )
                    messages.append(err_msg)

            # Collect artifacts (file paths from tool outputs)
            artifacts = []
            for tr in tool_results:
                if isinstance(tr, dict) and "file_path" in tr:
                    artifacts.append(tr["file_path"])
                elif isinstance(tr, (str, Path)) and Path(str(tr)).exists():
                    artifacts.append(str(tr))

            return TaskResult(
                agent=agent.role,
                success=True,
                output=tool_results,
                messages=messages,
                artifacts=artifacts,
            )

        except Exception as e:
            return TaskResult(
                agent=agent.role,
                success=False,
                output=None,
                messages=messages,
                artifacts=[],
                error=str(e),
            )

    def _validate_results(self, results: list[TaskResult],
                          artifacts: list[str]) -> TaskResult:
        """Run checker agent on all results."""
        checker = self._agents.get(AgentRole.CHECKER)
        if not checker:
            return TaskResult(
                agent=AgentRole.CHECKER,
                success=True,
                output=None,
                messages=[],
                artifacts=[],
            )

        validation_prompt = (
            f"Validate the following pipeline results:\n"
            f"Steps completed: {len(results)}\n"
            f"Artifacts generated: {artifacts}\n"
            f"Results: {json.dumps([{'agent': r.agent.value, 'success': r.success, 'error': r.error} for r in results], ensure_ascii=False)}\n"
        )
        return self._run_agent(checker, validation_prompt)

    def _attempt_fix(self, validation: TaskResult,
                     results: list[TaskResult],
                     context: dict) -> TaskResult | None:
        """Attempt to fix issues identified by the checker."""
        if not validation.error:
            return None

        failed_agents = [r for r in results if not r.success]
        if not failed_agents:
            return None

        # Re-run the first failed agent with error context
        failed = failed_agents[0]
        agent = self._agents.get(failed.agent)
        if not agent:
            return None

        fix_prompt = (
            f"Previous attempt failed with error: {failed.error}\n"
            f"Please fix the issue and retry.\n"
            f"Original context: {json.dumps(context, ensure_ascii=False)}"
        )
        return self._run_agent(agent, fix_prompt)

    def _synthesize_output(self, results: list[TaskResult]) -> dict:
        """Synthesize all agent results into a unified output."""
        return {
            "agents": [
                {
                    "role": r.agent.value,
                    "success": r.success,
                    "artifacts": r.artifacts,
                    "error": r.error,
                }
                for r in results
            ],
            "total_artifacts": sum(len(r.artifacts) for r in results),
            "all_success": all(r.success for r in results),
        }
