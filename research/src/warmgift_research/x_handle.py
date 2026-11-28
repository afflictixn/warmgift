"""Stage 3a: find the subject's X handle.

Order: explicit `--x-handle` > links on the LinkedIn profile > bio links on their sites >
web search (name + company/school). Return None rather than guess: a wrong handle poisons
every downstream signal.
"""

from __future__ import annotations

from warmgift_research.linkedin_treg import LinkedInProfile


def resolve_handle(profile: LinkedInProfile, explicit: str | None = None) -> str | None:
    raise NotImplementedError("x_handle.resolve_handle")
