"""Stage 3a: find the subject's X handle.

Version 0: explicit `--x-handle`, else an x.com / twitter.com link on the LinkedIn profile,
else None. No search yet: a wrong handle poisons every downstream signal.
"""

from __future__ import annotations

import re

from warmgift_research.linkedin_treg import LinkedInProfile

_LINK = re.compile(r"(?:twitter|x)\.com/(?!home|intent|share)([A-Za-z0-9_]{1,15})", re.I)


def resolve_handle(profile: LinkedInProfile, explicit: str | None = None) -> str | None:
    if explicit:
        return explicit.lstrip("@")
    for link in profile.links:
        m = _LINK.search(link)
        if m:
            return m.group(1)
    return None
