from datetime import datetime

from pydantic import BaseModel


class ReportRequest(BaseModel):
    image_id: str
    patient_id: str | None = None
    body_part: str | None = None


class QARequest(BaseModel):
    image_id: str
    question: str
    analysis_id: str | None = None


class QAMessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalysisResponse(BaseModel):
    id: str
    type: str
    patient_id: str | None
    body_part: str | None
    findings: str | None
    status: str
    confidence: float | None
    analysis_time_ms: int | None
    created_at: datetime
    image_name: str | None = None
    qa_messages: list[QAMessageResponse] = []

    model_config = {"from_attributes": True}


class AnalysisListResponse(BaseModel):
    items: list[AnalysisResponse]
    total: int
    page: int
    per_page: int
    pages: int
