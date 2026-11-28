"""Stage 2: university digging with computer use (H Agents API, `h/web-surfer-flash`).

Job: one cloud-browser session per degree (bachelor's, master's), run in parallel. Each is
asked to find the subject's sports teams, societies, clubs, student press and hackathons at
that school in those years: athletics rosters, society/committee pages, student newspapers,
alumni pages.

Rules for the agent prompt (`prompts/uni_search.md`):
- Return JSON only: a list of {claim, url, quote, observed_at}.
- Confirm identity (name + school + overlapping years) before reporting. Anything that fails
  is returned with identity_verified=false and ranks lower.
- Public pages only; no logins.

Also collect candidate reference image URLs (crests, kit, equipment) for `images.py`.
"""

from __future__ import annotations

from warmgift_contracts import Evidence

from warmgift_research.linkedin_treg import Education, LinkedInProfile


def search_degree(profile: LinkedInProfile, edu: Education) -> list[Evidence]:
    """Run one web-surfer session for one degree and return verified-or-flagged evidence."""
    raise NotImplementedError("uni_surfer.search_degree")


def search_all(profile: LinkedInProfile) -> list[Evidence]:
    """Run `search_degree` for every bachelor's/master's entry in parallel."""
    raise NotImplementedError("uni_surfer.search_all")
