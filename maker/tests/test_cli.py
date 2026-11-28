import pytest
from warmgift_contracts.fixtures import copy_fixture, fixture_names
from warmgift_maker.cli import main
from warmgift_maker.inputs import load_inputs


def test_help(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["build", "--help"])
    assert exc.value.code == 0
    assert "--ref-image" in capsys.readouterr().out


@pytest.mark.parametrize("name", fixture_names())
def test_loads_every_fixture(tmp_path, name):
    out = tmp_path / name / "profile.json"
    copy_fixture(name, out)
    inputs = load_inputs(out)
    assert inputs.profile.interests


def test_dry_run_with_manual_ref(tmp_path):
    out = tmp_path / "r" / "profile.json"
    copy_fixture("sparse", out)
    img = tmp_path / "mine.png"
    img.write_bytes(b"\x89PNG\r\n")
    assert (
        main(
            [
                "build",
                str(out),
                "--ref-image",
                str(img),
                "--out",
                str(tmp_path / "gift"),
                "--dry-run",
            ]
        )
        == 0
    )
    assert len(load_inputs(out, [img]).refs) == 1


def test_missing_manual_ref_fails(tmp_path):
    out = tmp_path / "r" / "profile.json"
    copy_fixture("sparse", out)
    with pytest.raises(FileNotFoundError):
        load_inputs(out, [tmp_path / "nope.png"])
