"""CLI entry point.

`warmgift-research <linkedin_url> [--x-handle H] --out runs/<id>/profile.json [--fixture NAME]`
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from warmgift_contracts.fixtures import copy_fixture, fixture_names


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="warmgift-research",
        description="LinkedIn URL -> InterestProfile (top 5 interests with evidence).",
    )
    p.add_argument("linkedin_url", help="Public LinkedIn profile URL")
    p.add_argument("--x-handle", help="Subject's X handle, if known (skips handle search)")
    p.add_argument("--out", type=Path, required=True, help="Output path, runs/<id>/profile.json")
    p.add_argument(
        "--fixture",
        choices=fixture_names(),
        help="Skip research; copy this contract fixture to --out (offline demo)",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    run_id = args.out.parent.name or "run"
    if args.fixture:
        profile = copy_fixture(args.fixture, args.out, run_id=run_id)
        print(f"wrote fixture {args.fixture!r} -> {args.out} ({len(profile.interests)} interests)")
        return 0
    print("live research is not implemented yet; use --fixture", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
