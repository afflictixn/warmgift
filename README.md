---
date: 2026-11-28
status: scaffold (contracts done; research and maker are stubs)
---

# warmgift

Paste a colleague's LinkedIn URL, get their 5 most distinctive public interests with evidence,
then have a computer-use agent design a 3D-printable gift around one of them.

## Pipeline

```
 RESEARCH  (research/)                       MAKER  (maker/)
 LinkedIn URL [+ X handle]                   InterestProfile
   1 profile    treg linkedin.user.profile     5 ideate   pick interest or milestone, concept
   2 uni dig    h/web-surfer-flash, per degree 6 spec     buildable mm-level spec
   3 X          handle -> follows/posts (treg) 7 cad      computer use in CAD app (H Models API)
   4 rank       top 5 + motifs + ref images  ──►          | OpenSCAD fallback -> STL + renders
 writes runs/<id>/profile.json   InterestProfile        writes runs/<id>/gift/artifact.json
                                 (contracts/)
```

The two halves share only `contracts/` (`warmgift_contracts.schema`). See `AGENTS.md` for who
owns what.

## Setup

```bash
uv sync --all-packages
cp .env.example .env   # add HAI_API_KEY, TREG_API_KEY
```

`just` is optional; every recipe is a plain `uv run ...` line in `justfile`.

## Run

```bash
just test                                    # contract, CLI and fixture tests
just schema                                  # regenerate contracts/schema/*.json
just demo rowing                             # offline: fixture profile -> maker --dry-run
uv run warmgift-research https://www.linkedin.com/in/someone --out runs/r1/profile.json --fixture climbing
uv run warmgift-maker build runs/r1/profile.json --ref-image ./my.jpg --out runs/r1/gift/ --dry-run
uv run warmgift run https://www.linkedin.com/in/someone --x-handle someone
```

Fixtures: `rowing` (5 interests, reference images), `climbing` (5), `sparse` (2 low-confidence,
no images), `milestone-only` (1 weak interest + a 10-year work anniversary).

## H Company APIs

- Models API: `https://api.hcompany.ai/v1/` (OpenAI-compatible). `holo4-35b-a3b` fast loop,
  `holo4-27b` strongest, `holo3-1-35b-a3b` free tier (10 rpm). Max 5 images per request.
- Agents API: `https://agp.eu.hcompany.ai/api/v2`, agent `h/web-surfer-flash` (cloud browser),
  Python SDK `hai-agents`.

## Data rules

Public data only. Every interest carries its evidence links. No logged-in LinkedIn automation.
Reference images are inspiration for shape and colour; logos and crests are never traced.
