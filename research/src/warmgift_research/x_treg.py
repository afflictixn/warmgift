"""Stage 3b: X follows via treg (`tikhub.x.twitter-web-fetch-user-followings`, $0.001/page).

Version 0: follows only (up to 3 pages, ~200 accounts), no posts/reposts. Accounts with more
than `MEGA` followers (news outlets, celebrities) carry no niche signal and are dropped.
Raw pages are cached at `<cache_dir>/03-x-follows.json`.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

ENDPOINT = "tikhub.x.twitter-web-fetch-user-followings"
MEGA = 2_000_000
MAX_PAGES = 3


def _page(handle: str, cursor: str | None) -> dict:
    cmd = ["treg", "call", ENDPOINT, "--query", f"screen_name={handle}"]
    if cursor:
        cmd += ["--query", f"cursor={cursor}"]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=True).stdout
    raw = json.loads(out)
    return raw.get("body", raw)


def _accounts(page: dict) -> list[dict]:
    data = page.get("data") or {}
    rows = data.get("following") or data.get("users") or []
    out = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        handle = r.get("screen_name") or r.get("username")
        if not handle:
            continue
        out.append(
            {
                "handle": handle,
                "name": r.get("name") or "",
                "bio": (r.get("description") or "").replace("\n", " ")[:200],
                "followers": r.get("followers_count") or r.get("followers") or 0,
            }
        )
    return out


def follows(handle: str, cache_dir: Path) -> list[dict]:
    """Accounts `handle` follows, minus mega-accounts."""
    cache = cache_dir / "03-x-follows.json"
    if cache.exists():
        pages = json.loads(cache.read_text())
    else:
        pages, cursor = [], None
        for _ in range(MAX_PAGES):
            page = _page(handle, cursor)
            pages.append(page)
            data = page.get("data") or {}
            cursor = data.get("next_cursor")
            if not cursor or not data.get("more_users"):
                break
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(pages, indent=2, ensure_ascii=False))
    seen, out = set(), []
    for page in pages:
        for a in _accounts(page):
            if a["handle"] not in seen and a["followers"] <= MEGA:
                seen.add(a["handle"])
                out.append(a)
    return out
