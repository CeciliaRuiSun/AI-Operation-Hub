import time
import uuid
from typing import Any

from app.core.config import settings
from app.core.openai_client import get_openai_client
from app.services.model_router import ModelRouter, TaskType
from app.services.token_tracker import TokenTracker


class OpenAIService:
    """Provider-facing LLM client wrapper.

    The service owns model routing and token tracking for OpenAI calls so agents
    and tools do not need to know provider model names or usage accounting.
    """

    def __init__(
        self,
        model_router: ModelRouter | None = None,
        token_tracker: TokenTracker | None = None,
        agent_name: str = "default",
        user_id: uuid.UUID | None = None,
    ) -> None:
        self.client = get_openai_client()
        self.model_router = model_router or ModelRouter()
        self.token_tracker = token_tracker or TokenTracker()
        self.agent_name = agent_name
        self.user_id = user_id

    async def response(
        self,
        instructions: str,
        input_messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        task_type: TaskType = TaskType.CHAT,
        previous_response_id: str | None = None,
        agent_name: str | None = None,
    ) -> Any:
        """Create a Responses API call with routed model and tracked usage."""

        if not self.client:
            return None

        model = self.model_router.get_model(task_type)
        started_at = time.perf_counter()
        response = await self.client.responses.create(
            model=model,
            instructions=instructions,
            input=input_messages,
            tools=tools or [],
            previous_response_id=previous_response_id,
        )
        self.token_tracker.record(
            usage=getattr(response, "usage", None),
            user_id=self.user_id,
            agent_name=agent_name or self.agent_name,
            model=model,
            latency_ms=_elapsed_ms(started_at),
        )
        return response

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Create embeddings, falling back to deterministic vectors on outage."""

        model = self.model_router.get_model(TaskType.EMBEDDING)
        if not self.client:
            return [_deterministic_embedding(text, settings.embedding_dimensions) for text in texts]

        started_at = time.perf_counter()
        try:
            result = await self.client.embeddings.create(
                model=model,
                input=texts,
                dimensions=settings.embedding_dimensions,
            )
            self.token_tracker.record(
                usage=getattr(result, "usage", None),
                user_id=self.user_id,
                agent_name=self.agent_name,
                model=model,
                latency_ms=_elapsed_ms(started_at),
            )
            return [item.embedding for item in result.data]
        except Exception:
            return [_deterministic_embedding(text, settings.embedding_dimensions) for text in texts]


def _elapsed_ms(started_at: float) -> float:
    return round((time.perf_counter() - started_at) * 1000, 2)


def _deterministic_embedding(text: str, dimensions: int) -> list[float]:
    """Return a deterministic fallback embedding for local demos and outages."""

    vector = [0.0] * dimensions
    for index, byte in enumerate(text.encode("utf-8")):
        vector[(byte + index) % dimensions] += 1.0
    norm = sum(value * value for value in vector) ** 0.5 or 1.0
    return [value / norm for value in vector]
