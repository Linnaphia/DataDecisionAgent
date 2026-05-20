"""Core agent framework: base agent, tool definition, and message types."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable


class AgentRole(Enum):
    ORCHESTRATOR = "orchestrator"
    DESIGN = "design"
    CAD = "cad"
    SKETCHUP = "sketchup"
    DOCUMENT = "document"
    CHECKER = "checker"
    RENDER = "render"


@dataclass
class ToolDef:
    """Definition of a tool that agents can invoke."""
    name: str
    description: str
    parameters: dict[str, Any]  # JSON Schema for parameters
    handler: Callable[..., Any]

    def to_openai_schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            }
        }


@dataclass
class AgentMessage:
    """Message between agents in the collaboration chain."""
    role: str
    content: str
    agent: AgentRole | None = None
    tool_calls: list[dict] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskResult:
    """Result from an agent task execution."""
    agent: AgentRole
    success: bool
    output: Any
    messages: list[AgentMessage]
    artifacts: list[str]  # File paths of generated files
    error: str | None = None


class BaseAgent(ABC):
    """Base class for all specialized agents.

    Each agent has a role, a set of tools, and a system prompt that defines
    its behavior and domain expertise.
    """

    role: AgentRole
    tools: list[ToolDef]
    system_prompt: str

    def __init__(self, model_provider: str = "anthropic"):
        self.model_provider = model_provider
        self._conversation: list[AgentMessage] = []

    @abstractmethod
    def build_prompt(self, task: str, context: dict[str, Any]) -> str:
        """Build the complete prompt for this agent given a task and context."""

    def get_tools(self) -> list[ToolDef]:
        return self.tools

    def get_schema(self) -> dict:
        """Return OpenAI-compatible tool schema for all agent tools."""
        return [t.to_openai_schema() for t in self.tools]

    def execute_tool(self, name: str, args: dict) -> Any:
        """Execute a tool by name with given arguments."""
        for tool in self.tools:
            if tool.name == name:
                return tool.handler(**args)
        raise ValueError(f"Tool '{name}' not found in agent '{self.role.value}'")

    def add_message(self, msg: AgentMessage):
        self._conversation.append(msg)

    def clear_conversation(self):
        self._conversation = []


def tool(name: str, description: str, parameters: dict) -> Callable:
    """Decorator to create a ToolDef from a function."""
    def decorator(fn: Callable) -> ToolDef:
        return ToolDef(
            name=name,
            description=description,
            parameters=parameters,
            handler=fn,
        )
    return decorator
