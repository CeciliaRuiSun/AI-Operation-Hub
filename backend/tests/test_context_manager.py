import uuid
from dataclasses import dataclass

from app.services.context_manager import ContextManager


@dataclass
class MessageStub:
    role: str
    content: str


class ConversationServiceStub:
    def __init__(self) -> None:
        self.limit = None

    async def recent_messages(self, conversation_id: uuid.UUID, limit: int):
        self.limit = limit
        return [
            MessageStub(role="user", content="old"),
            MessageStub(role="assistant", content="answer"),
        ]


async def test_context_manager_builds_recent_message_context() -> None:
    service = ConversationServiceStub()
    manager = ContextManager(service, max_messages=2)  # type: ignore[arg-type]

    context = await manager.build_context(conversation_id=uuid.uuid4(), user_message="new")

    assert service.limit == 2
    assert context == [
        {"role": "user", "content": "old"},
        {"role": "assistant", "content": "answer"},
        {"role": "user", "content": "new"},
    ]

