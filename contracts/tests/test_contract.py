import copy
import hashlib
import json
from pathlib import Path

import pytest
from PIL import Image
from pydantic import ValidationError
from warmgift_contracts import InterestProfile
from warmgift_contracts.export import SCHEMA_DIR, render

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
PROFILES = sorted(FIXTURES.glob("profile.*.json"))


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def test_fixtures_exist():
    names = {p.name for p in PROFILES}
    assert names == {
        "profile.rowing.json",
        "profile.climbing.json",
        "profile.sparse.json",
        "profile.milestone-only.json",
    }


@pytest.mark.parametrize("path", PROFILES, ids=lambda p: p.name)
def test_fixture_validates(path):
    InterestProfile.model_validate(load(path))


@pytest.mark.parametrize("path", PROFILES, ids=lambda p: p.name)
def test_fixture_refs_match_files(path):
    profile = InterestProfile.model_validate(load(path))
    for interest in profile.interests:
        for ref in interest.reference_images:
            f = path.parent / ref.local_path
            assert f.is_file(), f
            assert hashlib.sha256(f.read_bytes()).hexdigest() == ref.sha256
            with Image.open(f) as img:
                assert (img.width, img.height) == (ref.width, ref.height)


def test_rowing_uses_refs_and_sparse_has_none():
    rowing = InterestProfile.model_validate(load(FIXTURES / "profile.rowing.json"))
    sparse = InterestProfile.model_validate(load(FIXTURES / "profile.sparse.json"))
    assert any(i.reference_images for i in rowing.interests)
    assert not any(i.reference_images for i in sparse.interests)
    assert len(rowing.interests) == 5 and len(sparse.interests) == 2


def test_schema_export_in_sync():
    for filename, text in render().items():
        on_disk = SCHEMA_DIR / filename
        assert on_disk.is_file(), f"run `just schema` ({filename} missing)"
        assert on_disk.read_text() == text, f"run `just schema` ({filename} stale)"


@pytest.fixture
def rowing() -> dict:
    return load(FIXTURES / "profile.rowing.json")


def test_rejects_unsorted_ranks(rowing):
    bad = copy.deepcopy(rowing)
    bad["interests"][0]["rank"], bad["interests"][1]["rank"] = 2, 1
    with pytest.raises(ValidationError, match="ranks"):
        InterestProfile.model_validate(bad)


def test_rejects_duplicate_ranks(rowing):
    bad = copy.deepcopy(rowing)
    bad["interests"][1]["rank"] = 1
    with pytest.raises(ValidationError, match="ranks"):
        InterestProfile.model_validate(bad)


def test_rejects_unknown_motif(rowing):
    bad = copy.deepcopy(rowing)
    bad["interests"][0]["reference_images"][0]["motif"] = "spaceship"
    with pytest.raises(ValidationError, match="motif"):
        InterestProfile.model_validate(bad)


def test_requires_shortfall_reason_when_fewer_than_five(rowing):
    bad = copy.deepcopy(rowing)
    bad["interests"] = bad["interests"][:3]
    with pytest.raises(ValidationError, match="shortfall_reason"):
        InterestProfile.model_validate(bad)


def test_rejects_more_than_three_refs(rowing):
    bad = copy.deepcopy(rowing)
    refs = bad["interests"][0]["reference_images"]
    bad["interests"][0]["reference_images"] = refs + refs
    with pytest.raises(ValidationError):
        InterestProfile.model_validate(bad)
