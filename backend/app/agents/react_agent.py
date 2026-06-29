import json
import time
import uuid
from collections.abc import AsyncGenerator
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.observability.tracing import AgentTrace
from app.schemas.chat import ChatStreamEvent, ToolEvent
from app.services.cache import BaseCache, CacheManager
from app.services.context_manager import ContextManager
from app.services.conversation_service import ConversationService
from app.services.model_router import ModelRouter, TaskType
from app.services.openai_service import OpenAIService
from app.services.token_tracker import TokenTracker
from app.tools.registry import ToolRegistry

SYSTEM_INSTRUCTIONS = """
You are AI Operations Hub, an internal enterprise AI operations assistant.
Use tools when a user asks for supply-chain database facts, document-grounded answers,
or CSV/data analysis. Explain tool results concisely, cite document chunks when present,
and never claim hidden data access.
"""


class ReactAgent:
    """Coordinates one ReAct-style agent turn.

    The agent does not own low-level details like prompt assembly, model names,
    or token accounting. Those responsibilities live in injected services so
    each layer can be tested or swapped independently.
    """

    agent_name = "operations_agent"

    def __init__(
        self,
        session: AsyncSession,
        *,
        context_manager: ContextManager | None = None,
        model_router: ModelRouter | None = None,
        openai_service: OpenAIService | None = None,
        registry: ToolRegistry | None = None,
        cache: BaseCache | None = None,
    ) -> None:
        """Create an agent with request-scoped dependencies.

        Defaults keep the existing API simple, while optional parameters let
        tests and future orchestrators inject mocks, alternate registries, or
        specialized routing strategies.
        """

        self.session = session
        self.model_router = model_router or ModelRouter()
        self.openai_service = openai_service or OpenAIService(
            model_router=self.model_router,
            agent_name=self.agent_name,
        )
        self.registry = registry or ToolRegistry.for_session(session, openai_service=self.openai_service)
        self.context_manager = context_manager or ContextManager(ConversationService(session))
        self.cache = cache or CacheManager().get_cache()

    async def run(
        self,
        conversation_id: uuid.UUID,
        user_message: str,
        trace: AgentTrace,
    ) -> tuple[str, list[ToolEvent], list[dict[str, Any]]]:
        """Run the full agent loop: context -> model -> tools -> final answer."""

        # Attach this request's trace before any model call so token usage and
        # latency are recorded automatically by OpenAIService.
        self.openai_service.token_tracker = TokenTracker(trace=trace)
        self.openai_service.user_id = trace.user_id
        self.openai_service.agent_name = self.agent_name

        messages = await self.context_manager.build_context(
            conversation_id=conversation_id,
            user_message=user_message,
        )
        if not self.openai_service.client:
            return await self._fallback_run(user_message, trace)

        try:
            response = await self.openai_service.response(
                instructions=SYSTEM_INSTRUCTIONS,
                input_messages=messages,
                tools=self.registry.openai_tools(),
                task_type=TaskType.REASONING,
                agent_name=self.agent_name,
            )
        except Exception as exc:
            trace.error = f"Model unavailable; deterministic fallback used: {exc}"
            return await self._fallback_run(user_message, trace)

        tool_events: list[ToolEvent] = []
        sources: list[dict[str, Any]] = []

        function_calls = _extract_function_calls(response)

        if not function_calls:
            return getattr(response, "output_text", ""), tool_events, sources

        tool_outputs = []
        for call in function_calls:
            start = time.perf_counter()
            arguments = json.loads(call["arguments"] or "{}")
            result = await self.registry.get(call["name"]).execute(arguments)
            latency_ms = round((time.perf_counter() - start) * 1000, 2)
            event = ToolEvent(
                name=call["name"],
                arguments=arguments,
                result_preview=result.content[:800],
                latency_ms=latency_ms,
            )
            tool_events.append(event)
            sources.extend(result.sources)
            trace.record_tool_call(event.model_dump())
            tool_outputs.append(
                {
                    "type": "function_call_output",
                    "call_id": call["call_id"],
                    "output": result.model_dump_json(),
                }
            )

        try:
            # The second model call turns raw tool outputs into a user-facing
            # answer. Keeping this separate makes tool execution auditable.
            final_response = await self.openai_service.response(
                instructions=SYSTEM_INSTRUCTIONS,
                input_messages=tool_outputs,
                previous_response_id=response.id,
                task_type=TaskType.CHAT,
                agent_name=self.agent_name,
            )
        except Exception as exc:
            trace.error = f"Model finalization unavailable; deterministic fallback used: {exc}"
            return _fallback_from_tool_events(user_message, tool_events), tool_events, sources
        return getattr(final_response, "output_text", ""), tool_events, sources

    async def stream(
        self,
        conversation_id: uuid.UUID,
        user_message: str,
        trace: AgentTrace,
    ) -> AsyncGenerator[ChatStreamEvent, None]:
        """Yield lightweight events for the streaming chat endpoint."""

        yield ChatStreamEvent(type="status", payload={"label": "Thinking..."})
        answer, tool_calls, sources = await self.run(conversation_id, user_message, trace)
        for tool_call in tool_calls:
            yield ChatStreamEvent(type="tool_call", payload=tool_call.model_dump())
        yield ChatStreamEvent(
            type="final",
            payload={"answer": answer, "tool_calls": [t.model_dump() for t in tool_calls], "sources": sources},
        )

    async def _fallback_run(
        self, user_message: str, trace: AgentTrace
    ) -> tuple[str, list[ToolEvent], list[dict[str, Any]]]:
        
        selected_tool = _heuristic_tool(user_message)
        if not selected_tool:
            return (
                "I can help with supply-chain SQL, document search, and CSV analysis. "
                "Set OPENAI_API_KEY to enable full conversational reasoning.",
                [],
                [],
            )

        arguments = {"question": user_message} if selected_tool == "sql_query" else {"query": user_message}
        tool = self.registry.get(selected_tool)
        tool_openai_service = getattr(tool, "openai_service", None)
        if tool_openai_service is not None:
            tool_openai_service.client = None
        result = await tool.execute(arguments)
        event = ToolEvent(name=selected_tool, arguments=arguments, result_preview=result.content[:800])
        trace.record_tool_call(event.model_dump())
        return _fallback_summary(selected_tool, user_message, result.content), [event], result.sources


