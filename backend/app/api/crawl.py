from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal, get_db
from app.models.content import CrawlTask
from app.schemas import CrawlTaskCreate, CrawlTaskOut
from app.services.crawl_runner import run_crawl_task
from app.services.settings_store import get_collect_settings

router = APIRouter(prefix="/crawl", tags=["crawl"])


@router.get("/tasks", response_model=list[CrawlTaskOut])
def list_tasks(db: Session = Depends(get_db)):
    return list(db.scalars(select(CrawlTask).order_by(CrawlTask.created_at.desc())).all())


@router.post("/tasks", response_model=CrawlTaskOut)
def create_task(
    payload: CrawlTaskCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    collect = get_collect_settings(db)
    limit = payload.limit or collect.crawl_default_limit
    task = CrawlTask(task_type=payload.task_type, query=payload.query.strip(), total=0)
    db.add(task)
    db.commit()
    db.refresh(task)

    def _run(task_id: int) -> None:
        session = SessionLocal()
        try:
            import asyncio

            asyncio.run(run_crawl_task(session, task_id, limit))
        finally:
            session.close()

    background_tasks.add_task(_run, task.id)
    return task


@router.get("/tasks/{task_id}", response_model=CrawlTaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(CrawlTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return task
