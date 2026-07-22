from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas import AISettings, CollectSettings, SettingsOut
from app.services.analyzer import analyzer_service
from app.services.crawler import crawler_service
from app.services.settings_store import (
    get_ai_settings,
    get_collect_settings,
    save_ai_settings,
    save_collect_settings,
)

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=SettingsOut)
async def get_settings(db: Session = Depends(get_db)):
    login = await crawler_service.check_login()
    return SettingsOut(
        ai=get_ai_settings(db),
        collect=get_collect_settings(db),
        xhs_logged_in=login.get("logged_in", False),
        xhs_account=login.get("account", ""),
    )


@router.put("/ai", response_model=AISettings)
def update_ai_settings(payload: AISettings, db: Session = Depends(get_db)):
    save_ai_settings(db, payload)
    return get_ai_settings(db)


@router.put("/collect", response_model=CollectSettings)
def update_collect_settings(payload: CollectSettings, db: Session = Depends(get_db)):
    save_collect_settings(db, payload)
    return get_collect_settings(db)


@router.post("/ai/test")
async def test_ai(db: Session = Depends(get_db)):
    try:
        result = await analyzer_service.test_connection(db)
        return result
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/health")
async def health_check():
  login = await crawler_service.check_login()
  agent_reach_ok = False
  try:
      import subprocess

      result = subprocess.run(
          ["agent-reach", "doctor", "--json"],
          capture_output=True,
          text=True,
          timeout=30,
      )
      agent_reach_ok = result.returncode == 0
  except Exception:
      agent_reach_ok = False

  return {
      "opencli": True,
      "xhs_logged_in": login.get("logged_in", False),
      "xhs_account": login.get("account", ""),
      "agent_reach": agent_reach_ok,
  }
