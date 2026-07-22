import json
import re
from pathlib import Path

import yaml
from openai import OpenAI
from sqlalchemy.orm import Session

from app.models.content import Analysis, Content
from app.models.tag import Tag
from app.models.asset import Asset
from app.services.settings_store import get_ai_settings


class AnalyzerService:
    def __init__(self) -> None:
        prompt_path = Path(__file__).resolve().parents[1] / "prompts" / "analysis.yaml"
        with open(prompt_path, encoding="utf-8") as f:
            self.prompts = yaml.safe_load(f)

    def _client(self, db: Session) -> OpenAI:
        ai = get_ai_settings(db)
        if not ai.api_key:
            raise ValueError("请先在设置中心配置 DeepSeek API Key")
        return OpenAI(api_key=ai.api_key, base_url=ai.base_url)

    async def test_connection(self, db: Session) -> dict:
        client = self._client(db)
        ai = get_ai_settings(db)
        response = client.chat.completions.create(
            model=ai.model,
            messages=[{"role": "user", "content": "回复 OK"}],
            max_tokens=10,
        )
        text = response.choices[0].message.content or ""
        return {"ok": True, "message": text.strip()}

    async def analyze_content(self, db: Session, content: Content) -> Analysis:
        client = self._client(db)
        ai = get_ai_settings(db)
        user_prompt = self.prompts["user_prompt"].format(
            title=content.title,
            author=content.author,
            body=content.body or "无正文",
            keywords=", ".join(content.keywords or []),
            likes=content.likes,
            favorites=content.favorites,
            comments=content.comments,
        )
        response = client.chat.completions.create(
            model=ai.model,
            messages=[
                {"role": "system", "content": self.prompts["system_prompt"]},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
        )
        raw = response.choices[0].message.content or "{}"
        data = self._parse_json(raw)

        if content.analysis:
            analysis = content.analysis
        else:
            analysis = Analysis(content_id=content.id)
            db.add(analysis)

        analysis.image_styles = data.get("image_styles", [])
        analysis.colors = data.get("colors", [])
        analysis.layout = data.get("layout", "")
        analysis.design_tactics = data.get("design_tactics", [])
        analysis.title_segs = data.get("title_segs", [])
        analysis.marketing_tactics = data.get("marketing_tactics", [])
        analysis.pain_points = data.get("pain_points", [])
        analysis.viral_reasons = data.get("viral_reasons", [])

        self._sync_tags_and_assets(db, content, analysis)
        db.commit()
        db.refresh(analysis)
        return analysis

    def _parse_json(self, raw: str) -> dict:
        raw = raw.strip()
        if raw.startswith("```"):
            raw = re.sub(r"^```(?:json)?\s*", "", raw)
            raw = re.sub(r"\s*```$", "", raw)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if match:
                return json.loads(match.group())
            return {}

    def _sync_tags_and_assets(self, db: Session, content: Content, analysis: Analysis) -> None:
        tag_names = set(analysis.marketing_tactics or [])
        tag_names.update(analysis.design_tactics or [])
        for name in tag_names:
            if not name:
                continue
            tag = db.query(Tag).filter(Tag.name == name).first()
            if tag:
                tag.count += 1
            else:
                db.add(Tag(name=name, color="blue", count=1, category_id=1))

        if content.title:
            formula = self._infer_formula(content.title)
            existing = (
                db.query(Asset)
                .filter(Asset.formula == formula, Asset.asset_type == "templates")
                .first()
            )
            if existing:
                if content.title not in existing.examples:
                    existing.examples = list(existing.examples or []) + [content.title]
            else:
                db.add(
                    Asset(
                        asset_type="templates",
                        formula=formula,
                        examples=[content.title],
                        source=f"爆款内容 · {content.keyword_source or '自动分析'}",
                    )
                )

    def _infer_formula(self, title: str) -> str:
        if re.search(r"\d+", title):
            return "【数字】+【痛点】+【解决方案】"
        if "避雷" in title or "别买" in title:
            return "【避雷/别买】+【品类】+【原因悬念】"
        if "穿搭" in title or "通勤" in title:
            return "【场景】+【穿搭/好物】+【不重样】"
        if "沉浸式" in title:
            return "【沉浸式】+【场景】+【数量+好物分享】"
        return "【人群定位】+【痛点/效果】+【结果承诺】"


analyzer_service = AnalyzerService()
