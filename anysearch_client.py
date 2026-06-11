# -*- coding: utf-8 -*-
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib import error, request


BASE_URL = "https://api.anysearch.com"
SEARCH_ENDPOINT = f"{BASE_URL}/v1/search"
ENV_FILE = Path(__file__).resolve().parent / ".env"


def load_local_env(env_path: Path = ENV_FILE) -> None:
    """Load simple KEY=VALUE pairs from a local .env file into os.environ."""
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


class AnySearchClient:
    def __init__(self, api_key: Optional[str] = None, timeout: int = 30) -> None:
        load_local_env()
        self.api_key = api_key or os.getenv("ANYSEARCH_API_KEY")
        self.timeout = timeout

    def search(
        self,
        query: str,
        max_results: int = 5,
        domain: Optional[str] = None,
        tag: Optional[str] = None,
        content_types: Optional[List[str]] = None,
        zone: Optional[str] = None,
        language: str = "zh-CN",
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not query or not query.strip():
            raise ValueError("query 不能为空")

        payload: Dict[str, Any] = {
            "query": query.strip(),
            "max_results": max_results,
            "language": language,
        }
        if domain:
            payload["domain"] = domain
        if tag:
            payload["tag"] = tag
        if content_types:
            payload["content_types"] = content_types
        if zone:
            payload["zone"] = zone
        if params:
            payload["params"] = params

        body = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = request.Request(
            SEARCH_ENDPOINT,
            data=body,
            headers=headers,
            method="POST",
        )

        try:
            with request.urlopen(req, timeout=self.timeout) as resp:
                text = resp.read().decode("utf-8")
                return json.loads(text)
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"AnySearch HTTP {exc.code}: {detail}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"AnySearch 请求失败: {exc.reason}") from exc


def format_results(data: Dict[str, Any]) -> str:
    results = data.get("data", {}).get("results", [])
    metadata = data.get("data", {}).get("metadata", {})
    lines = []

    if metadata:
        total = metadata.get("total_results", len(results))
        latency = metadata.get("search_time_ms", "-")
        request_id = metadata.get("request_id", "-")
        lines.append(f"结果数: {total} | 耗时: {latency} ms | request_id: {request_id}")
        lines.append("")

    for index, item in enumerate(results, start=1):
        title = item.get("title", "无标题")
        url = item.get("url", "")
        snippet = item.get("snippet", "").strip()
        lines.append(f"{index}. {title}")
        if url:
            lines.append(f"   链接: {url}")
        if snippet:
            lines.append(f"   摘要: {snippet}")
        lines.append("")

    return "\n".join(lines).strip() or "没有返回结果。"
