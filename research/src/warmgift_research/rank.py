"""Stage 4: group signals into interests (LLM proposes) and score them (code decides).

One H Models API call (structured output) clusters signals into candidate interests, each
citing signal ids, with nicheness/giftability judgements, motifs and image picks. Code then:
- drops candidates with no verified signal (unverified evidence can support, never create),
- scores 0.30 evidence + 0.15 source diversity + 0.10 recency + 0.25 niche + 0.20 gift,
- keeps the top 5; fewer -> `shortfall_reason`.
"""

from __future__ import annotations

import json
import os
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from warmgift_contracts import (
    Evidence,
    Interest,
    InterestProfile,
    Milestone,
    Subject,
)
from warmgift_contracts.schema import Category

from warmgift_research.linkedin_treg import LinkedInProfile
from warmgift_research.signals import Signal

PROMPT_FILE = Path(__file__).resolve().parents[2] / "prompts" / "rank.md"
MODEL = os.environ.get("WARMGIFT_TEXT_MODEL", "holo4-35b-a3b")


class ImagePick(BaseModel):
    id: str
    role: Literal["object", "pattern", "insignia", "scene"]
    depicts: str
    motif: str | None = None


class Candidate(BaseModel):
    name: str
    niche_detail: str
    category: Category
    signal_ids: list[str]
    nicheness: float = Field(ge=0, le=1)
    giftability: float = Field(ge=0, le=1)
    motifs: list[str]
    images: list[ImagePick] = []


class Candidates(BaseModel):
    interests: list[Candidate]


def propose(signals: list[Signal], images: list[dict], cache_dir: Path) -> Candidates:
    """One LLM call -> candidate interests. Cached at `<cache_dir>/04-candidates.json`."""
    cache = cache_dir / "04-candidates.json"
    if cache.exists():
        return Candidates.model_validate_json(cache.read_text())
    from openai import OpenAI

    rows = [
        {
            "id": s.id,
            "source": s.source,
            "era": s.era,
            "verified": s.verified,
            "year": s.year,
            "text": s.text,
            "colours_or_emblem": s.extra,
        }
        for s in signals
    ]
    system = PROMPT_FILE.read_text().split("---", 2)[-1].strip()
    user = json.dumps({"signals": rows, "images": images}, ensure_ascii=False)
    client = OpenAI(
        base_url=os.environ.get("HAI_BASE_URL", "https://api.hcompany.ai/v1/"),
        api_key=os.environ["HAI_API_KEY"],
    )
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.2,
        extra_body={
            "structured_outputs": {"json": Candidates.model_json_schema()},
            "chat_template_kwargs": {"enable_thinking": False},
        },
    )
    out = Candidates.model_validate_json(resp.choices[0].message.content)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache.write_text(out.model_dump_json(indent=2))
    return out


def _score(c: Candidate, sigs: list[Signal]) -> tuple[float, str]:
    weight = sum(1.0 if s.verified else 0.4 for s in sigs)
    ev = min(weight / 3, 1.0)
    sources = {s.source for s in sigs if s.verified}
    eras = {s.era for s in sigs if s.verified}
    div = min((len(sources) - 1) / 2 + (0.25 if len(eras) == 2 else 0), 1.0) if sources else 0
    rec = 1.0 if "current" in eras else 0.7
    score = 0.30 * ev + 0.15 * div + 0.10 * rec + 0.25 * c.nicheness + 0.20 * c.giftability
    verified = [s for s in sigs if s.verified]
    if len(verified) >= 2 and len(sources) >= 2:
        conf = "high"
    elif len(verified) >= 2 or any(s.source != "x" for s in verified):
        conf = "medium"
    else:
        conf = "low"
    return round(score, 3), conf


def _evidence(s: Signal) -> Evidence:
    return Evidence(
        source=s.source,
        url=s.url,
        quote=s.quote or s.text,
        era=s.era,
        observed_at=date(s.year, 1, 1) if s.year else None,
        identity_verified=s.verified,
    )


def rank(cands: Candidates, signals: list[Signal]) -> list[tuple[Interest, list[ImagePick]]]:
    by_id = {s.id: s for s in signals}
    scored = []
    for c in cands.interests:
        sigs = [by_id[i] for i in dict.fromkeys(c.signal_ids) if i in by_id]
        if not any(s.verified for s in sigs):
            continue
        score, conf = _score(c, sigs)
        sigs.sort(key=lambda s: (not s.verified, s.source == "x"))
        scored.append((score, conf, c, sigs[:4]))
    scored.sort(key=lambda t: -t[0])
    out = []
    for rank_, (score, conf, c, sigs) in enumerate(scored[:5], 1):
        interest = Interest(
            rank=rank_,
            name=c.name,
            niche_detail=c.niche_detail,
            category=c.category,
            score=score,
            confidence=conf,
            evidence=[_evidence(s) for s in sigs],
            motifs=c.motifs[:4],
        )
        out.append((interest, c.images))
    return out


def milestones(p: LinkedInProfile, today: date | None = None) -> list[Milestone]:
    """Next work anniversary of each current role, next graduation anniversary."""
    today = today or date.today()
    out = []
    for r in p.roles:
        if r.end is None and r.start:
            nxt = r.start.replace(year=today.year)
            if nxt < today:
                nxt = nxt.replace(year=today.year + 1)
            if (years := nxt.year - r.start.year) >= 1:
                out.append(Milestone(kind="work_anniversary", org=r.company, date=nxt, years=years))
    for e in p.education:
        if not e.end_year:
            continue
        nxt = date(today.year, 6, 30)  # LinkedIn gives years only; assume end of June
        if nxt < today:
            nxt = nxt.replace(year=today.year + 1)
        if (years := nxt.year - e.end_year) >= 1:
            out.append(
                Milestone(kind="graduation_anniversary", org=e.school, date=nxt, years=years)
            )
    return out


def build_profile(
    run_id: str, p: LinkedInProfile, interests: list[Interest], ms: list[Milestone]
) -> InterestProfile:
    short = None
    if len(interests) < 5:
        short = f"only {len(interests)} interests had verified public evidence"
    return InterestProfile(
        run_id=run_id,
        subject=Subject(
            display_name=p.display_name, headline=p.headline, linkedin_url=p.linkedin_url
        ),
        interests=interests,
        shortfall_reason=short,
        milestones=ms,
        generated_at=datetime.now(UTC),
    )
