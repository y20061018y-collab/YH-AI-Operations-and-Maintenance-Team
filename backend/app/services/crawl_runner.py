import asyncio
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.content import Content, CrawlTask
from app.services.crawler import CrawlerError, crawler_service
from app.services.scorer import compute_engagement, recalculate_scores


def _parse_datetime(value) -> datetime | None:
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    text = str(value)
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(text[:19], fmt)
        except ValueError:
            continue
    return None


def upsert_content(db: Session, parsed: dict) -> Content:
    note_id = parsed.get("note_id") or parsed.get("source_url")
    if not note_id:
        raise ValueError("Missing note_id")

    content = db.scalar(select(Content).where(Content.note_id == note_id))
    if not content:
        content = Content(note_id=note_id)
        db.add(content)

    content.source_url = parsed.get("source_url", "")
    content.title = parsed.get("title", "")
    content.author = parsed.get("author", "")
    content.body = parsed.get("body", "")
    content.likes = parsed.get("likes", 0)
    content.favorites = parsed.get("favorites", 0)
    content.comments = parsed.get("comments", 0)
    content.shares = parsed.get("shares", 0)
    content.engagement = compute_engagement(content.likes, content.favorites, content.comments)
    content.cover_url = parsed.get("cover_url", "")
    content.image_urls = parsed.get("image_urls", [])
    content.keywords = parsed.get("keywords", [])
    content.keyword_source = parsed.get("keyword_source", "")
    content.published_at = _parse_datetime(parsed.get("published_at"))
    content.crawled_at = datetime.utcnow()
    db.commit()
    db.refresh(content)
    return content


async def refresh_contents(db: Session, content_ids: list[int]) -> int:
    contents = list(db.scalars(select(Content).where(Content.id.in_(content_ids))))
    refreshed = 0
    for content in contents:
        note_ref = content.source_url or content.note_id
        if not note_ref:
            continue
        try:
            detail = await crawler_service.fetch_note(note_ref)
            merged = {
                "url": content.source_url,
                "note_id": content.note_id,
                "title": content.title,
                "author": content.author,
                **detail,
            }
            parsed = crawler_service.parse_content(merged, keyword_source=content.keyword_source or "")
            content.source_url = parsed.get("source_url", content.source_url)
            content.title = parsed.get("title", content.title)
            content.author = parsed.get("author", content.author)
            content.body = parsed.get("body", content.body)
            content.likes = parsed.get("likes", content.likes)
            content.favorites = parsed.get("favorites", content.favorites)
            content.comments = parsed.get("comments", content.comments)
            content.shares = parsed.get("shares", content.shares)
            content.engagement = compute_engagement(content.likes, content.favorites, content.comments)
            content.keywords = parsed.get("keywords", [])
            content.crawled_at = datetime.utcnow()
            refreshed += 1
        except CrawlerError:
            continue
        await asyncio.sleep(settings.crawl_interval_seconds)
    if refreshed:
        recalculate_scores(db)
        db.commit()
    return refreshed


async def run_crawl_task(db: Session, task_id: int, limit: int) -> None:
    task = db.get(CrawlTask, task_id)
    if not task:
        return

    task.status = "running"
    task.progress = 0
    task.error_msg = ""
    db.commit()

    try:
        login = await crawler_service.check_login()
        if not login.get("logged_in"):
            raise CrawlerError("小红书未登录，请在 Chrome 中登录小红书后重试")

        if task.task_type == "keyword":
            items = await crawler_service.search(task.query)
        else:
            items = await crawler_service.fetch_user_notes(task.query, limit=limit)

        items = items[:limit]
        task.total = len(items)
        db.commit()

        for index, item in enumerate(items, start=1):
            note_ref = crawler_service.extract_note_ref(item)
            if not note_ref:
                continue
            try:
                detail = await crawler_service.fetch_note(note_ref)
                merged = {**item, **detail}
            except CrawlerError:
                merged = item
            parsed = crawler_service.parse_content(merged, keyword_source=task.query)
            upsert_content(db, parsed)
            task.progress = index
            db.commit()
            await asyncio.sleep(settings.crawl_interval_seconds)

        recalculate_scores(db)
        task.status = "completed"
        task.finished_at = datetime.utcnow()
        db.commit()
    except Exception as exc:
        task.status = "failed"
        task.error_msg = str(exc)
        task.finished_at = datetime.utcnow()
        db.commit()
