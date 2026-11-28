"""CLI entry point.

`warmgift-research <linkedin_url> [--x-handle H] --out runs/<id>/profile.json [--fixture NAME]`

Version 0 pipeline, every stage cached under `runs/<id>/research/`:
  1 LinkedIn (treg) -> 2 uni search (h/web-surfer-flash) -> 3 X follows (treg, if handle)
  -> 4 rank (one LLM call + code scoring) -> 5 reference images -> profile.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from warmgift_contracts.fixtures import copy_fixture, fixture_names


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="warmgift-research",
        description="LinkedIn URL -> InterestProfile (top 5 interests with evidence).",
    )
    p.add_argument("linkedin_url", help="Public LinkedIn profile URL")
    p.add_argument("--x-handle", help="Subject's X handle, if known")
    p.add_argument("--out", type=Path, required=True, help="Output path, runs/<id>/profile.json")
    p.add_argument("--skip-uni", action="store_true", help="Skip the web-surfer uni search")
    p.add_argument(
        "--fixture",
        choices=fixture_names(),
        help="Skip research; copy this contract fixture to --out (offline demo)",
    )
    return p


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def run(args: argparse.Namespace) -> int:
    from dotenv import load_dotenv

    from warmgift_research import images, linkedin_treg, rank, signals, uni_surfer, x_handle, x_treg

    load_dotenv()
    run_dir = args.out.parent
    cache = run_dir / "research"
    run_id = run_dir.name or "run"

    p = linkedin_treg.fetch_profile(args.linkedin_url, cache)
    log(f"[1] {p.display_name}: {len(p.education)} degrees, {len(p.roles)} roles")
    sigs = signals.from_linkedin(p)

    imgs: list[dict] = []
    if not args.skip_uni and p.education:
        recs = uni_surfer.search_all(p, cache)
        for r in recs:
            log(
                f"[2] {r['school']}: {r['status']} steps={r.get('steps')} "
                f"cost={r.get('cost_usd')} wall={r.get('wall_s')}s"
            )
        uni_sigs, imgs = signals.from_uni(recs)
        sigs += uni_sigs

    handle = x_handle.resolve_handle(p, args.x_handle)
    if handle:
        accts = x_treg.follows(handle, cache)
        log(f"[3] @{handle}: {len(accts)} non-mega follows")
        sigs += signals.from_x(handle, accts)
    else:
        log("[3] no X handle; skipped")

    (cache / "signals.json").write_text(
        json.dumps(signals.as_rows(sigs), indent=2, ensure_ascii=False)
    )
    cands = rank.propose(sigs, imgs, cache)
    ranked = rank.rank(cands, sigs)
    log(f"[4] {len(cands.interests)} candidates -> {len(ranked)} ranked")

    by_img = {i["id"]: i for i in imgs}
    interests = []
    for interest, picks in ranked:
        refs = []
        for pick in picks:
            src = by_img.get(pick.id)
            motif = pick.motif if pick.motif in interest.motifs else None
            if src and len(refs) < 3:
                ref = images.fetch_reference(
                    src["image_url"],
                    src["page_url"],
                    run_dir,
                    depicts=pick.depicts,
                    motif=motif,
                    role=pick.role,
                )
                if ref:
                    refs.append(ref)
        interests.append(interest.model_copy(update={"reference_images": refs}))
    log(f"[5] {sum(len(i.reference_images) for i in interests)} reference images saved")

    if not interests:
        log("no interest had verified evidence; nothing to write")
        return 1
    profile = rank.build_profile(run_id, p, interests, rank.milestones(p))
    args.out.write_text(profile.model_dump_json(indent=2))
    for i in profile.interests:
        log(f"  #{i.rank} {i.name} [{i.confidence}, {i.score}] {i.niche_detail}")
    log(f"wrote {args.out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    run_id = args.out.parent.name or "run"
    if args.fixture:
        profile = copy_fixture(args.fixture, args.out, run_id=run_id)
        print(f"wrote fixture {args.fixture!r} -> {args.out} ({len(profile.interests)} interests)")
        return 0
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
