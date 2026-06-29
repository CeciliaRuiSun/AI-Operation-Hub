import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AnalysisFileRead(BaseModel):
    id: uuid.UUID
    filename: str
    row_count: int
    column_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalysisRequest(BaseModel):
    file_id: uuid.UUID
    question: str


class AnalysisResult(BaseModel):
    answer: str
    statistics: dict[str, Any]
    charts: list[str]
    code: str

