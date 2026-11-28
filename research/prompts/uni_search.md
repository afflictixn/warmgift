---
date: 2026-11-28
status: draft
---

# uni_search prompt (h/web-surfer-flash)

Placeholders: {name}, {school}, {degree}, {field}, {start_year}, {end_year}.

Find public pages showing what {name} did outside lectures at {school} while studying
{degree} {field} ({start_year}-{end_year}): sports teams and crews, societies and their
committees, clubs, student newspaper mentions, hackathons, competitions.

Before reporting a page, confirm it is the same person: the name matches and the page is
from {school} within {start_year}-{end_year}. Mark anything you cannot confirm as unverified.

Also note up to 3 image URLs that show the activity's equipment, kit colours or emblem.

Answer with JSON only:
{"findings": [{"claim": str, "url": str, "quote": str, "observed_at": "YYYY-MM-DD"|null,
  "identity_verified": bool}], "images": [{"image_url": str, "page_url": str, "depicts": str}]}
