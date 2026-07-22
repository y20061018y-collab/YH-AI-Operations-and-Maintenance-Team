from datetime import date, datetime

from app.models.content import Content


def parse_date(value: str | None) -> date | None:
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()


def content_effective_date(content: Content) -> date:
    dt = content.published_at or content.crawled_at
    if dt is None:
        return date.min
    return dt.date() if isinstance(dt, datetime) else dt


def filter_contents(
    contents: list[Content],
    *,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> list[Content]:
    start = parse_date(date_from)
    end = parse_date(date_to)
    query = (search or "").strip().lower()

    filtered = contents
    if query:
        filtered = [
            c
            for c in filtered
            if query in c.title.lower() or query in c.author.lower()
        ]
    if start:
        filtered = [c for c in filtered if content_effective_date(c) >= start]
    if end:
        filtered = [c for c in filtered if content_effective_date(c) <= end]
    return filtered
