import json

import pytest
from warmgift_contracts import InterestProfile
from warmgift_research.cli import main


def test_help(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    assert "warmgift-research" in capsys.readouterr().out


def test_fixture_run_copies_profile_and_refs(tmp_path):
    out = tmp_path / "run-1" / "profile.json"
    assert (
        main(["https://www.linkedin.com/in/example", "--fixture", "rowing", "--out", str(out)]) == 0
    )
    profile = InterestProfile.model_validate(json.loads(out.read_text()))
    assert profile.run_id == "run-1"
    for i in profile.interests:
        for ref in i.reference_images:
            assert (out.parent / ref.local_path).is_file()


def test_help_lists_live_flags(capsys):
    with pytest.raises(SystemExit):
        main(["--help"])
    assert "--skip-uni" in capsys.readouterr().out
