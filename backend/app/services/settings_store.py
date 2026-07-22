import json

from sqlalchemy.orm import Session

from app.config import settings
from app.models.settings import AppSetting
from app.schemas import AISettings, CollectSettings


SETTING_KEYS = {
    "deepseek_api_key": "ai.api_key",
    "deepseek_base_url": "ai.base_url",
    "deepseek_model": "ai.model",
    "crawl_interval_seconds": "collect.crawl_interval_seconds",
    "crawl_default_limit": "collect.crawl_default_limit",
    "auto_crawl_enabled": "collect.auto_crawl_enabled",
    "auto_crawl_keywords": "collect.auto_crawl_keywords",
}


def get_setting(db: Session, key: str, default: str = "") -> str:
    row = db.query(AppSetting).filter(AppSetting.key == key).first()
    return row.value if row else default


def set_setting(db: Session, key: str, value: str) -> None:
    row = db.query(AppSetting).filter(AppSetting.key == key).first()
    if row:
        row.value = value
    else:
        db.add(AppSetting(key=key, value=value))
    db.commit()


def get_ai_settings(db: Session) -> AISettings:
    return AISettings(
        api_key=get_setting(db, "deepseek_api_key", settings.deepseek_api_key),
        base_url=get_setting(db, "deepseek_base_url", settings.deepseek_base_url),
        model=get_setting(db, "deepseek_model", settings.deepseek_model),
    )


def save_ai_settings(db: Session, ai: AISettings) -> None:
    set_setting(db, "deepseek_api_key", ai.api_key)
    set_setting(db, "deepseek_base_url", ai.base_url)
    set_setting(db, "deepseek_model", ai.model)


def get_collect_settings(db: Session) -> CollectSettings:
    return CollectSettings(
        crawl_interval_seconds=float(
            get_setting(db, "crawl_interval_seconds", str(settings.crawl_interval_seconds))
        ),
        crawl_default_limit=int(
            get_setting(db, "crawl_default_limit", str(settings.crawl_default_limit))
        ),
        auto_crawl_enabled=get_setting(db, "auto_crawl_enabled", "false").lower() == "true",
        auto_crawl_keywords=get_setting(db, "auto_crawl_keywords", ""),
    )


def save_collect_settings(db: Session, collect: CollectSettings) -> None:
    set_setting(db, "crawl_interval_seconds", str(collect.crawl_interval_seconds))
    set_setting(db, "crawl_default_limit", str(collect.crawl_default_limit))
    set_setting(db, "auto_crawl_enabled", json.dumps(collect.auto_crawl_enabled))
    set_setting(db, "auto_crawl_keywords", collect.auto_crawl_keywords)
