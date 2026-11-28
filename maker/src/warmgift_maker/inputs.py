"""Load and check the maker's inputs. Implemented: both CLIs and tests rely on it.

Rules:
- Never fetch URLs. Reference images are read from `local_path` only, resolved against the
  directory holding profile.json.
- `--ref-image` files added by hand are treated like research-found refs (role "object").
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from warmgift_contracts import InterestProfile

MAX_REFS_PER_REQUEST = 2  # H allows 5 images/request; the CAD loop keeps 3 screenshots.


@dataclass
class RefFile:
    path: Path
    depicts: str
    role: str
    interest_rank: int | None  # None for manual --ref-image


@dataclass
class MakerInputs:
    profile: InterestProfile
    profile_dir: Path
    refs: list[RefFile]


def load_inputs(profile_path: Path, extra_refs: list[Path] | None = None) -> MakerInputs:
    profile = InterestProfile.model_validate(json.loads(profile_path.read_text()))
    base = profile_path.parent
    refs: list[RefFile] = []
    for interest in profile.interests:
        for ref in interest.reference_images:
            p = base / ref.local_path
            if not p.is_file():
                raise FileNotFoundError(f"reference image missing on disk: {p}")
            refs.append(RefFile(p, ref.depicts, ref.role, interest.rank))
    for p in extra_refs or []:
        if not p.is_file():
            raise FileNotFoundError(f"--ref-image not found: {p}")
        refs.append(RefFile(p, f"user-supplied reference {p.name}", "object", None))
    return MakerInputs(profile, base, refs)
