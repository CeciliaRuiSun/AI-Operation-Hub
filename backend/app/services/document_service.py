import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.document import Document, DocumentChunk
from app.rag.chunking import chunk_text
from app.rag.loaders import extract_text
from app.services.openai_service import OpenAIService


class DocumentService:
    """Handles document upload, indexing, and semantic retrieval for RAG."""

    def __init__(self, session: AsyncSession, openai_service: OpenAIService | None = None) -> None:
        self.session = session
        self.openai_service = openai_service or OpenAIService()

    async def save_upload(self, upload: UploadFile) -> Document:
        """Store an uploaded file and create its database record."""

        safe_name = Path(upload.filename or "document.txt").name
        storage_path = settings.upload_dir / f"{uuid.uuid4()}-{safe_name}"
        with storage_path.open("wb") as output:
            shutil.copyfileobj(upload.file, output)

        document = Document(
            filename=safe_name,
            content_type=upload.content_type or "text/plain",
            storage_path=str(storage_path),
            status="pending",
        )
        self.session.add(document)
        await self.session.flush()
        return document

    async def index_document(self, document_id: uuid.UUID) -> None:
        """Extract text, chunk it, embed each chunk, and mark the document ready."""

        document = await self.session.get(Document, document_id)
        if not document:
            raise ValueError("Document not found.")

        document.status = "indexing"
        await self.session.flush()

        text = extract_text(Path(document.storage_path), document.content_type)
        chunks = chunk_text(text)
        embeddings = await self.openai_service.embed(chunks)

        for index, (content, embedding) in enumerate(zip(chunks, embeddings, strict=True)):
            self.session.add(
                DocumentChunk(
                    document_id=document.id,
                    chunk_index=index,
                    content=content,
                    source_label=f"{document.filename} chunk {index + 1}",
                    embedding=embedding,
                )
            )

        document.status = "ready"
        await self.session.flush()

    async def list_documents(self) -> list[Document]:
        """Return uploaded documents newest first for the documents page."""

        result = await self.session.execute(select(Document).order_by(Document.created_at.desc()))
        return list(result.scalars().all())

    async def semantic_search(self, query: str, limit: int = 5) -> list[DocumentChunk]:
        """Find chunks closest to the query embedding using pgvector distance."""

        embedding = (await self.openai_service.embed([query]))[0]
        result = await self.session.execute(
            select(DocumentChunk)
            .order_by(DocumentChunk.embedding.cosine_distance(embedding))
            .limit(limit)
        )
        return list(result.scalars().all())
