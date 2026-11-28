"""Regenerate contract fixtures: `uv run python contracts/fixtures/make_fixtures.py`.

Reference images are drawn here with Pillow so their licensing is clean. All people are
fictional and every URL is on example.com / example.org.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REFS = HERE / "refs"
NAVY, WHITE, ORANGE, GREY = (20, 33, 77), (245, 245, 240), (230, 120, 30), (90, 90, 95)


def _save(img: Image.Image, stem: str) -> dict:
    REFS.mkdir(exist_ok=True)
    for old in REFS.glob(f"*-{stem}.png"):
        old.unlink()
    tmp = REFS / f"{stem}.tmp.png"
    img.save(tmp, format="PNG", optimize=True)
    digest = hashlib.sha256(tmp.read_bytes()).hexdigest()
    final = REFS / f"{digest[:12]}-{stem}.png"
    tmp.rename(final)
    return {
        "local_path": f"refs/{final.name}",
        "sha256": digest,
        "width": img.width,
        "height": img.height,
        "mime": "image/png",
    }


def oar_blade() -> dict:
    img = Image.new("RGB", (320, 160), WHITE)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 72, 170, 88], fill=GREY)  # loom
    d.polygon([(160, 40), (310, 30), (315, 130), (160, 120)], fill=NAVY)  # spoon blade
    d.polygon([(215, 36), (240, 34), (242, 126), (217, 124)], fill=WHITE)  # stripe
    return _save(img, "oar-blade")


def climbing_hold() -> dict:
    img = Image.new("RGB", (240, 240), WHITE)
    d = ImageDraw.Draw(img)
    d.polygon(
        [(40, 150), (70, 70), (130, 40), (195, 75), (205, 150), (150, 200), (80, 195)],
        fill=ORANGE,
    )
    d.ellipse([105, 105, 135, 135], fill=WHITE)  # bolt hole
    d.ellipse([112, 112, 128, 128], fill=GREY)
    return _save(img, "climbing-hold")


def stripe_pattern() -> dict:
    img = Image.new("RGB", (200, 200), NAVY)
    d = ImageDraw.Draw(img)
    for x in range(0, 200, 50):
        d.rectangle([x + 20, 0, x + 35, 200], fill=WHITE)
    return _save(img, "stripes")


def ev(source, url, quote, era, observed_at=None, verified=True):
    return {
        "source": source,
        "url": url,
        "quote": quote,
        "era": era,
        "observed_at": observed_at,
        "identity_verified": verified,
    }


def interest(rank, name, detail, category, score, conf, evidence, motifs, refs=()):
    return {
        "rank": rank,
        "name": name,
        "niche_detail": detail,
        "category": category,
        "score": score,
        "confidence": conf,
        "evidence": evidence,
        "motifs": motifs,
        "reference_images": list(refs),
    }


def ref(meta, page, depicts, motif, role):
    return {
        **{k: meta[k] for k in ("local_path", "sha256")},
        "image_url": f"https://images.example.com/{meta['local_path'].split('/')[-1]}",
        "page_url": page,
        "depicts": depicts,
        "motif": motif,
        "role": role,
        **{k: meta[k] for k in ("width", "height", "mime")},
    }


def subject(name, headline, slug):
    return {
        "display_name": name,
        "headline": headline,
        "linkedin_url": f"https://www.linkedin.com/in/{slug}",
    }


def profiles(oar, hold, stripes) -> dict[str, dict]:
    gen = "2026-11-28T12:00:00Z"
    rowing = {
        "schema_version": "1.0",
        "run_id": "fixture-rowing",
        "subject": subject("Alex Marlowe", "Staff Engineer at Examplecorp", "alex-marlowe-ex"),
        "interests": [
            interest(
                1,
                "Rowing",
                "Rowed in the college 2nd VIII at Example University, 2014-17",
                "sport",
                0.91,
                "high",
                [
                    ev(
                        "uni_web",
                        "https://boatclub.example.edu/crews/2016",
                        "2nd VIII: ... 5 seat A. Marlowe ...",
                        "uni",
                        "2016-03-01",
                    ),
                    ev(
                        "x",
                        "https://x.example.com/alexm/status/1",
                        "Reposted: Head of the River results thread",
                        "current",
                        "2026-10-02",
                    ),
                ],
                ["oar blade", "racing shell", "blade stripes"],
                [
                    ref(
                        oar,
                        "https://boatclub.example.edu/about",
                        "Club oar blade, navy with a single white stripe",
                        "oar blade",
                        "object",
                    ),
                    ref(
                        stripes,
                        "https://boatclub.example.edu/kit",
                        "Club stripe colours, navy and white",
                        "blade stripes",
                        "pattern",
                    ),
                ],
            ),
            interest(
                2,
                "Mechanical keyboards",
                "Follows 14 keyboard builders; posts about lubing switches",
                "science_tech",
                0.74,
                "medium",
                [
                    ev(
                        "x",
                        "https://x.example.com/alexm/status/2",
                        "finally lubed the tactiles, worth it",
                        "current",
                        "2026-09-14",
                    )
                ],
                ["keycap", "switch"],
            ),
            interest(
                3,
                "Sourdough baking",
                "Posts loaf crumb shots most weekends",
                "food_drink",
                0.62,
                "medium",
                [
                    ev(
                        "x",
                        "https://x.example.com/alexm/status/3",
                        "day 3 of the new starter",
                        "current",
                        "2026-08-30",
                    )
                ],
                ["bread lame", "proofing basket"],
            ),
            interest(
                4,
                "Chess",
                "Member of Example University chess society 2014-15",
                "games",
                0.48,
                "low",
                [
                    ev(
                        "uni_web",
                        "https://chess.example.edu/members-2014",
                        "Freshers: ... Alex Marlowe ...",
                        "uni",
                        "2014-10-10",
                    )
                ],
                ["knight piece"],
            ),
            interest(
                5,
                "Trail running",
                "Shares parkrun-style weekend results",
                "outdoors",
                0.41,
                "low",
                [
                    ev(
                        "x",
                        "https://x.example.com/alexm/status/5",
                        "PB on the hill loop this morning",
                        "current",
                        "2026-07-19",
                    )
                ],
                ["trail shoe", "contour map"],
            ),
        ],
        "shortfall_reason": None,
        "milestones": [
            {"kind": "work_anniversary", "org": "Examplecorp", "date": "2027-01-15", "years": 5}
        ],
        "generated_at": gen,
    }
    climbing = {
        "schema_version": "1.0",
        "run_id": "fixture-climbing",
        "subject": subject("Priya Okafor", "ML Researcher at Sample Labs", "priya-okafor-ex"),
        "interests": [
            interest(
                1,
                "Bouldering",
                "Ran the uni climbing society's bouldering league, 2018-19",
                "sport",
                0.88,
                "high",
                [
                    ev(
                        "uni_web",
                        "https://climbing.example.edu/committee",
                        "Bouldering League Officer: Priya Okafor",
                        "uni",
                        "2018-09-20",
                    ),
                    ev(
                        "x",
                        "https://x.example.com/priyao/status/11",
                        "V5 finally went down",
                        "current",
                        "2026-11-01",
                    ),
                ],
                ["climbing hold", "chalk bag"],
                [
                    ref(
                        hold,
                        "https://climbing.example.edu/gallery",
                        "A single orange sloper hold",
                        "climbing hold",
                        "object",
                    )
                ],
            ),
            interest(
                2,
                "Film photography",
                "Shoots 35mm, follows darkroom accounts",
                "craft",
                0.7,
                "medium",
                [
                    ev(
                        "x",
                        "https://x.example.com/priyao/status/12",
                        "first roll of Portra back from the lab",
                        "current",
                        "2026-06-05",
                    )
                ],
                ["film canister", "rangefinder camera"],
            ),
            interest(
                3,
                "Go (board game)",
                "Example University Go club, 2017-19",
                "games",
                0.6,
                "medium",
                [
                    ev(
                        "uni_web",
                        "https://go.example.edu/results",
                        "Okafor P. (3k) beat ...",
                        "uni",
                        "2018-02-11",
                    )
                ],
                ["go stone", "goban"],
            ),
            interest(
                4,
                "Houseplants",
                "Posts about propagating pothos",
                "other",
                0.44,
                "low",
                [
                    ev(
                        "x",
                        "https://x.example.com/priyao/status/14",
                        "propagation station update",
                        "current",
                        "2026-05-22",
                    )
                ],
                ["plant pot", "leaf"],
            ),
            interest(
                5,
                "Jazz piano",
                "Played in the uni jazz society big band, 2017",
                "music",
                0.39,
                "low",
                [
                    ev(
                        "uni_web",
                        "https://jazz.example.edu/2017-concert",
                        "Piano: P. Okafor",
                        "uni",
                        "2017-05-30",
                    )
                ],
                ["piano keys"],
            ),
        ],
        "shortfall_reason": None,
        "milestones": [],
        "generated_at": gen,
    }
    sparse = {
        "schema_version": "1.0",
        "run_id": "fixture-sparse",
        "subject": subject("Sam Ellery", "Product Manager", "sam-ellery-ex"),
        "interests": [
            interest(
                1,
                "Cycling",
                "Follows several cycling clubs on X",
                "sport",
                0.35,
                "low",
                [
                    ev(
                        "x",
                        "https://x.example.com/samellery/following",
                        "follows @exampleCC, @gravelexample",
                        "current",
                        None,
                    )
                ],
                ["bike chainring"],
            ),
            interest(
                2,
                "Board games",
                "Possible member of a uni board-game society (unverified)",
                "games",
                0.22,
                "low",
                [
                    ev(
                        "uni_web",
                        "https://boardgames.example.edu/2015",
                        "S. Ellery",
                        "uni",
                        "2015-01-01",
                        verified=False,
                    )
                ],
                ["meeple"],
            ),
        ],
        "shortfall_reason": "No public X posts; one university match could not be verified.",
        "milestones": [],
        "generated_at": gen,
    }
    milestone_only = {
        "schema_version": "1.0",
        "run_id": "fixture-milestone-only",
        "subject": subject("Jordan Reyes", "Head of Sales at Demo GmbH", "jordan-reyes-ex"),
        "interests": [
            interest(
                1,
                "Coffee",
                "Liked a few posts about espresso",
                "food_drink",
                0.18,
                "low",
                [
                    ev(
                        "x",
                        "https://x.example.com/jreyes/likes",
                        "liked: dialing in a new grinder",
                        "current",
                        "2026-10-10",
                    )
                ],
                ["espresso cup"],
            ),
        ],
        "shortfall_reason": "Private X account and no university activity found.",
        "milestones": [
            {"kind": "work_anniversary", "org": "Demo GmbH", "date": "2026-12-03", "years": 10}
        ],
        "generated_at": gen,
    }
    return {
        "profile.rowing.json": rowing,
        "profile.climbing.json": climbing,
        "profile.sparse.json": sparse,
        "profile.milestone-only.json": milestone_only,
    }


def main() -> None:
    oar, hold, stripes = oar_blade(), climbing_hold(), stripe_pattern()
    for name, data in profiles(oar, hold, stripes).items():
        (HERE / name).write_text(json.dumps(data, indent=2) + "\n")
        print(f"wrote {name}")


if __name__ == "__main__":
    main()
