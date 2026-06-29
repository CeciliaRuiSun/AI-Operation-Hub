import uuid
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from typing import Any

from app.core.config import settings


@dataclass(frozen=True)
class TokenUsageRecord:
    """A normalized record for one LLM provider request."""

    user_id: uuid.UUID | None
    agent_name: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost: float
    latency_ms: float
    timestamp: datetime

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation of the usage record."""

        payload = asdict(self)
        payload["user_id"] = str(self.user_id) if self.user_id else None
        payload["timestamp"] = self.timestamp.isoformat()
        return payload


class TokenTracker:
    """Records token usage without coupling provider calls to persistence.

    The tracker keeps normalized usage records in memory and can forward each
    record to an observability trace. The trace persists aggregate and detailed
    usage through the existing AgentRun table.
    """

    def __init__(self, trace: Any | None = None, enabled: bool | None = None) -> None:
        self.trace = trace
        self.enabled = settings.token_cost_enabled if enabled is None else enabled
        self.records: list[TokenUsageRecord] = []

    def record(
        self,
        *,
        usage: Any,
        user_id: uuid.UUID | None,
        agent_name: str,
        model: str,
        latency_ms: float,
    ) -> TokenUsageRecord | None:
        """Normalize and record usage from a provider response."""

        if not self.enabled or not usage:
            return None

        prompt_tokens = _usage_value(usage, "input_tokens", "prompt_tokens")
        completion_tokens = _usage_value(usage, "output_tokens", "completion_tokens")
        total_tokens = _usage_value(usage, "total_tokens") or prompt_tokens + completion_tokens
        record = TokenUsageRecord(
            user_id=user_id,
            agent_name=agent_name,
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            estimated_cost=estimate_openai_cost(model, prompt_tokens, completion_tokens),
            latency_ms=latency_ms,
            timestamp=datetime.now(UTC),
        )
        self.records.append(record)
        if self.trace and hasattr(self.trace, "record_token_usage"):
            self.trace.record_token_usage(record)
        return record


def estimate_openai_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """Estimate OpenAI request cost from per-million-token prices.

    Prices are deliberately centralized and approximate. This supports cost
    dashboards now and lets finance-approved pricing be swapped in later.
    """

    normalized = model.lower()
    input_per_million, output_per_million = _price_for_model(normalized)
    return round(
        (prompt_tokens / 1_000_000 * input_per_million)
        + (completion_tokens / 1_000_000 * output_per_million),
        8,
    )


def _price_for_model(model: str) -> tuple[float, float]:
    if "embedding" in model:
        return 0.02, 0.0
    if "mini" in model:
        return 0.40, 1.60
    return 5.00, 15.00


def _usage_value(usage: Any, *names: str) -> int:
    for name in names:
        if isinstance(usage, dict) and name in usage:
            return int(usage[name] or 0)
        value = getattr(usage, name, None)
        if value is not None:
            return int(value or 0)
    return 0

