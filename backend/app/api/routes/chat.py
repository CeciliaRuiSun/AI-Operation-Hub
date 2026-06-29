import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.react_agent import ReactAgent
from app.db.session import get_db_session
from app.observability.tracing import trace_agent_run
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.conversation_service import ConversationService


router = APIRouter()


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest, session: AsyncSession = Depends(get_db_session)) -> ChatResponse:
    """Run the agent for a user message and persist the conversation turn.

    This route is intentionally thin: it handles HTTP concerns, then delegates
    conversation storage to ConversationService and reasoning/tool use to
    ReactAgent.
    """

    conversation_service = ConversationService(session)
    conversation = await conversation_service.get_or_create(request.conversation_id, request.message)
    await conversation_service.add_message(conversation.id, "user", request.message)

    try:
        async with trace_agent_run(
            session,
            conversation.id,
            request.message,
            user_id=conversation.user_id,
            agent_name=ReactAgent.agent_name,
        ) as trace:
            answer, tool_calls, sources = await ReactAgent(session).run(
                conversation.id, request.message, trace
            )
    except Exception as exc:
        await session.commit()
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    assistant_message = await conversation_service.add_message(conversation.id, "assistant", answer)
    await session.commit()
    return ChatResponse(
        conversation_id=conversation.id,
        message_id=assistant_message.id,
        answer=answer,
        tool_calls=tool_calls,
        sources=sources,
    )


@router.post("/stream")
async def stream_chat(
    request: ChatRequest, session: AsyncSession = Depends(get_db_session)
) -> StreamingResponse:
    """Stream agent progress events so the UI can show live status updates."""

    async def event_stream():
        conversation_service = ConversationService(session)
        conversation = await conversation_service.get_or_create(request.conversation_id, request.message)
        await conversation_service.add_message(conversation.id, "user", request.message)

        try:
            async with trace_agent_run(
                session,
                conversation.id,
                request.message,
                user_id=conversation.user_id,
                agent_name=ReactAgent.agent_name,
            ) as trace:
                final_answer = ""
                async for event in ReactAgent(session).stream(conversation.id, request.message, trace):
                    if event.type == "final":
                        final_answer = event.payload["answer"]
                    yield f"data: {event.model_dump_json()}\n\n"
                await conversation_service.add_message(conversation.id, "assistant", final_answer)
                await session.commit()
        except Exception as exc:
            await session.commit()
            payload = {"type": "error", "payload": {"message": str(exc)}}
            yield f"data: {json.dumps(payload)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
