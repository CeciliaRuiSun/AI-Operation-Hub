import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.schemas.documents import DocumentRead
from app.services.document_service import DocumentService

router = APIRouter()


@router.get("", response_model=list[DocumentRead])
async def list_documents(session: AsyncSession = Depends(get_db_session)) -> list[DocumentRead]:
    return await DocumentService(session).list_documents()


@router.post("/upload", response_model=DocumentRead)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db_session),
) -> DocumentRead:
    if not file.filename or not file.filename.lower().endswith((".pdf", ".docx", ".txt")):
        raise HTTPException(status_code=400, detail="Upload a PDF, DOCX, or TXT file.")

    service = DocumentService(session)
    document = await service.save_upload(file)
    await session.commit()
    background_tasks.add_task(_index_document_task, document.id)
    return document


async def _index_document_task(document_id: uuid.UUID) -> None:
    from app.db.session import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        service = DocumentService(session)
        await service.index_document(document_id)
        await session.commit()

