from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import analysis, assets, content, crawl, export, settings, stats, tags
from app.config import settings as app_settings
from app.db import init_db
from app.services.seed import seed_demo_data

app = FastAPI(title=app_settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=app_settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = app_settings.api_prefix
app.include_router(content.router, prefix=api_prefix)
app.include_router(crawl.router, prefix=api_prefix)
app.include_router(analysis.router, prefix=api_prefix)
app.include_router(stats.router, prefix=api_prefix)
app.include_router(tags.router, prefix=api_prefix)
app.include_router(assets.router, prefix=api_prefix)
app.include_router(export.router, prefix=api_prefix)
app.include_router(settings.router, prefix=api_prefix)


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    seed_demo_data()


@app.get("/")
def root():
    return {"name": app_settings.app_name, "status": "ok"}
