from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.content import ExportHistory
from app.schemas import ExportHistoryOut, ExportRequest
from app.services.export import export_excel, export_pdf

router = APIRouter(prefix="/export", tags=["export"])


@router.post("", response_model=ExportHistoryOut)
def create_export(req: ExportRequest, db: Session = Depends(get_db)):
    if req.export_type == "pdf":
        history = export_pdf(db, req)
    else:
        history = export_excel(db, req)
    return history


@router.get("/history", response_model=list[ExportHistoryOut])
def export_history(db: Session = Depends(get_db)):
    return list(db.scalars(select(ExportHistory).order_by(ExportHistory.created_at.desc())).all())


@router.get("/download/{export_id}")
def download_export(export_id: int, db: Session = Depends(get_db)):
    history = db.get(ExportHistory, export_id)
    if not history:
        raise HTTPException(status_code=404, detail="导出记录不存在")
    return FileResponse(
        path=history.file_path,
        filename=history.filename,
        media_type="application/octet-stream",
    )
