"""`warmgift run <linkedin_url>`: research -> runs/<id>/profile.json -> maker -> runs/<id>/gift/.

Thin on purpose: it shells out to the two CLIs so the only coupling is the profile file.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="warmgift", description="LinkedIn URL -> 3D-printed gift.")
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="Run research then maker")
    r.add_argument("linkedin_url")
    r.add_argument("--x-handle")
    r.add_argument("--fixture", help="Use a contract fixture instead of live research")
    r.add_argument("--run-id", help="Defaults to a UTC timestamp")
    r.add_argument("--runs-dir", type=Path, default=Path("runs"))
    r.add_argument("--backend", choices=["computer_use", "openscad"], default="computer_use")
    r.add_argument("--ref-image", type=Path, action="append", default=[])
    r.add_argument("--maker-dry-run", action="store_true", help="Validate maker inputs only")
    return p


def _call(module: str, args: list[str]) -> int:
    return subprocess.call([sys.executable, "-m", module, *args])


def main(argv: list[str] | None = None) -> int:
    a = build_parser().parse_args(argv)
    run_id = a.run_id or datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    run_dir = a.runs_dir / run_id
    profile = run_dir / "profile.json"

    research = [a.linkedin_url, "--out", str(profile)]
    if a.x_handle:
        research += ["--x-handle", a.x_handle]
    if a.fixture:
        research += ["--fixture", a.fixture]
    if (rc := _call("warmgift_research.cli", research)) != 0:
        return rc

    maker = ["build", str(profile), "--out", str(run_dir / "gift"), "--backend", a.backend]
    for ref in a.ref_image:
        maker += ["--ref-image", str(ref)]
    if a.maker_dry_run:
        maker.append("--dry-run")
    return _call("warmgift_maker.cli", maker)


if __name__ == "__main__":
    raise SystemExit(main())
