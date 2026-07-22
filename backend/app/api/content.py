from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.models.content import Content
from app.schemas import (
    ContentBatchDeleteResponse,
    ContentBatchRefreshResponse,
    ContentDetailOut,
    ContentListResponse,
    ContentOut,
)
from app.services.crawl_runner import refresh_contents
from app.services.content_filters import filter_contents

router = APIRouter(prefix="/contents", tags=["contents"])


def _content_out(content: Content) -> ContentOut:
    return ContentOut(
        id=content.id,
        note_id=content.note_id,
        source_url=content.source_url,
        title=content.title,
        author=content.author,
        body=content.body,
        likes=content.likes,
        favorites=content.favorites,
        comments=content.comments,
        engagement=content.engagement,
        score=content.score,
        cover_url=content.cover_url,
        image_urls=content.image_urls or [],
        keywords=content.keywords or [],
        keyword_source=content.keyword_source,
        published_at=content.published_at,
        crawled_at=content.crawled_at,
        has_analysis=content.analysis is not None,
    )


@router.get("", response_model=ContentListResponse)
def list_contents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = None,
    sort_by: str = "engagement",
    viral_only: bool = False,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
):
    query = select(Content).options(joinedload(Content.analysis))
    contents = list(db.scalars(query).unique().all())

    if keyword:
        contents = [c for c in contents if keyword in (c.keywords or [])]
    if viral_only:
        contents = [c for c in contents if c.score >= 80]
    contents = filter_contents(
        contents,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )

    sort_map = {
        "engagement": lambda c: c.engagement,
        "likes": lambda c: c.likes,
        "time": lambda c: c.published_at or c.crawled_at,
        "score": lambda c: c.score,
    }
    contents.sort(key=sort_map.get(sort_by, sort_map["engagement"]), reverse=True)

    total = len(contents)
    start = (page - 1) * page_size
    end = start + page_size
    items = [_content_out(c) for c in contents[start:end]]
    return ContentListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/keywords", response_model=list[str])
def list_keywords(db: Session = Depends(get_db)):
    contents = db.scalars(select(Content)).all()
    keywords = set()
    for content in contents:
        keywords.update(content.keywords or [])
    return sorted(keywords)


@router.post("/batch-delete", response_model=ContentBatchDeleteResponse)
def batch_delete_contents(content_ids: list[int], db: Session = Depends(get_db)):
    if not content_ids:
        raise HTTPException(status_code=400, detail="请选择要删除的内容")
    contents = list(db.scalars(select(Content).where(Content.id.in_(content_ids))))
    for content in contents:
        db.delete(content)
    db.commit()
    return ContentBatchDeleteResponse(deleted=len(contents))


@router.post("/batch-refresh", response_model=ContentBatchRefreshResponse)
async def batch_refresh_contents(content_ids: list[int], db: Session = Depends(get_db)):
    if not content_ids:
        raise HTTPException(status_code=400, detail="请选择要刷新的内容")
    refreshed = await refresh_contents(db, content_ids)
    return ContentBatchRefreshResponse(refreshed=refreshed)


@router.get("/{content_id}", response_model=ContentDetailOut)
def get_content(content_id: int, db: Session = Depends(get_db)):
    content = db.scalar(
        select(Content).options(joinedload(Content.analysis)).where(Content.id == content_id)
    )
    if not content:
        raise HTTPException(status_code=404, detail="内容不存在")
    return ContentDetailOut(
        **_content_out(content).model_dump(),
        analysis=content.analysis,
    )
