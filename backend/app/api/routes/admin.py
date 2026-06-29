from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.models.agent_run import AgentRun
from app.schemas.admin import AgentRunRead

router = APIRouter()


@router.get("", response_model=list[AgentRunRead])
async def list_agent_runs(session: AsyncSession = Depends(get_db_session)) -> list[AgentRunRead]:
    result = await session.execute(select(AgentRun).order_by(AgentRun.created_at.desc()).limit(100))
    return list(result.scalars().all())

