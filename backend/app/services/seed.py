from datetime import datetime, timedelta

from sqlalchemy import select

from app.db import SessionLocal, init_db
from app.models.content import Content
from app.services.scorer import compute_engagement, recalculate_scores


def seed_demo_data() -> None:
    init_db()
    db = SessionLocal()
    try:
        existing = db.scalar(select(Content).limit(1))
        if existing:
            return

        samples = [
            {
                "note_id": "demo1",
                "title": "10个油皮亲妈护肤品推荐！第3个无限回购",
                "author": "美妆达人小鹿",
                "likes": 8432,
                "favorites": 5621,
                "comments": 1283,
                "keywords": ["油皮亲妈", "护肤品推荐", "无限回购"],
                "body": "作为油皮敏感肌，试了上百款产品终于找到这10款！",
            },
            {
                "note_id": "demo2",
                "title": "通勤穿搭｜一周5天不重样 打工人必看",
                "author": "穿搭师CC",
                "likes": 12341,
                "favorites": 8920,
                "comments": 2156,
                "keywords": ["通勤穿搭", "不重样", "打工人"],
                "body": "每天早上都在纠结穿什么？给你整理了一周五天通勤look！",
            },
            {
                "note_id": "demo3",
                "title": "平价替代大牌！这5款彩妆省下一套房",
                "author": "省钱小能手Amy",
                "likes": 18900,
                "favorites": 14230,
                "comments": 4521,
                "keywords": ["平价替代", "彩妆", "省钱"],
                "body": "大牌虽好但真的贵！这5款平价彩妆效果完全不输大牌！",
            },
            {
                "note_id": "demo4",
                "title": "避雷！这些网红护肤品千万别一起用",
                "author": "成分党小K",
                "likes": 15230,
                "favorites": 11200,
                "comments": 3890,
                "keywords": ["避雷", "护肤品", "成分"],
                "body": "很多博主不会告诉你，这些成分混用不仅没效果还会烂脸！",
            },
        ]

        now = datetime.utcnow()
        for index, item in enumerate(samples):
            content = Content(
                note_id=item["note_id"],
                title=item["title"],
                author=item["author"],
                body=item["body"],
                likes=item["likes"],
                favorites=item["favorites"],
                comments=item["comments"],
                keywords=item["keywords"],
                keyword_source=item["keywords"][0],
                published_at=now - timedelta(days=index + 1),
                crawled_at=now - timedelta(days=index),
            )
            content.engagement = compute_engagement(content.likes, content.favorites, content.comments)
            db.add(content)
        db.commit()
        recalculate_scores(db)
    finally:
        db.close()
