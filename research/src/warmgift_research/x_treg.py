"""Stage 3b: X signals via treg.

Job: who the subject follows (`x.user.following`, tikhub ~$0.001/call) and their recent
posts/reposts/likes, turned into `Evidence(source="x", era="current")`. Fall back to a
web-surfer session when an endpoint needs a key we do not have.
"""

from __future__ import annotations

from warmgift_contracts import Evidence


def collect(handle: str) -> list[Evidence]:
    raise NotImplementedError("x_treg.collect")
