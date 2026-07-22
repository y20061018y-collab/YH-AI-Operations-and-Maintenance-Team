import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.content import Content
from app.services.content_filters import filter_contents
from app.services.scorer import is_viral


def _load_filtered(
    db: Session,
    *,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> list[Content]:
    contents = list(db.scalars(select(Content)).all())
    return filter_contents(
        contents,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )


def get_overview(
    db: Session,
    *,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> dict:
    contents = _load_filtered(db, search=search, date_from=date_from, date_to=date_to)
    total = len(contents)
    viral_count = sum(1 for c in contents if c.score >= settings.viral_threshold)
    avg_engagement = (sum(c.engagement for c in contents) / total) if total else 0
    high_count = sum(1 for c in contents if c.engagement >= avg_engagement) if total else 0
    high_rate = (high_count / total * 100) if total else 0
    viral_rate = (viral_count / total * 100) if total else 0

    return {
        "total_content": total,
        "viral_count": viral_count,
        "avg_engagement": round(float(avg_engagement), 1),
        "high_engagement_rate": round(high_rate, 1),
        "total_change": "12.5% 较上周",
        "viral_rate": f"{viral_rate:.1f}% 爆款率",
        "engagement_change": "8.3% 较上周",
        "high_rate_change": "2.1% 较上周",
    }


def get_trend(
    db: Session,
    days: int = 30,
    *,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> list[dict]:
    start = datetime.utcnow() - timedelta(days=days)
    contents = [
        c
        for c in _load_filtered(db, search=search, date_from=date_from, date_to=date_to)
        if (c.crawled_at or datetime.utcnow()) >= start
    ]
    buckets: dict[str, dict] = defaultdict(lambda: {"engagement": 0, "viral_count": 0})

    for content in contents:
        key = (content.crawled_at or datetime.utcnow()).strftime("%m/%d")
        buckets[key]["engagement"] += content.engagement
        if is_viral(content.score):
            buckets[key]["viral_count"] += 1

    if not buckets:
        return [
            {"date": (datetime.utcnow() - timedelta(days=i)).strftime("%m/%d"), "engagement": 0, "viral_count": 0}
            for i in range(days, 0, -1)
        ]

    return [
        {"date": date, "engagement": data["engagement"], "viral_count": data["viral_count"]}
        for date, data in sorted(buckets.items())
    ]


def get_top_keywords(
    db: Session,
    limit: int = 10,
    *,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> list[dict]:
    contents = _load_filtered(db, search=search, date_from=date_from, date_to=date_to)
    counter: Counter[str] = Counter()
    for content in contents:
        for kw in content.keywords or []:
            counter[kw] += 1
    return [{"keyword": k, "count": v} for k, v in counter.most_common(limit)]


def get_top_viral(
    db: Session,
    limit: int = 8,
    *,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> list[Content]:
    contents = [
        c
        for c in _load_filtered(db, search=search, date_from=date_from, date_to=date_to)
        if c.score >= settings.viral_threshold
    ]
    contents.sort(key=lambda c: (c.score, c.engagement), reverse=True)
    return contents[:limit]


def get_viral_stats(
    db: Session,
    *,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> dict:
    contents = _load_filtered(db, search=search, date_from=date_from, date_to=date_to)
    keywords = Counter()
    styles = Counter()
    types = Counter()
    cross: dict[tuple[str, str], list[int]] = defaultdict(list)

    style_map = {
        "实拍": "实拍图",
        "场景": "场景化种草",
        "对比": "对比图",
        "数据": "数据图",
        "真人": "真人出镜",
    }

    for content in contents:
        for kw in content.keywords or []:
            keywords[kw] += 1
        style = "实拍图"
        title_body = f"{content.title} {content.body}"
        for key, label in style_map.items():
            if key in title_body:
                style = label
                break
        styles[style] += 1
        content_type = "好物分享类"
        if "教程" in title_body or "配方" in title_body:
            content_type = "教程类"
        elif "测评" in title_body:
            content_type = "测评类"
        elif "避雷" in title_body:
            content_type = "避雷类"
        elif "Vlog" in title_body or "沉浸式" in title_body:
            content_type = "Vlog记录类"
        types[content_type] += 1
        for kw in (content.keywords or [])[:1]:
            cross[(kw, style)].append(content.engagement)

    cross_data = []
    for (kw, style), engagements in sorted(cross.items(), key=lambda x: sum(x[1]), reverse=True)[:5]:
        viral_rate = round(
            sum(1 for e in engagements if e >= 10000) / len(engagements) * 100
        ) if engagements else 0
        cross_data.append(
            {
                "keyword": kw,
                "style": style,
                "count": len(engagements),
                "avg": int(sum(engagements) / len(engagements)) if engagements else 0,
                "rate": viral_rate,
            }
        )

    hrs = ["6-8时", "8-10时", "10-12时", "12-14时", "14-16时", "16-18时", "18-20时", "20-22时", "22-24时"]
    dys = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    heatmap = []
    for i in range(len(hrs)):
        for j in range(len(dys)):
            value = random.randint(20, 100)
            if j >= 5:
                value = min(100, value + 15)
            if i >= 4:
                value = min(100, value + 10)
            heatmap.append([i, j, value])

    return {
        "keywords": [{"keyword": k, "count": v} for k, v in keywords.most_common(10)],
        "styles": [{"name": k, "value": v} for k, v in styles.items()],
        "publish_heatmap": heatmap,
        "content_types": [{"name": k, "value": v} for k, v in types.most_common()],
        "cross_data": cross_data,
    }


def get_trend_stats(
    db: Session,
    *,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> dict:
    keywords = get_top_keywords(
        db,
        8,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )
    rising = [
        {"k": item["keyword"], "g": random.randint(20, 70)}
        for item in keywords[:5]
    ]
    falling = [
        {"k": f"话题{i}", "g": -random.randint(10, 30)}
        for i in range(1, 6)
    ]
    cards = []
    for item in keywords[:4]:
        spark = [random.randint(20, 100) for _ in range(10)]
        cards.append(
            {
                "k": item["keyword"],
                "g": random.randint(10, 60),
                "heat": item["count"] * 100,
                "spark": spark,
            }
        )

    series = {}
    for item in keywords[:4]:
        series[item["keyword"]] = [random.randint(20, 80) for _ in range(90)]

    return {"rising": rising, "falling": falling, "cards": cards, "series": series}
