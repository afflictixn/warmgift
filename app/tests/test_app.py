import pytest
from warmgift_app.cli import main


def test_help(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["run", "--help"])
    assert exc.value.code == 0
    assert "--fixture" in capsys.readouterr().out


def test_fixture_end_to_end_dry_run(tmp_path):
    rc = main(
        [
            "run",
            "https://www.linkedin.com/in/example",
            "--fixture",
            "rowing",
            "--runs-dir",
            str(tmp_path),
            "--run-id",
            "t1",
            "--maker-dry-run",
        ]
    )
    assert rc == 0
    assert (tmp_path / "t1" / "profile.json").is_file()
