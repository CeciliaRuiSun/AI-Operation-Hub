from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.document_service import DocumentService
from app.tools.base import AgentTool, ToolResult


class DocumentSearchTool(AgentTool):
    """Tool wrapper around semantic document search for RAG answers."""

    name = "document_search"
    description = "Search indexed PDF, DOCX, and TXT documents with semantic retrieval and citations."
    parameters = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search query for uploaded documents."},
            "limit": {"type": "integer", "minimum": 1, "maximum": 10, "default": 5},
        },
        "required": ["query"],
        "additionalProperties": False,
    }

    def __init__(self, session: AsyncSession) -> None:
        self.document_service = DocumentService(session)

    async def execute(self, arguments: dict[str, Any]) -> ToolResult:
        """Return matching document chunks and citation metadata."""

        chunks = await self.document_service.semantic_search(
            query=str(arguments["query"]), limit=int(arguments.get("limit", 5))
        )

        sources = [
            {
                "chunk_id": str(chunk.id),
                "document_id": str(chunk.document_id),
                "source_label": chunk.source_label,
                "content": chunk.content,
            }
            for chunk in chunks
        ]
        context = "\n\n".join(f"[{item['source_label']}]\n{item['content']}" for item in sources)
        return ToolResult(content=context or "No document chunks found.", sources=sources)
