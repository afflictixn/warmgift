"""The single shared contract between `research/` and `maker/`.

research writes an `InterestProfile` to `runs/<id>/profile.json`.
maker reads it and writes a `GiftArtifact` to `runs/<id>/gift/artifact.json`.

Neither side imports the other. Changes to this file go through `contracts/CHANGES.md`
and bump `SCHEMA_VERSION`.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

SCHEMA_VERSION = "1.0"

MAX_INTERESTS = 5
MAX_REFS_PER_INTEREST = 3


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Evidence(_Model):
    """One public observation that supports an interest."""

    source: Literal["linkedin", "uni_web", "x"]
    url: HttpUrl
    quote: str = Field(min_length=1, description="Short excerpt that supports the claim.")
    era: Literal["uni", "current"]
    observed_at: date | None = None
    identity_verified: bool = Field(
        description="True when name + school/handle + years matched the subject."
    )


class ReferenceImage(_Model):
    """A downloaded reference image the maker may show its CAD agent.

    research downloads the file; maker only ever reads `local_path`.
    """

    local_path: str = Field(
        description="Path relative to the directory holding profile.json, "
        "e.g. refs/<sha256>.png"
    )
    sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    image_url: HttpUrl = Field(description="Where the file was downloaded from.")
    page_url: HttpUrl = Field(description="Page it was found on, kept for attribution.")
    depicts: str = Field(min_length=1)
    motif: str | None = Field(
        default=None, description="Which entry of Interest.motifs this illustrates."
    )
    role: Literal["object", "pattern", "insignia", "scene"] = Field(
        description="object: model this shape; pattern: colours/stripes to emboss; "
        "insignia: crest or emblem (inspire, never trace); scene: mood only."
    )
    width: Annotated[int, Field(gt=0)]
    height: Annotated[int, Field(gt=0)]
    mime: Literal["image/png", "image/jpeg", "image/webp"]


Category = Literal[
    "sport",
    "outdoors",
    "craft",
    "music",
    "games",
    "collecting",
    "science_tech",
    "food_drink",
    "other",
]


class Interest(_Model):
    rank: Annotated[int, Field(ge=1, le=MAX_INTERESTS)]
    name: str = Field(min_length=1, examples=["Rowing"])
    niche_detail: str = Field(
        min_length=1, examples=["Rowed in college 2nd VIII, Durham, 2014-17"]
    )
    category: Category
    score: Annotated[float, Field(ge=0.0, le=1.0)]
    confidence: Literal["high", "medium", "low"]
    evidence: list[Evidence] = Field(min_length=1)
    motifs: list[str] = Field(
        default_factory=list,
        description="Physical things the maker can model, e.g. 'oar blade', 'racing shell'.",
    )
    reference_images: list[ReferenceImage] = Field(
        default_factory=list,
        max_length=MAX_REFS_PER_INTEREST,
        description="Best first. Optional.",
    )

    @model_validator(mode="after")
    def _motifs_resolve(self) -> Interest:
        known = set(self.motifs)
        for ref in self.reference_images:
            if ref.motif is not None and ref.motif not in known:
                raise ValueError(
                    f"reference image motif {ref.motif!r} is not in motifs {sorted(known)}"
                )
        return self


class Milestone(_Model):
    kind: Literal["work_anniversary", "graduation_anniversary"]
    org: str = Field(min_length=1)
    date: date
    years: Annotated[int, Field(ge=1)]


class Subject(_Model):
    display_name: str = Field(min_length=1)
    headline: str | None = None
    linkedin_url: HttpUrl


class InterestProfile(_Model):
    """research -> maker handoff."""

    schema_version: Literal["1.0"] = SCHEMA_VERSION
    run_id: str = Field(min_length=1)
    subject: Subject
    interests: list[Interest] = Field(min_length=1, max_length=MAX_INTERESTS)
    shortfall_reason: str | None = Field(
        default=None, description="Required when fewer than 5 interests were found."
    )
    milestones: list[Milestone] = Field(default_factory=list)
    generated_at: datetime

    @model_validator(mode="after")
    def _ranks_and_shortfall(self) -> InterestProfile:
        ranks = [i.rank for i in self.interests]
        expected = list(range(1, len(ranks) + 1))
        if ranks != expected:
            raise ValueError(f"interest ranks must be unique, sorted and 1..n; got {ranks}")
        if len(self.interests) < MAX_INTERESTS and not self.shortfall_reason:
            raise ValueError("shortfall_reason is required when fewer than 5 interests")
        return self


class GiftArtifact(_Model):
    """maker output, for the CLI/UI to display."""

    schema_version: Literal["1.0"] = SCHEMA_VERSION
    run_id: str = Field(min_length=1)
    interest_rank: Annotated[int, Field(ge=1, le=MAX_INTERESTS)] | None = Field(
        default=None, description="None when the gift is milestone-based."
    )
    concept: str = Field(
        min_length=1, description="One paragraph: what the object is and why it fits."
    )
    spec: dict = Field(description="Owned by maker; opaque to everyone else.")
    stl_path: str
    render_paths: list[str] = Field(default_factory=list)
    backend: Literal["computer_use", "openscad"]
    build_log_path: str


EXPORTED_MODELS: dict[str, type[BaseModel]] = {
    "interest_profile": InterestProfile,
    "gift_artifact": GiftArtifact,
}
