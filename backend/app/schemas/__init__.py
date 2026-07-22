from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ContentOut(BaseModel):
    id: int
    note_id: str
    source_url: str
    title: str
    author: str
    body: str
    likes: int
    favorites: int
    comments: int
    engagement: int
    score: int
    cover_url: str
    image_urls: list[str]
    keywords: list[str]
    keyword_source: str
    published_at: datetime | None
    crawled_at: datetime
    has_analysis: bool = False

    model_config = {"from_attributes": True}


class ContentListResponse(BaseModel):
    items: list[ContentOut]
    total: int
    page: int
    page_size: int


class ContentBatchDeleteResponse(BaseModel):
    deleted: int


class ContentBatchRefreshResponse(BaseModel):
    refreshed: int


class AnalysisOut(BaseModel):
    id: int
    content_id: int
    image_styles: list[str]
    colors: list[str]
    layout: str
    design_tactics: list[str]
    title_segs: list[dict[str, Any]]
    marketing_tactics: list[str]
    pain_points: list[str]
    viral_reasons: list[str]
    analyzed_at: datetime

    model_config = {"from_attributes": True}


class ContentDetailOut(ContentOut):
    analysis: AnalysisOut | None = None


class CrawlTaskCreate(BaseModel):
    task_type: str = "keyword"
    query: str
    limit: int = Field(default=20, ge=1, le=100)


class CrawlTaskOut(BaseModel):
    id: int
    task_type: str
    query: str
    status: str
    progress: int
    total: int
    error_msg: str
    created_at: datetime
    finished_at: datetime | None

    model_config = {"from_attributes": True}


class AISettings(BaseModel):
    api_key: str = ""
    base_url: str = "https://api.deepseek.com"
    model: str = "deepseek-chat"


class CollectSettings(BaseModel):
    crawl_interval_seconds: float = 2.5
    crawl_default_limit: int = 20
    auto_crawl_enabled: bool = False
    auto_crawl_keywords: str = ""


class SettingsOut(BaseModel):
    ai: AISettings
    collect: CollectSettings
    xhs_logged_in: bool = False
    xhs_account: str = ""


class TagCategoryOut(BaseModel):
    id: int
    name: str
    icon: str
    count: int = 0

    model_config = {"from_attributes": True}


class TagOut(BaseModel):
    id: int
    name: str
    color: str
    count: int
    category_id: int

    model_config = {"from_attributes": True}


class TagCreate(BaseModel):
    name: str
    color: str = "blue"
    category_id: int = 1


class TagMergeRequest(BaseModel):
    tag_ids: list[int]
    name: str


class AssetOut(BaseModel):
    id: int
    asset_type: str
    formula: str
    examples: list[str]
    source: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AssetCreate(BaseModel):
    asset_type: str = "templates"
    formula: str = ""
    examples: list[str] = []
    source: str = ""
    content: str = ""


class ExportRequest(BaseModel):
    export_type: str = "excel"
    scope: str = "all"
    modules: list[str] = ["content", "image", "viral"]
    date_start: str | None = None
    date_end: str | None = None


class ExportHistoryOut(BaseModel):
    id: int
    filename: str
    file_size: int
    export_type: str
    created_at: datetime

    model_config = {"from_attributes": True}


class OverviewStats(BaseModel):
    total_content: int
    viral_count: int
    avg_engagement: float
    high_engagement_rate: float
    total_change: str
    viral_rate: str
    engagement_change: str
    high_rate_change: str


class TrendPoint(BaseModel):
    date: str
    engagement: int
    viral_count: int


class KeywordStat(BaseModel):
    keyword: str
    count: int


class ViralStats(BaseModel):
    keywords: list[KeywordStat]
    styles: list[dict[str, Any]]
    publish_heatmap: list[list[int]]
    content_types: list[dict[str, Any]]
    cross_data: list[dict[str, Any]]


class TrendStats(BaseModel):
    rising: list[dict[str, Any]]
    falling: list[dict[str, Any]]
    cards: list[dict[str, Any]]
    series: dict[str, list[int]]
