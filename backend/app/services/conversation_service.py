import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.conversation import Conversation, Message


class ConversationService:
    """Persistence helper for chat conversations and messages."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_or_create(self, conversation_id: uuid.UUID | None, first_message: str) -> Conversation:
        """Return an existing conversation or start a new one from the prompt."""

        if conversation_id:
            result = await self.session.execute(
                select(Conversation).where(Conversation.id == conversation_id)
            )
            conversation = result.scalar_one_or_none()
            if conversation:
                return conversation

        title = first_message.strip().replace("\n", " ")[:80] or "New conversation"
        conversation = Conversation(title=title)
        self.session.add(conversation)
        await self.session.flush()
        return conversation

    async def add_message(self, conversation_id: uuid.UUID, role: str, content: str) -> Message:
        """Persist one user or assistant message in a conversation."""

        message = Message(conversation_id=conversation_id, role=role, content=content)
        self.session.add(message)
        await self.session.flush()
        return message

    async def list_conversations(self) -> list[Conversation]:
        """Return recent conversations for the chat sidebar."""

        result = await self.session.execute(
            select(Conversation).order_by(Conversation.updated_at.desc()).limit(100)
        )
        return list(result.scalars().all())

    async def get_detail(self, conversation_id: uuid.UUID) -> Conversation | None:
        """Load one conversation with its messages for history display."""

        result = await self.session.execute(
            select(Conversation)
            .where(Conversation.id == conversation_id)
            .options(selectinload(Conversation.messages))
        )
        return result.scalar_one_or_none()

    async def recent_messages(self, conversation_id: uuid.UUID, limit: int = 20) -> list[Message]:
        """Return the newest messages in chronological order for prompt context."""

        result = await self.session.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        return list(reversed(result.scalars().all()))
