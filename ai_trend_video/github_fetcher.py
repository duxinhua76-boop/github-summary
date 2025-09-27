from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import List, Optional

import requests

from .config import GITHUB_API_BASE, DEFAULT_GITHUB_QUERY, GITHUB_TOKEN, REQUEST_TIMEOUT_SEC


@dataclass
class Repo:
    full_name: str
    html_url: str
    description: str | None
    stars: int
    language: str | None
    created_at: str
    pushed_at: str
    default_branch: str


def build_headers() -> dict:
    headers = {"Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return headers


def search_trending_ai(days: int = 2, limit: int = 5) -> List[Repo]:
    since = (dt.datetime.utcnow() - dt.timedelta(days=days)).date().isoformat()
    q = f"{DEFAULT_GITHUB_QUERY} language:Python pushed:>={since}"
    params = {
        "q": q,
        "sort": "stars",
        "order": "desc",
        "per_page": min(50, max(1, limit)),
    }
    url = f"{GITHUB_API_BASE}/search/repositories"
    resp = requests.get(url, headers=build_headers(), params=params, timeout=REQUEST_TIMEOUT_SEC)
    resp.raise_for_status()
    items = resp.json().get("items", [])
    repos: List[Repo] = []
    for it in items[:limit]:
        repos.append(
            Repo(
                full_name=it["full_name"],
                html_url=it["html_url"],
                description=it.get("description"),
                stars=it.get("stargazers_count", 0),
                language=it.get("language"),
                created_at=it.get("created_at", ""),
                pushed_at=it.get("pushed_at", ""),
                default_branch=it.get("default_branch", "main"),
            )
        )
    return repos


def fetch_readme(owner: str, repo: str, ref: Optional[str]) -> Optional[str]:
    branches = [ref] if ref else ["main", "master"]
    for br in branches:
        for name in ("README.md", "Readme.md", "readme.md"):
            url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/{name}"
            params = {"ref": br}
            resp = requests.get(url, headers=build_headers(), params=params, timeout=REQUEST_TIMEOUT_SEC)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("encoding") == "base64":
                    import base64

                    return base64.b64decode(data.get("content", "")).decode("utf-8", errors="ignore")
                if isinstance(data, dict) and "download_url" in data:
                    raw = requests.get(data["download_url"], timeout=REQUEST_TIMEOUT_SEC)
                    if raw.status_code == 200:
                        return raw.text
    return None

