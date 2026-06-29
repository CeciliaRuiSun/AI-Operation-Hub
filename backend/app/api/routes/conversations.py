import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.schemas.chat import ConversationDetail, ConversationRead
from app.services.conversation_service import ConversationService

router = APIRouter()


@router.get("", response_model=list[ConversationRead])
async def list_conversations(
    session: AsyncSession = Depends(get_db_session),
) -> list[ConversationRead]:
    return await ConversationService(session).list_conversations()


@router.get("/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(
    conversation_id: uuid.UUID, session: AsyncSession = Depends(get_db_session)
) -> ConversationDetail:
    conversation = await ConversationService(session).get_detail(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return conversation

