import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.analysis_service import AnalysisService
from app.tools.base import AgentTool, ToolResult


class PythonAnalysisTool(AgentTool):
    name = "python_analysis"
    description = "Analyze an uploaded CSV using sandboxed pandas/numpy/matplotlib code."
    parameters = {
        "type": "object",
        "properties": {
            "file_id": {"type": "string", "description": "UUID of the uploaded CSV file."},
            "question": {"type": "string", "description": "Analysis question to answer."},
        },
        "required": ["file_id", "question"],
        "additionalProperties": False,
    }

    def __init__(self, session: AsyncSession) -> None:
        self.analysis_service = AnalysisService(session)

    async def execute(self, arguments: dict[str, Any]) -> ToolResult:
        result = await self.analysis_service.analyze(
            file_id=uuid.UUID(str(arguments["file_id"])), question=str(arguments["question"])
        )
        return ToolResult(content=result["answer"], metadata=result)

