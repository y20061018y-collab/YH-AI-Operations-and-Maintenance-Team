from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.content import Content


def compute_engagement(likes: int, favorites: int, comments: int) -> int:
    return likes + favorites + comments


def recalculate_scores(db: Session) -> None:
    contents = db.scalars(select(Content)).all()
    if not contents:
        return

    engagements = sorted(c.engagement for c in contents)
    p90_index = max(0, int(len(engagements) * 0.9) - 1)
    p90 = max(engagements[p90_index], 1)
    now = datetime.utcnow()

    for content in contents:
        bonus = 0
        if content.published_at and (now - content.published_at) <= timedelta(days=7):
            bonus += 5
        raw = round(content.engagement / p90 * 80 + bonus)
        content.score = min(99, max(0, raw))
        content.engagement = compute_engagement(content.likes, content.favorites, content.comments)

    db.commit()


def is_viral(score: int) -> bool:
    return score >= settings.viral_threshold
