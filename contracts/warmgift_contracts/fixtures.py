"""Access to contract fixtures, for `--fixture` runs and tests."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from warmgift_contracts.schema import InterestProfile

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"


def fixture_names() -> list[str]:
    return sorted(
        p.name.removeprefix("profile.").removesuffix(".json")
        for p in FIXTURES_DIR.glob("profile.*.json")
    )


def fixture_path(name: str) -> Path:
    path = FIXTURES_DIR / f"profile.{name}.json"
    if not path.is_file():
        raise FileNotFoundError(f"unknown fixture {name!r}; have {fixture_names()}")
    return path


def copy_fixture(name: str, out: Path, run_id: str | None = None) -> InterestProfile:
    """Copy fixture `name` to `out` (a profile.json path) along with its reference images."""
    profile = InterestProfile.model_validate(json.loads(fixture_path(name).read_text()))
    if run_id:
        profile = profile.model_copy(update={"run_id": run_id})
    out.parent.mkdir(parents=True, exist_ok=True)
    for interest in profile.interests:
        for ref in interest.reference_images:
            dest = out.parent / ref.local_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(FIXTURES_DIR / ref.local_path, dest)
    out.write_text(profile.model_dump_json(indent=2) + "\n")
    return profile
