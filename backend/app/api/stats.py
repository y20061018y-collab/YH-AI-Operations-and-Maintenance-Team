from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas import ContentOut, OverviewStats, TrendPoint, ViralStats
from app.services import stats as stats_service

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/overview", response_model=OverviewStats)
def overview(
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
):
    return stats_service.get_overview(db, search=search, date_from=date_from, date_to=date_to)


@router.get("/trend", response_model=list[TrendPoint])
def trend(
    days: int = Query(30, ge=7, le=90),
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
):
    return stats_service.get_trend(
        db,
        days,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )


@router.get("/keywords")
def keywords(
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
):
    return stats_service.get_top_keywords(
        db,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )


@router.get("/viral-list", response_model=list[ContentOut])
def viral_list(
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
):
    from app.api.content import _content_out

    items = stats_service.get_top_viral(
        db,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )
    return [_content_out(c) for c in items]


@router.get("/viral", response_model=ViralStats)
def viral_stats(
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
):
    return stats_service.get_viral_stats(
        db,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )


@router.get("/trends")
def trend_stats(
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
):
    return stats_service.get_trend_stats(
        db,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )
