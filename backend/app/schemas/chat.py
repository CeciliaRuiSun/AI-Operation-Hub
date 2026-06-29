import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12_000)
    conversation_id: uuid.UUID | None = None


class ToolEvent(BaseModel):
    name: str
    arguments: dict[str, Any]
    result_preview: str | None = None
    latency_ms: float | None = None


class ChatResponse(BaseModel):
    conversation_id: uuid.UUID
    message_id: uuid.UUID
    answer: str
    tool_calls: list[ToolEvent] = Field(default_factory=list)
    sources: list[dict[str, Any]] = Field(default_factory=list)


class ChatStreamEvent(BaseModel):
    type: Literal["status", "tool_call", "tool_result", "final", "error"]
    payload: dict[str, Any]


class MessageRead(BaseModel):
    id: uuid.UUID
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ConversationRead(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConversationDetail(ConversationRead):
    messages: list[MessageRead]

