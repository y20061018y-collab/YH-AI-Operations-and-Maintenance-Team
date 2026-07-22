from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.tag import Tag, TagCategory
from app.schemas import TagCategoryOut, TagCreate, TagMergeRequest, TagOut
router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("/categories", response_model=list[TagCategoryOut])
def list_categories(db: Session = Depends(get_db)):
    categories = db.scalars(select(TagCategory)).all()
    if not categories:
        defaults = [
            TagCategory(name="营销套路类", icon="🎯"),
            TagCategory(name="图片风格类", icon="🎨"),
            TagCategory(name="用户痛点类", icon="💡"),
            TagCategory(name="内容类型类", icon="📂"),
        ]
        db.add_all(defaults)
        db.commit()
        categories = db.scalars(select(TagCategory)).all()

    result = []
    for cat in categories:
        count = db.scalar(
            select(func.count()).select_from(Tag).where(Tag.category_id == cat.id)
        ) or 0
        result.append(TagCategoryOut(id=cat.id, name=cat.name, icon=cat.icon, count=count))
    return result


@router.get("", response_model=list[TagOut])
def list_tags(category_id: int | None = None, search: str | None = None, db: Session = Depends(get_db)):
    tags = list(db.scalars(select(Tag)).all())
    if category_id:
        tags = [t for t in tags if t.category_id == category_id]
    if search:
        tags = [t for t in tags if search in t.name]
    return tags


@router.post("", response_model=TagOut)
def create_tag(payload: TagCreate, db: Session = Depends(get_db)):
    tag = Tag(name=payload.name, color=payload.color, category_id=payload.category_id, count=0)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


@router.post("/merge")
def merge_tags(payload: TagMergeRequest, db: Session = Depends(get_db)):
    if len(payload.tag_ids) < 2:
        raise HTTPException(status_code=400, detail="至少选择两个标签")
    tags = list(db.scalars(select(Tag).where(Tag.id.in_(payload.tag_ids))).all())
    if len(tags) < 2:
        raise HTTPException(status_code=400, detail="标签不存在")
    total_count = sum(t.count for t in tags)
    primary = tags[0]
    primary.name = payload.name
    primary.count = total_count
    for tag in tags[1:]:
        db.delete(tag)
    db.commit()
    return {"ok": True}
