import asyncio
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote

import yaml

from app.config import settings


def _opencli_command() -> list[str]:
    """Return argv prefix for OpenCLI.

    On Windows, prefer invoking node + main.js directly. Calling opencli.cmd
    goes through cmd.exe, which splits URL query strings on '&'.
    """
    if sys.platform == "win32":
        opencli_cmd = shutil.which("opencli.cmd") or shutil.which("opencli")
        if opencli_cmd:
            main_js = (
                Path(opencli_cmd).resolve().parent
                / "node_modules"
                / "@jackwener"
                / "opencli"
                / "dist"
                / "src"
                / "main.js"
            )
            if main_js.exists():
                node = shutil.which("node") or "node"
                return [node, str(main_js)]
        return [opencli_cmd or "opencli.cmd"]
    return [shutil.which("opencli") or "opencli"]


_PROFILE_ID_RE = re.compile(r"/user/profile/([a-f0-9]{24})", re.IGNORECASE)
_INTERNAL_USER_ID_RE = re.compile(r"^[a-f0-9]{24}$", re.IGNORECASE)


class CrawlerError(Exception):
    pass


class CrawlerService:
    def __init__(self) -> None:
        self.interval = settings.crawl_interval_seconds

    def _parse_opencli_error(self, text: str) -> str:
        cleaned = "\n".join(
            line for line in text.strip().splitlines() if not line.strip().startswith("#")
        ).strip()
        if not cleaned:
            return "OpenCLI 命令执行失败"

        data = self._parse_yaml(cleaned)
        if isinstance(data, dict) and data.get("ok") is False:
            error = data.get("error")
            if isinstance(error, dict):
                help_text = str(error.get("help") or "").strip()
                code = str(error.get("code") or "").strip()
                message = str(error.get("message") or "").strip()
                if help_text:
                    return help_text
                if code == "AUTH_REQUIRED":
                    return "小红书未登录，请在 Chrome 中登录小红书后重试"
                if code == "EMPTY_RESULT":
                    return "未找到可采集的数据"
                if message:
                    return message
            if isinstance(error, str) and error.strip():
                return error.strip()

        return cleaned

    async def run_cmd(self, args: list[str]) -> str:
        def _run() -> str:
            command = [*_opencli_command(), *args]
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=180,
            )
            if result.returncode != 0:
                stderr = result.stderr.strip() or result.stdout.strip()
                raise CrawlerError(self._parse_opencli_error(stderr))
            return result.stdout

        return await asyncio.to_thread(_run)

    def _extract_profile_user_id(self, query: str) -> str | None:
        matched = _PROFILE_ID_RE.search(query)
        return matched.group(1) if matched else None

    def _is_internal_user_id(self, value: str) -> bool:
        return bool(_INTERNAL_USER_ID_RE.fullmatch(value.strip()))

    async def resolve_user_query(self, query: str) -> str:
        cleaned = query.strip()
        if not cleaned:
            raise CrawlerError("请输入用户小红书号或用户主页链接")

        profile_id = self._extract_profile_user_id(cleaned)
        if profile_id:
            return profile_id

        if self._is_internal_user_id(cleaned):
            return cleaned

        return await self._resolve_red_id_via_search(cleaned)

    def _pick_user_id_from_search_entries(
        self, entries: list[dict[str, Any]], red_id: str
    ) -> str | None:
        compact_red_id = red_id.replace(" ", "")
        for entry in entries:
            text = str(entry.get("text", "")).replace(" ", "")
            href = str((entry.get("attrs") or {}).get("href", ""))
            if compact_red_id and compact_red_id in text:
                user_id = self._extract_profile_user_id(href)
                if user_id and self._is_internal_user_id(user_id):
                    return user_id

        for entry in entries:
            text = str(entry.get("text", "")).strip()
            href = str((entry.get("attrs") or {}).get("href", ""))
            if text in {"我", ""}:
                continue
            user_id = self._extract_profile_user_id(href)
            if user_id and self._is_internal_user_id(user_id):
                return user_id

        return None

    async def _resolve_red_id_via_search(self, red_id: str) -> str:
        search_url = (
            "https://www.xiaohongshu.com/search_result?"
            f"keyword={quote(red_id)}&type=51"
        )
        try:
            await self.run_cmd(["browser", "default", "open", search_url])
            await self.run_cmd(["browser", "default", "wait", "time", "5"])
            output = await self.run_cmd(
                [
                    "browser",
                    "default",
                    "find",
                    "--css",
                    "a[href*='user/profile']",
                    "--limit",
                    "30",
                ]
            )
            data = json.loads(output)
            entries = data.get("entries", []) if isinstance(data, dict) else []
            user_id = self._pick_user_id_from_search_entries(entries, red_id)
            if user_id:
                return user_id
        except json.JSONDecodeError as exc:
            raise CrawlerError(
                f"无法通过小红书号“{red_id}”解析用户主页，请粘贴该用户的主页链接"
            ) from exc
        except CrawlerError as exc:
            raise CrawlerError(
                f"无法通过小红书号“{red_id}”找到用户：{exc}"
            ) from exc

        raise CrawlerError(
            f"无法通过小红书号“{red_id}”找到用户，请确认小红书号正确，或粘贴该用户的主页链接"
        )

    async def check_login(self) -> dict[str, Any]:
        try:
            output = await self.run_cmd(["xiaohongshu", "whoami", "-f", "yaml"])
            data = self._parse_yaml(output)
            if isinstance(data, dict):
                account = (
                    data.get("nickname")
                    or data.get("username")
                    or data.get("name")
                    or data.get("user_id")
                    or ""
                )
                return {"logged_in": True, "account": str(account)}
            return {"logged_in": True, "account": ""}
        except Exception as exc:
            return {"logged_in": False, "account": "", "error": str(exc)}

    async def search(self, keyword: str) -> list[dict[str, Any]]:
        output = await self.run_cmd(
            ["xiaohongshu", "search", keyword, "-f", "yaml"]
        )
        return self._normalize_list(output)

    async def fetch_note(self, note_ref: str) -> dict[str, Any]:
        output = await self.run_cmd(
            ["xiaohongshu", "note", note_ref, "-f", "yaml"]
        )
        data = self._parse_yaml(output)
        return self._normalize_field_rows(data)

    async def fetch_user_notes(self, user_query: str, limit: int = 20) -> list[dict[str, Any]]:
        user_id = await self.resolve_user_query(user_query)
        output = await self.run_cmd(
            ["xiaohongshu", "user", user_id, "-f", "yaml", "--limit", str(limit)]
        )
        return self._normalize_list(output)

    def _parse_yaml(self, output: str) -> Any:
        output = output.strip()
        if not output:
            return {}
        try:
            return yaml.safe_load(output)
        except yaml.YAMLError:
            try:
                return json.loads(output)
            except json.JSONDecodeError:
                return {"raw": output}

    def _normalize_list(self, output: str) -> list[dict[str, Any]]:
        data = self._parse_yaml(output)
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict)]
        if isinstance(data, dict):
            for key in ("items", "notes", "feeds", "results", "data"):
                value = data.get(key)
                if isinstance(value, list):
                    return [item for item in value if isinstance(item, dict)]
            return [data]
        return []

    def _normalize_field_rows(self, data: Any) -> dict[str, Any]:
        if isinstance(data, dict):
            if "field" in data and "value" in data:
                return {str(data["field"]): data.get("value")}
            if "raw" in data and isinstance(data["raw"], list):
                return self._normalize_field_rows(data["raw"])
            return data
        if not isinstance(data, list):
            return {}
        merged: dict[str, Any] = {}
        for row in data:
            if not isinstance(row, dict) or "field" not in row:
                continue
            key = str(row["field"])
            value = row.get("value")
            if key in merged and isinstance(merged[key], list) and isinstance(value, list):
                merged[key].extend(value)
            else:
                merged[key] = value
        return merged

    def extract_note_ref(self, item: dict[str, Any]) -> str:
        for key in ("url", "note_url", "link", "share_url", "id", "note_id"):
            value = item.get(key)
            if value:
                return str(value)
        return ""

    def parse_content(self, item: dict[str, Any], keyword_source: str = "") -> dict[str, Any]:
        note_id = str(
            item.get("note_id")
            or item.get("id")
            or item.get("feed_id")
            or self._extract_id_from_url(item.get("url", ""))
            or ""
        )
        likes = self._to_int(item.get("likes") or item.get("liked_count") or item.get("like_count"))
        favorites = self._to_int(
            item.get("favorites")
            or item.get("collects")
            or item.get("collected_count")
            or item.get("collect_count")
            or item.get("favorite_count")
        )
        comments = self._to_int(
            item.get("comments") or item.get("comment_count") or item.get("comments_count")
        )
        title = str(item.get("title") or item.get("display_title") or "")
        author = ""
        user = item.get("user") or item.get("author") or {}
        if isinstance(user, dict):
            author = str(user.get("nickname") or user.get("name") or user.get("username") or "")
        elif user:
            author = str(user)

        images = item.get("images") or item.get("image_list") or []
        image_urls: list[str] = []
        if isinstance(images, list):
            for img in images:
                if isinstance(img, str):
                    image_urls.append(img)
                elif isinstance(img, dict):
                    image_urls.append(
                        str(img.get("url") or img.get("url_default") or img.get("original") or "")
                    )

        body = str(item.get("content") or item.get("desc") or item.get("body") or "")
        keywords = self._extract_keywords(item, body)

        return {
            "note_id": note_id or self.extract_note_ref(item),
            "source_url": str(item.get("url") or item.get("note_url") or item.get("link") or ""),
            "title": title,
            "author": author,
            "body": body,
            "likes": likes,
            "favorites": favorites,
            "comments": comments,
            "shares": self._to_int(item.get("shares") or item.get("share_count")),
            "cover_url": str(
                item.get("cover")
                or item.get("cover_url")
                or (image_urls[0] if image_urls else "")
            ),
            "image_urls": [u for u in image_urls if u],
            "keywords": keywords,
            "keyword_source": keyword_source,
            "published_at": item.get("time") or item.get("publish_time") or item.get("created_at"),
        }

    def _extract_keywords(self, item: dict[str, Any], body: str) -> list[str]:
        keywords: list[str] = []
        for key in ("tags", "keywords", "tag_list", "hash_tags", "topics", "note_tags"):
            keywords.extend(self._normalize_tag_values(item.get(key)))
        keywords.extend(self._extract_hashtags_from_text(body))
        return self._dedupe_keywords(keywords)

    def _normalize_tag_values(self, raw: Any) -> list[str]:
        if raw is None:
            return []
        if isinstance(raw, str):
            return [self._clean_tag(token) for token in re.split(r"[,，]+", raw) if self._clean_tag(token)]
        if not isinstance(raw, list):
            return []
        values: list[str] = []
        for tag in raw:
            if isinstance(tag, str):
                cleaned = self._clean_tag(tag)
                if cleaned:
                    values.append(cleaned)
            elif isinstance(tag, dict):
                name = tag.get("name") or tag.get("title") or tag.get("tag_name") or tag.get("text")
                cleaned = self._clean_tag(str(name)) if name else ""
                if cleaned:
                    values.append(cleaned)
        return values

    def _extract_hashtags_from_text(self, text: str) -> list[str]:
        if not text:
            return []
        return [self._clean_tag(match) for match in re.findall(r"#([^\s#\[【]+)", text) if self._clean_tag(match)]

    def _clean_tag(self, value: str) -> str:
        return value.strip().lstrip("#").strip()

    def _dedupe_keywords(self, keywords: list[str]) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []
        for keyword in keywords:
            cleaned = self._clean_tag(keyword)
            if not cleaned:
                continue
            key = cleaned.casefold()
            if key in seen:
                continue
            seen.add(key)
            result.append(cleaned)
        return result

    def _extract_id_from_url(self, url: str) -> str:
        if not url:
            return ""
        match = re.search(r"/(?:explore|search_result|note)/([a-zA-Z0-9]+)", url)
        return match.group(1) if match else ""

    def _to_int(self, value: Any) -> int:
        try:
            if value is None:
                return 0
            if isinstance(value, str):
                value = value.replace(",", "").strip()
                if not value:
                    return 0
            return int(float(value))
        except (TypeError, ValueError):
            return 0


crawler_service = CrawlerService()
