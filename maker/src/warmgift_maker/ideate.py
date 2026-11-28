"""Pick what to make.

Job: choose one interest from the top 5 (or a milestone, e.g. a 10-year work anniversary)
and write a one-paragraph concept: the object and why it fits this person. Prefer high
confidence + concrete `motifs` + something buildable by the CAD backend in ~30 actions.
Handle the hard fixtures: sparse (2 low-confidence interests) and milestone-only.

Reference images inform the concept; they are not copied. No traced logos or crests.
"""

from __future__ import annotations

from dataclasses import dataclass

from warmgift_maker.inputs import MakerInputs


@dataclass
class Concept:
    interest_rank: int | None  # None -> milestone-based
    title: str
    paragraph: str
    motifs: list[str]


def choose_concept(inputs: MakerInputs) -> Concept:
    raise NotImplementedError("ideate.choose_concept")
