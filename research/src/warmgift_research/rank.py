"""Stage 4: group evidence into interests and rank the top 5.

Score per interest (0..1), combining:
- evidence count (a single source caps confidence at "low"),
- source diversity (uni-era + current X is the strongest signal),
- recency (current beats 2014, but a 4-year uni sport still counts),
- nicheness ("rowed 2nd VIII at Durham" beats "likes football"),
- giftability (can it become a printable object?) -> also fills `motifs`.

Unverified-identity evidence is down-weighted. Fewer than 5 credible interests -> return what
there is and set `shortfall_reason`.
"""

from __future__ import annotations

from warmgift_contracts import Evidence, Interest, InterestProfile, Milestone, Subject


def rank_interests(evidence: list[Evidence]) -> list[Interest]:
    raise NotImplementedError("rank.rank_interests")


def build_profile(
    run_id: str, subject: Subject, interests: list[Interest], milestones: list[Milestone]
) -> InterestProfile:
    raise NotImplementedError("rank.build_profile")
