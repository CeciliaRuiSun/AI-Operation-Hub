import uuid
from abc import ABC, abstractmethod

from app.core.config import settings
from app.services.conversation_service import ConversationService


class ContextStrategy(ABC):
    """Strategy interface for assembling model context."""

    @abstractmethod
    async def build_context(
        self,
        *,
        conversation_service: ConversationService,
        conversation_id: uuid.UUID,
        user_message: str,
        max_messages: int,
    ) -> list[dict[str, str]]:
        """Return provider-ready conversation context."""


class RecentMessagesStrategy(ContextStrategy):
    """Build context from the most recent persisted conversation messages."""

    async def build_context(
        self,
        *,
        conversation_service: ConversationService,
        conversation_id: uuid.UUID,
        user_message: str,
        max_messages: int,
    ) -> list[dict[str, str]]:
        history = await conversation_service.recent_messages(conversation_id, limit=max_messages)
        messages = [{"role": message.role, "content": message.content} for message in history]
        current_user_message = {"role": "user", "content": user_message}
        if not messages or messages[-1] != current_user_message:
            messages.append(current_user_message)
        return messages


class ContextManager:
    """Central entry point for prompt and chat history assembly."""

    def __init__(
        self,
        conversation_service: ConversationService,
        strategy: ContextStrategy | None = None,
        max_messages: int | None = None,
    ) -> None:
        self.conversation_service = conversation_service
        self.strategy = strategy or RecentMessagesStrategy()
        self.max_messages = max_messages or settings.max_context_messages

    async def build_context(
        self, *, conversation_id: uuid.UUID, user_message: str
    ) -> list[dict[str, str]]:
        """Build provider-ready context using the configured strategy."""

        return await self.strategy.build_context(
            conversation_service=self.conversation_service,
            conversation_id=conversation_id,
            user_message=user_message,
            max_messages=self.max_messages,
        )

