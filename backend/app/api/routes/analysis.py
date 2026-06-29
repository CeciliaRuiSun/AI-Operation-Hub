from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.schemas.analysis import AnalysisFileRead, AnalysisRequest, AnalysisResult
from app.services.analysis_service import AnalysisService


router = APIRouter()


@router.post("/upload", response_model=AnalysisFileRead)
async def upload_csv(
    file: UploadFile = File(...), session: AsyncSession = Depends(get_db_session)
) -> AnalysisFileRead:
    """Upload a CSV file so the analysis agent can inspect it later."""

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Upload a CSV file.")
    service = AnalysisService(session)
    analysis_file = await service.save_csv(file)
    await session.commit()
    return analysis_file


@router.post("/run", response_model=AnalysisResult)
async def run_analysis(
    request: AnalysisRequest, session: AsyncSession = Depends(get_db_session)
) -> AnalysisResult:
    """Generate and execute a Python analysis for an uploaded CSV."""

    result = await AnalysisService(session).analyze(request.file_id, request.question)
    return AnalysisResult(**result)
