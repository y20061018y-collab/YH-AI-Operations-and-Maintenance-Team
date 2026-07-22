from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db import SessionLocal, get_db
from app.models.content import Content
from app.schemas import AnalysisOut
from app.services.analyzer import analyzer_service

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("/{content_id}", response_model=AnalysisOut)
async def analyze_content(content_id: int, db: Session = Depends(get_db)):
    content = db.scalar(
        select(Content).options(joinedload(Content.analysis)).where(Content.id == content_id)
    )
    if not content:
        raise HTTPException(status_code=404, detail="内容不存在")
    try:
        analysis = await analyzer_service.analyze_content(db, content)
        return analysis
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/batch")
async def analyze_batch(content_ids: list[int], background_tasks: BackgroundTasks):
    def _run(ids: list[int]) -> None:
        session = SessionLocal()
        try:
            import asyncio

            for content_id in ids:
                content = session.scalar(
                    select(Content).options(joinedload(Content.analysis)).where(Content.id == content_id)
                )
                if content:
                    asyncio.run(analyzer_service.analyze_content(session, content))
        finally:
            session.close()

    background_tasks.add_task(_run, content_ids)
    return {"ok": True, "count": len(content_ids)}
