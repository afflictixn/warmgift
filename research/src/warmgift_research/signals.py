"""Turn every source into one flat list of signals with ids the ranker can cite.

Internal to research; not part of the contract. Ids: `L*` LinkedIn, `U*` uni web, `X*` X.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from warmgift_research.linkedin_treg import LinkedInProfile, _year


@dataclass
class Signal:
    id: str
    source: str  # linkedin | uni_web | x
    era: str  # uni | current  (pre-uni school facts map to "uni"; see contracts/CHANGES.md)
    text: str
    url: str
    quote: str
    verified: bool
    year: int | None = None
    extra: str | None = None  # colours/emblem for uni findings


def from_linkedin(p: LinkedInProfile) -> list[Signal]:
    out: list[Signal] = []
    last_uni = max((e.end_year or 0 for e in p.education), default=0)

    for h in p.honors:
        y = _year(h)
        era = "uni" if y and y <= last_uni else "current"
        out.append(
            Signal(f"L{len(out)}", "linkedin", era, f"Award: {h}", p.linkedin_url, h, True, y)
        )
    for p_ in p.projects:
        out.append(
            Signal(
                f"L{len(out)}",
                "linkedin",
                "current",
                f"Project: {p_}",
                p.linkedin_url,
                p_[:200],
                True,
            )
        )
    for c in p.certifications:
        out.append(
            Signal(
                f"L{len(out)}",
                "linkedin",
                "current",
                f"Certification: {c}",
                p.linkedin_url,
                c,
                True,
            )
        )
    if p.skills:
        s = ", ".join(p.skills[:20])
        out.append(
            Signal(
                f"L{len(out)}", "linkedin", "current", f"Skills: {s}", p.linkedin_url, s[:200], True
            )
        )
    return out


def from_uni(records: list[dict]) -> tuple[list[Signal], list[dict]]:
    sigs: list[Signal] = []
    images: list[dict] = []
    for rec in records:
        ans = rec.get("answer") or {}
        for f in ans.get("findings", []):
            sigs.append(
                Signal(
                    f"U{len(sigs)}",
                    "uni_web",
                    "uni",
                    f"[{f['category']}] {f['claim']}",
                    f["url"],
                    f["quote"][:300],
                    bool(f["identity_verified"]),
                    f.get("year"),
                    f.get("colours_or_emblem"),
                )
            )
        for im in ans.get("images", []):
            images.append({"id": f"I{len(images)}", **im})
    return sigs, images


def from_x(handle: str, accounts: list[dict]) -> list[Signal]:
    return [
        Signal(
            f"X{i}",
            "x",
            "current",
            f"Follows @{a['handle']} ({a['name']}): {a['bio']}",
            f"https://x.com/{a['handle']}",
            f"@{handle} follows @{a['handle']}: {a['bio']}"[:300],
            True,
        )
        for i, a in enumerate(accounts)
    ]


def as_rows(signals: list[Signal]) -> list[dict]:
    return [asdict(s) for s in signals]
