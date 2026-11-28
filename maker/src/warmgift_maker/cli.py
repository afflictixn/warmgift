"""`warmgift-maker build <profile.json> [--ref-image PATH ...] --out runs/<id>/gift/`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from warmgift_maker.inputs import MAX_REFS_PER_REQUEST, load_inputs


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="warmgift-maker", description="InterestProfile -> 3D-printable gift."
    )
    sub = p.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="Design and build a gift from a profile.json")
    b.add_argument("profile", type=Path, help="Path to profile.json (contracts 1.0)")
    b.add_argument(
        "--ref-image",
        type=Path,
        action="append",
        default=[],
        help="Extra local reference image (repeatable)",
    )
    b.add_argument("--out", type=Path, required=True, help="Output dir, runs/<id>/gift/")
    b.add_argument(
        "--backend",
        choices=["computer_use", "openscad"],
        default="computer_use",
        help="CAD backend (openscad is the always-works fallback)",
    )
    b.add_argument("--dry-run", action="store_true", help="Validate inputs and stop")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    inputs = load_inputs(args.profile, args.ref_image)
    print(
        f"profile {inputs.profile.run_id}: {len(inputs.profile.interests)} interests, "
        f"{len(inputs.refs)} reference images (max {MAX_REFS_PER_REQUEST} per H request)"
    )
    if args.dry_run:
        return 0
    print("build is not implemented yet; use --dry-run", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