def _extract_function_calls(response: Any) -> list[dict[str, str]]:
    """Convert OpenAI response items into simple dictionaries for execution."""

    calls: list[dict[str, str]] = []
    for item in getattr(response, "output", []) or []:
        if getattr(item, "type", None) == "function_call":
            calls.append(
                {
                    "call_id": item.call_id,
                    "name": item.name,
                    "arguments": item.arguments,
                }
            )
    return calls


def _heuristic_tool(message: str) -> str | None:
    """Choose a likely tool without an LLM for local demos and test runs."""

    normalized = message.lower()
    if any(
        term in normalized
        for term in ["shipment", "inventory", "inventories", "supplier", "purchase order", "delayed"]
    ):
        return "sql_query"
    if any(term in normalized for term in ["document", "policy", "source", "cite", "search"]):
        return "document_search"
    return None


def _fallback_summary(tool_name: str, question: str, content: str) -> str:
    """Create a readable answer when the final LLM summary is unavailable."""

    if tool_name == "sql_query":
        payload = json.loads(content)
        return _format_sql_rows(question, payload["rows"])
    return content


def _fallback_from_tool_events(question: str, tool_events: list[ToolEvent]) -> str:
    if not tool_events:
        return "I could not complete the model response, and no tool output was available."
    first_event = tool_events[0]
    if first_event.result_preview:
        return _fallback_summary(first_event.name, question, first_event.result_preview)
    return "I could not complete the model response from the available tool output."


def _format_sql_rows(question: str, rows: list[dict[str, Any]]) -> str:
    """Render common SQL result shapes into friendly plain-English answers."""

    if not rows:
        return "No matching records were found."

    normalized = question.lower()
    if ("delay" in normalized or "delayed" in normalized) and all(
        "shipment_number" in row and "delay_days" in row for row in rows
    ):
        lines = ["The top delayed shipments are:"]
        for index, row in enumerate(rows, start=1):
            route = f"{row.get('origin', 'Unknown')} to {row.get('destination', 'Unknown')}"
            details = [
                f"{row['shipment_number']}: {row['delay_days']} days delayed",
                route,
                str(row.get("carrier", "Unknown carrier")),
            ]
            if row.get("sku") and row.get("quantity") is not None:
                details.append(f"{row['quantity']} units of {row['sku']}")
            lines.append(f"{index}. " + " | ".join(details))
        return "\n".join(lines)

    if ("inventory" in normalized or "inventories" in normalized) and all(
        "sku" in row and "quantity_on_hand" in row for row in rows
    ):
        lines = ["The top inventory items by quantity on hand are:"]
        for index, row in enumerate(rows, start=1):
            lines.append(
                f"{index}. {row.get('product_name', row['sku'])} ({row['sku']}): "
                f"{row['quantity_on_hand']} units at {row.get('warehouse', 'unknown warehouse')}"
            )
        return "\n".join(lines)

    lines = [f"Found {len(rows)} matching records:"]
    for index, row in enumerate(rows[:10], start=1):
        values = ", ".join(f"{key.replace('_', ' ')}: {value}" for key, value in row.items())
        lines.append(f"{index}. {values}")
    if len(rows) > 10:
        lines.append(f"Showing 10 of {len(rows)} records.")
    return "\n".join(lines)
