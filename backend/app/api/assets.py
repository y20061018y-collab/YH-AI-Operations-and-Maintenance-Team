from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.asset import Asset
from app.schemas import AssetCreate, AssetOut

router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("", response_model=list[AssetOut])
def list_assets(asset_type: str | None = None, db: Session = Depends(get_db)):
    assets = list(db.scalars(select(Asset).order_by(Asset.created_at.desc())).all())
    if asset_type:
        assets = [a for a in assets if a.asset_type == asset_type]
    if not assets:
        seed = [
            Asset(
                asset_type="templates",
                formula="【数字】+【痛点】+【解决方案】",
                examples=["10个油皮亲妈护肤品推荐！第3个无限回购"],
                source="系统预设",
            ),
            Asset(
                asset_type="templates",
                formula="【避雷/别买】+【品类】+【原因悬念】",
                examples=["避雷！这些网红护肤品千万别一起用"],
                source="系统预设",
            ),
        ]
        db.add_all(seed)
        db.commit()
        assets = list(db.scalars(select(Asset)).all())
    return assets


@router.post("", response_model=AssetOut)
def create_asset(payload: AssetCreate, db: Session = Depends(get_db)):
    asset = Asset(**payload.model_dump())
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


@router.delete("/{asset_id}")
def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="素材不存在")
    db.delete(asset)
    db.commit()
    return {"ok": True}
