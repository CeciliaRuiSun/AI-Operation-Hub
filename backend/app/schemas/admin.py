import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AgentRunRead(BaseModel):
    id: uuid.UUID
    conversation_id: uuid.UUID | None
    user_id: uuid.UUID | None
    agent_name: str
    user_query: str
    model: str
    tool_calls: list[dict[str, Any]]
    token_usage: list[dict[str, Any]]
    execution_time_ms: float
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost: float
    error: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
