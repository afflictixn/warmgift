"""Stage 1: LinkedIn profile via treg (`linkedin.user.profile`, routed).

Job: given a LinkedIn URL, return the subject (name, headline), current and past roles with
start dates (-> work anniversaries as `Milestone`), and education entries: bachelor's and
master's with school, field and years. Those education entries drive `uni_surfer`.

API first. No logged-in LinkedIn automation: account-ban risk.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass
class Education:
    school: str
    degree: str  # "BSc", "MSc", ...
    field: str | None
    start_year: int | None
    end_year: int | None


@dataclass
class Role:
    company: str
    title: str
    start: date | None
    end: date | None


@dataclass
class LinkedInProfile:
    display_name: str
    headline: str | None
    linkedin_url: str
    roles: list[Role] = field(default_factory=list)
    education: list[Education] = field(default_factory=list)
    links: list[str] = field(default_factory=list)  # contact-info/website links, for x_handle


def fetch_profile(linkedin_url: str) -> LinkedInProfile:
    """Fetch and normalise a public LinkedIn profile through treg."""
    raise NotImplementedError("linkedin_treg.fetch_profile")
