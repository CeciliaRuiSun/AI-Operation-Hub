import time
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent_run import AgentRun
from app.services.model_router import ModelRouter, TaskType
from app.services.token_tracker import TokenUsageRecord


@dataclass
class AgentTrace:
    """In-memory trace that is persisted as AgentRun after a request finishes."""

    conversation_id: uuid.UUID | None
    user_query: str
    user_id: uuid.UUID | None = None
    agent_name: str = "operations_agent"
    model: str = field(default_factory=lambda: ModelRouter().get_model(TaskType.CHAT))
    started_at: float = field(default_factory=time.perf_counter)
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    token_usage: list[dict[str, Any]] = field(default_factory=list)
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost: float = 0.0
    error: str | None = None

    def record_tool_call(self, payload: dict[str, Any]) -> None:
        """Append one tool execution event for admin observability."""

        self.tool_calls.append(payload)

    def record_token_usage(self, record: TokenUsageRecord) -> None:
        """Record normalized usage from one model provider request."""

        self.token_usage.append(record.to_dict())
        self.prompt_tokens += record.prompt_tokens
        self.completion_tokens += record.completion_tokens
        self.total_tokens += record.total_tokens
        self.estimated_cost = round(self.estimated_cost + record.estimated_cost, 8)
        self.model = record.model

    @property
    def execution_time_ms(self) -> float:
        return round((time.perf_counter() - self.started_at) * 1000, 2)


@asynccontextmanager
async def trace_agent_run(
    session: AsyncSession,
    conversation_id: uuid.UUID | None,
    user_query: str,
    user_id: uuid.UUID | None = None,
    agent_name: str = "operations_agent",
) -> AsyncIterator[AgentTrace]:
    """Create a trace, yield it to agent code, then persist it as AgentRun."""

    trace = AgentTrace(
        conversation_id=conversation_id,
        user_query=user_query,
        user_id=user_id,
        agent_name=agent_name,
    )
    try:
        yield trace
    except Exception as exc:
        trace.error = str(exc)
        raise
    finally:
        session.add(
            AgentRun(
                conversation_id=trace.conversation_id,
                user_query=trace.user_query,
                user_id=trace.user_id,
                agent_name=trace.agent_name,
                model=trace.model,
                tool_calls=trace.tool_calls,
                token_usage=trace.token_usage,
                execution_time_ms=trace.execution_time_ms,
                prompt_tokens=trace.prompt_tokens,
                completion_tokens=trace.completion_tokens,
                total_tokens=trace.total_tokens,
                estimated_cost=trace.estimated_cost,
                error=trace.error,
            )
        )
