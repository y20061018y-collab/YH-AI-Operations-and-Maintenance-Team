from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.config import EXPORTS_DIR, settings
from app.models.content import Content, ExportHistory
from app.schemas import ExportRequest
from app.services.scorer import is_viral


def _filter_contents(db: Session, req: ExportRequest) -> list[Content]:
    query = select(Content).options(joinedload(Content.analysis))
    contents = list(db.scalars(query).all())
    if req.scope == "viral":
        contents = [c for c in contents if is_viral(c.score)]
    return contents


def export_excel(db: Session, req: ExportRequest) -> ExportHistory:
    contents = _filter_contents(db, req)
    wb = Workbook()
    wb.remove(wb.active)

    if "content" in req.modules:
        ws = wb.create_sheet("内容采集库")
        ws.append(["标题", "作者", "链接", "发布时间", "点赞", "收藏", "评论", "互动量", "热度评分", "关键词"])
        for c in contents:
            ws.append(
                [
                    c.title,
                    c.author,
                    c.source_url,
                    c.published_at.isoformat() if c.published_at else "",
                    c.likes,
                    c.favorites,
                    c.comments,
                    c.engagement,
                    c.score,
                    ", ".join(c.keywords or []),
                ]
            )

    if "image" in req.modules:
        ws = wb.create_sheet("图片分析")
        ws.append(["标题", "图片风格", "主色调", "布局", "设计元素"])
        for c in contents:
            analysis = c.analysis
            ws.append(
                [
                    c.title,
                    ", ".join(analysis.image_styles) if analysis else "",
                    ", ".join(analysis.colors) if analysis else "",
                    analysis.layout if analysis else "",
                    ", ".join(analysis.design_tactics) if analysis else "",
                ]
            )

    if "viral" in req.modules:
        ws = wb.create_sheet("AI爆款分析")
        ws.append(["标题", "爆款原因", "营销套路", "用户痛点"])
        for c in contents:
            analysis = c.analysis
            ws.append(
                [
                    c.title,
                    "\n".join(analysis.viral_reasons) if analysis else "",
                    ", ".join(analysis.marketing_tactics) if analysis else "",
                    "\n".join(analysis.pain_points) if analysis else "",
                ]
            )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"内容分析报告_{timestamp}.xlsx"
    file_path = EXPORTS_DIR / filename
    wb.save(file_path)
    return _save_history(db, filename, file_path, "excel")


def export_pdf(db: Session, req: ExportRequest) -> ExportHistory:
    contents = _filter_contents(db, req)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"内容分析报告_{timestamp}.pdf"
    file_path = EXPORTS_DIR / filename

    c = canvas.Canvas(str(file_path), pagesize=A4)
    width, height = A4
    y = height - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "同行内容追踪报告")
    y -= 30
    c.setFont("Helvetica", 11)
    c.drawString(50, y, f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    y -= 20
    c.drawString(50, y, f"内容数量: {len(contents)}")
    y -= 30

    for content in contents[:30]:
        if y < 80:
            c.showPage()
            y = height - 50
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, content.title[:60])
        y -= 18
        c.setFont("Helvetica", 10)
        c.drawString(50, y, f"作者: {content.author} | 互动: {content.engagement} | 热度: {content.score}")
        y -= 16
        if content.analysis and content.analysis.viral_reasons:
            reason = content.analysis.viral_reasons[0][:80]
            c.drawString(60, y, f"爆款原因: {reason}")
            y -= 16
        y -= 8

    c.save()
    return _save_history(db, filename, file_path, "pdf")


def _save_history(db: Session, filename: str, file_path: Path, export_type: str) -> ExportHistory:
    size = file_path.stat().st_size if file_path.exists() else 0
    history = ExportHistory(
        filename=filename,
        file_path=str(file_path),
        file_size=size,
        export_type=export_type,
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    return history
