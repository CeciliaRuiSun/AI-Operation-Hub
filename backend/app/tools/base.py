from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class ToolResult(BaseModel):
    """Common return shape from every agent tool."""

    content: str
    metadata: dict[str, Any] = {}
    sources: list[dict[str, Any]] = []


class AgentTool(ABC):
    """Interface every tool must implement to be callable by the agent."""

    name: str
    description: str
    parameters: dict[str, Any]

    def openai_schema(self) -> dict[str, Any]:
        """Expose this Python tool as an OpenAI-compatible function schema."""

        return {
            "type": "function",
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }

    @abstractmethod
    async def execute(self, arguments: dict[str, Any]) -> ToolResult:
        """Run the tool with model-provided arguments."""

        raise NotImplementedError
