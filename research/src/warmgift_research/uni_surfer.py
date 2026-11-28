"""Stage 2: university digging with computer use (H Agents API, `h/web-surfer-flash`).

Version 0: one combined session per degree (max 2 degrees), run in parallel. One task covers
sports, societies, competition teams and volunteering, and asks for the club's colours, kit
or emblem (Test 1's niche idea: the maker gets a concrete pattern to model).

The agent must confirm identity (name + school + overlapping years) before marking a finding
verified. Unverified findings are kept but ranked lower.
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from warmgift_research.linkedin_treg import Education, LinkedInProfile

AGENT = "h/web-surfer-flash"
PROMPT_FILE = Path(__file__).resolve().parents[2] / "prompts" / "uni_search.md"


class UniFinding(BaseModel):
    claim: str
    category: Literal["sport", "society", "competition", "volunteering", "arts", "other"]
    url: str
    quote: str
    year: int | None = None
    identity_verified: bool
    identity_reason: str
    colours_or_emblem: str | None = None


class UniImage(BaseModel):
    image_url: str
    page_url: str
    depicts: str


class UniAnswer(BaseModel):
    findings: list[UniFinding]
    images: list[UniImage]
    searched: list[str]


def build_prompt(profile: LinkedInProfile, edu: Education) -> str:
    body = PROMPT_FILE.read_text().split("---", 2)[-1]  # drop front matter
    return body.format(
        name=profile.display_name,
        school=edu.school,
        degree=edu.degree,
        field=edu.field or "",
        start_year=edu.start_year or "?",
        end_year=edu.end_year or "?",
        context=profile.context_lines(),
    ).strip()


def search_degree(profile: LinkedInProfile, edu: Education, *, max_time_s: int = 600) -> dict:
    """Run one web-surfer session for one degree. Returns a JSON-able record with metrics."""
    from hai_agents import Client
    from hai_agents.polling import AnswerValidationError, SessionTimeoutError

    t0 = time.monotonic()
    rec: dict = {"school": edu.school, "degree": edu.degree, "agent": AGENT}
    try:
        result = Client().run_session(
            agent=AGENT,
            messages=build_prompt(profile, edu),
            answer_schema=UniAnswer,
            max_time_s=max_time_s,
            max_steps=80,
            timeout_seconds=max_time_s + 120,
        )
    except AnswerValidationError as e:
        return rec | {
            "status": "no_answer",
            "error": str(e)[:500],
            "raw": repr(e.raw)[:4000],
            "wall_s": time.monotonic() - t0,
        }
    except SessionTimeoutError as e:
        return rec | {"status": "timeout", "error": str(e)[:500], "wall_s": time.monotonic() - t0}
    except Exception as e:  # network, auth, rate limit
        return rec | {
            "status": "error",
            "error": f"{type(e).__name__}: {e}"[:500],
            "wall_s": time.monotonic() - t0,
        }

    metrics = getattr(result.final_changes, "metrics", None)
    answer = result.answer.model_dump() if isinstance(result.answer, UniAnswer) else None
    return rec | {
        "status": "completed" if answer else "no_answer",
        "answer": answer,
        "session_id": result.id,
        "steps": getattr(metrics, "steps", None),
        "cost_usd": getattr(metrics, "total_cost", None),
        "wall_s": round(time.monotonic() - t0, 1),
    }


def search_all(profile: LinkedInProfile, cache_dir: Path) -> list[dict]:
    """Run `search_degree` for up to 2 degrees in parallel; cache successes in `cache_dir`."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    edus = profile.education[:2]
    out: list[dict | None] = [None] * len(edus)
    todo = []
    for i, edu in enumerate(edus):
        f = cache_dir / f"02-uni-{i}.json"
        if f.exists():
            out[i] = json.loads(f.read_text())
        else:
            todo.append((i, edu, f))
    if todo:
        with ThreadPoolExecutor(max_workers=len(todo)) as pool:
            futs = {pool.submit(search_degree, profile, edu): (i, f) for i, edu, f in todo}
            for fut, (i, f) in futs.items():
                rec = fut.result()
                if rec.get("status") == "completed":
                    f.write_text(json.dumps(rec, indent=2, ensure_ascii=False))
                out[i] = rec
    return [r for r in out if r is not None]
