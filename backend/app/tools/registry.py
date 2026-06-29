from collections.abc import Iterable

from sqlalchemy.ext.asyncio import AsyncSession

from app.tools.base import AgentTool
from app.tools.document_search_tool import DocumentSearchTool
from app.tools.python_analysis_tool import PythonAnalysisTool
from app.tools.sql_tool import SQLTool
from app.services.openai_service import OpenAIService


class ToolRegistry:

    def __init__(self, tools: Iterable[AgentTool]) -> None:
        self._tools = {tool.name: tool for tool in tools}

    @classmethod
    def for_session(
        cls, session: AsyncSession, openai_service: OpenAIService | None = None
    ) -> "ToolRegistry":
        
        return cls(
            [
                SQLTool(session, openai_service=openai_service),
                DocumentSearchTool(session),
                PythonAnalysisTool(session),
            ]
        )

    def openai_tools(self) -> list[dict]:
        return [tool.openai_schema() for tool in self._tools.values()]

    def get(self, name: str) -> AgentTool:
        """Find a tool by name after the model asks to call it."""

        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")
        return self._tools[name]

    def names(self) -> list[str]:
        """Return tool names for logs, debugging, and admin displays."""

        return list(self._tools)
