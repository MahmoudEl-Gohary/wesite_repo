import math
import time
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.dependencies import get_db, get_current_user
from app.models.analysis import Analysis, QAMessage
from app.models.image import Image
from app.models.user import User
from app.schemas.analysis import (
    AnalysisListResponse,
    AnalysisResponse,
    QAMessageResponse,
    QARequest,
    ReportRequest,
)
from app.services.medgemma import medgemma_service

router = APIRouter()


def _to_response(a: Analysis, image_name: str | None = None) -> AnalysisResponse:
    return AnalysisResponse(
        id=str(a.id),
        type=a.type,
        patient_id=a.patient_id,
        body_part=a.body_part,
        findings=a.findings,
        status=a.status,
        confidence=a.confidence,
        analysis_time_ms=a.analysis_time_ms,
        created_at=a.created_at,
        image_name=image_name,
        qa_messages=[
            QAMessageResponse(id=str(m.id), role=m.role, content=m.content, created_at=m.created_at)
            for m in (a.qa_messages or [])
        ],
    )


@router.post("/report", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def generate_report(
    body: ReportRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Find image
    result = await db.execute(
        select(Image).where(Image.id == uuid.UUID(body.image_id), Image.user_id == user.id)
    )
    image = result.scalar_one_or_none()
    if not image:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")

    # Read image file
    with open(image.filepath, "rb") as f:
        image_bytes = f.read()

    # Generate report
    start = time.perf_counter()
    findings = await medgemma_service.generate_report(image_bytes)
    elapsed_ms = int((time.perf_counter() - start) * 1000)

    analysis = Analysis(
        user_id=user.id,
        image_id=image.id,
        type="report",
        patient_id=body.patient_id,
        body_part=body.body_part,
        findings=findings,
        status="completed",
        confidence=0.92,
        analysis_time_ms=elapsed_ms,
    )
    db.add(analysis)
    await db.commit()
    await db.refresh(analysis)

    # return _to_response(analysis, image.original_name)
    return AnalysisResponse(
        id=str(analysis.id),
        type=analysis.type,
        patient_id=analysis.patient_id,
        body_part=analysis.body_part,
        findings=analysis.findings,
        status=analysis.status,
        confidence=analysis.confidence,
        analysis_time_ms=analysis.analysis_time_ms,
        created_at=analysis.created_at,
        image_name=image.original_name,
        qa_messages=[],
    )


@router.post("/qa", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def ask_question(
    body: QARequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Find image
    result = await db.execute(
        select(Image).where(Image.id == uuid.UUID(body.image_id), Image.user_id == user.id)
    )
    image = result.scalar_one_or_none()
    if not image:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")

    # Read image file
    with open(image.filepath, "rb") as f:
        image_bytes = f.read()

    # Get or create analysis record
    if body.analysis_id:
        result = await db.execute(
            select(Analysis)
            .options(selectinload(Analysis.qa_messages))
            .where(Analysis.id == uuid.UUID(body.analysis_id), Analysis.user_id == user.id)
        )
        analysis = result.scalar_one_or_none()
        if not analysis:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")
    else:
        analysis = Analysis(
            user_id=user.id,
            image_id=image.id,
            type="qa",
            status="completed",
        )
        db.add(analysis)
        await db.flush()

    # Save user question
    user_msg = QAMessage(analysis_id=analysis.id, role="user", content=body.question)
    db.add(user_msg)

    # Generate answer
    start = time.perf_counter()
    answer = await medgemma_service.answer_question(image_bytes, body.question)
    elapsed_ms = int((time.perf_counter() - start) * 1000)

    ai_msg = QAMessage(analysis_id=analysis.id, role="ai", content=answer)
    db.add(ai_msg)

    analysis.analysis_time_ms = elapsed_ms
    await db.commit()

    # Re-fetch with messages
    result = await db.execute(
        select(Analysis).options(selectinload(Analysis.qa_messages)).where(Analysis.id == analysis.id)
    )
    analysis = result.scalar_one()
    return _to_response(analysis, image.original_name)


@router.get("/history", response_model=AnalysisListResponse)
async def get_history(
    search: str | None = Query(None),
    type: str | None = Query(None),
    sort: str = Query("newest"),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Analysis)
        .options(selectinload(Analysis.qa_messages))
        .join(Image)
        .where(Analysis.user_id == user.id)
    )

    if type and type in ("report", "qa"):
        query = query.where(Analysis.type == type)

    if search:
        pattern = f"%{search}%"
        query = query.where(
            or_(
                Analysis.patient_id.ilike(pattern),
                Analysis.body_part.ilike(pattern),
                Analysis.findings.ilike(pattern),
                Image.original_name.ilike(pattern),
            )
        )

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # Sort
    if sort == "oldest":
        query = query.order_by(Analysis.created_at.asc())
    else:
        query = query.order_by(Analysis.created_at.desc())

    # Paginate
    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    analyses = result.scalars().all()

    # Fetch image names
    image_ids = {a.image_id for a in analyses}
    if image_ids:
        img_result = await db.execute(select(Image).where(Image.id.in_(image_ids)))
        img_map = {img.id: img.original_name for img in img_result.scalars().all()}
    else:
        img_map = {}

    items = [_to_response(a, img_map.get(a.image_id)) for a in analyses]

    return AnalysisListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        pages=math.ceil(total / per_page) if total > 0 else 0,
    )


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Analysis)
        .options(selectinload(Analysis.qa_messages))
        .where(Analysis.id == uuid.UUID(analysis_id), Analysis.user_id == user.id)
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")

    img_result = await db.execute(select(Image).where(Image.id == analysis.image_id))
    image = img_result.scalar_one_or_none()

    return _to_response(analysis, image.original_name if image else None)
