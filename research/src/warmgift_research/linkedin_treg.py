"""Stage 1: LinkedIn profile via treg.

Calls `anyapi.linkedin.user.profile.full` (~$0.003, experience + education + honors +
projects) through the logged-in `treg` CLI, so no API key lives in this repo. The raw answer
is cached at `<cache_dir>/01-linkedin.json`; reruns read the cache.

No logged-in LinkedIn automation: account-ban risk.
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ENDPOINT = "anyapi.linkedin.user.profile.full"
MONTHS = {
    m: i
    for i, m in enumerate(
        ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1
    )
}


@dataclass
class Education:
    school: str
    degree: str
    field: str | None
    start_year: int | None
    end_year: int | None


@dataclass
class Role:
    company: str
    title: str
    start: date | None
    end: date | None  # None = present
    location: str | None = None
    description: str | None = None


@dataclass
class LinkedInProfile:
    display_name: str
    headline: str | None
    linkedin_url: str
    location: str | None = None
    roles: list[Role] = field(default_factory=list)
    education: list[Education] = field(default_factory=list)
    honors: list[str] = field(default_factory=list)
    projects: list[str] = field(default_factory=list)
    certifications: list[str] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)
    links: list[str] = field(default_factory=list)

    def context_lines(self) -> str:
        """Short fact list given to search agents to help them confirm identity."""
        lines = [f"- Headline: {self.headline}"] if self.headline else []
        if self.location:
            lines.append(f"- Lives in: {self.location}")
        lines += [
            f"- Role: {r.title} at {r.company}" + (f" ({r.location})" if r.location else "")
            for r in self.roles[:4]
        ]
        lines += [f"- Award: {h}" for h in self.honors]
        lines += [f"- Project: {p}" for p in self.projects]
        lines += [f"- Certification: {c}" for c in self.certifications]
        return "\n".join(lines) or "- (none)"


def _year(s: str | None) -> int | None:
    m = re.search(r"(19|20)\d{2}", s or "")
    return int(m.group()) if m else None


def _date(s: str | None) -> date | None:
    if not s or s.lower() == "present":
        return None
    y = _year(s)
    if not y:
        return None
    mon = MONTHS.get(s.strip()[:3].lower(), 1)
    return date(y, mon, 1)


def _call_treg(url: str) -> dict:
    out = subprocess.run(
        ["treg", "call", ENDPOINT, "--data", json.dumps({"url": url})],
        capture_output=True,
        text=True,
        timeout=120,
        check=True,
    ).stdout
    return json.loads(out)


def _data(raw: dict) -> dict:
    """Find the profile object whatever envelope the CLI wraps it in."""
    for path in (("body", "output", "data"), ("output", "data"), ("data",)):
        cur = raw
        for k in path:
            cur = cur.get(k) if isinstance(cur, dict) else None
        if isinstance(cur, dict):
            return cur
    raise ValueError("no profile data in treg answer")


def parse(d: dict, linkedin_url: str) -> LinkedInProfile:
    name = " ".join(x for x in (d.get("firstName"), d.get("lastName")) if x) or d.get(
        "fullName", ""
    )
    return LinkedInProfile(
        display_name=name,
        headline=d.get("headline"),
        linkedin_url=d.get("url") or linkedin_url,
        location=d.get("location"),
        roles=[
            Role(
                company=e.get("companyName", ""),
                title=e.get("position", ""),
                start=_date(e.get("startDate")),
                end=_date(e.get("endDate")),
                location=e.get("location"),
                description=e.get("description") or None,
            )
            for e in d.get("experience") or []
        ],
        education=[
            Education(
                school=e.get("school", ""),
                degree=e.get("degree") or "",
                field=e.get("fieldOfStudy") or None,
                start_year=_year(e.get("startDate")),
                end_year=_year(e.get("endDate")),
            )
            for e in d.get("education") or []
            if e.get("school")
        ],
        honors=[
            " ".join(x for x in (h.get("title"), h.get("issuedAt") and f"({h['issuedAt']})") if x)
            for h in d.get("honorsAndAwards") or []
        ],
        projects=[
            f"{p.get('title')}: {(p.get('description') or '').strip()}"
            for p in d.get("projects") or []
        ],
        certifications=[
            c.get("name") or c.get("title") or "" for c in d.get("certifications") or []
        ],
        skills=[s.get("name") for s in d.get("skills") or [] if s.get("name")],
    )


def fetch_profile(linkedin_url: str, cache_dir: Path) -> LinkedInProfile:
    """Fetch (or read cached) public LinkedIn profile and normalise it."""
    cache = cache_dir / "01-linkedin.json"
    if cache.exists():
        raw = json.loads(cache.read_text())
    else:
        raw = _call_treg(linkedin_url)
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(raw, indent=2, ensure_ascii=False))
    return parse(_data(raw), linkedin_url)
