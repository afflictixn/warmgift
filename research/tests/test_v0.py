"""Offline tests for the v0 pipeline pieces (no network)."""

from datetime import date

from warmgift_research import rank, signals, x_handle
from warmgift_research.linkedin_treg import parse

RAW = {
    "firstName": "Ada",
    "lastName": "Example",
    "headline": "SWE",
    "url": "https://www.linkedin.com/in/ada-example",
    "experience": [
        {"companyName": "Acme", "position": "SWE", "startDate": "Dec 2024", "endDate": "Present"},
        {
            "companyName": "Old",
            "position": "Intern",
            "startDate": "Jan 2023",
            "endDate": "Apr 2023",
        },
    ],
    "education": [
        {
            "school": "Uni A",
            "degree": "BSc",
            "fieldOfStudy": "CS",
            "startDate": "2022",
            "endDate": "2025",
        }
    ],
    "honorsAndAwards": [{"title": "Chess Olympiad gold", "issuedAt": "Aug 2023"}],
    "projects": [],
    "skills": [{"name": "C++"}],
}


def test_parse_linkedin():
    p = parse(RAW, "https://www.linkedin.com/in/ada-example")
    assert p.display_name == "Ada Example"
    assert p.education[0].start_year == 2022 and p.education[0].end_year == 2025
    assert p.roles[0].start == date(2024, 12, 1) and p.roles[0].end is None
    assert "Chess Olympiad gold (Aug 2023)" in p.honors


def test_linkedin_signals_era():
    sigs = signals.from_linkedin(parse(RAW, RAW["url"]))
    award = next(s for s in sigs if s.text.startswith("Award"))
    assert award.era == "uni" and award.year == 2023


def test_milestones():
    p = parse(RAW, RAW["url"])
    ms = rank.milestones(p, today=date(2026, 11, 28))
    work = next(m for m in ms if m.kind == "work_anniversary")
    assert (work.org, work.date, work.years) == ("Acme", date(2026, 12, 1), 2)
    grad = next(m for m in ms if m.kind == "graduation_anniversary")
    assert grad.years == 2 and grad.date == date(2027, 6, 30)


def test_rank_drops_unverified_only_and_orders():
    sigs = [
        signals.Signal("L0", "linkedin", "uni", "Award: chess", "https://x.example/a", "q", True),
        signals.Signal("U0", "uni_web", "uni", "chess club", "https://x.example/b", "q", True),
        signals.Signal("U1", "uni_web", "uni", "rowing?", "https://x.example/c", "q", False),
    ]
    cands = rank.Candidates(
        interests=[
            rank.Candidate(
                name="Rowing",
                niche_detail="d",
                category="sport",
                signal_ids=["U1"],
                nicheness=1,
                giftability=1,
                motifs=["oar"],
            ),
            rank.Candidate(
                name="Chess",
                niche_detail="d",
                category="games",
                signal_ids=["L0", "U0"],
                nicheness=0.8,
                giftability=0.9,
                motifs=["knight"],
            ),
        ]
    )
    out = rank.rank(cands, sigs)
    assert [i.name for i, _ in out] == ["Chess"]
    assert out[0][0].confidence == "high" and out[0][0].rank == 1


def test_x_handle():
    p = parse(RAW, RAW["url"])
    assert x_handle.resolve_handle(p, "@ada") == "ada"
    assert x_handle.resolve_handle(p) is None
    p.links = ["https://x.com/ada_ex"]
    assert x_handle.resolve_handle(p) == "ada_ex"
