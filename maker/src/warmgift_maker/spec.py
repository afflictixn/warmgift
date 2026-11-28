"""Turn a Concept into a buildable spec (stored opaque in GiftArtifact.spec).

Job: a small, explicit description the CAD backend can execute: overall size in mm (fits a
typical printer bed, e.g. <= 150 mm), primitive parts with positions, embossed/engraved text,
wall thickness >= 2 mm, flat base for printing. Same spec feeds both backends.
"""

from __future__ import annotations

from warmgift_maker.ideate import Concept


def build_spec(concept: Concept) -> dict:
    raise NotImplementedError("spec.build_spec")
