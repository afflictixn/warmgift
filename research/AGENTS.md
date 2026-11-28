---
date: 2026-11-28
status: active (v0)
---

# research/: agent A

**Job:** LinkedIn URL [+ optional X handle] -> `InterestProfile` at `runs/<id>/profile.json`,
with up to 5 ranked interests, evidence for each, physical `motifs`, and optional downloaded
reference images in `runs/<id>/refs/`.

Edit only this folder. Contract: `contracts/warmgift_contracts/schema.py`.

## Version 0 (what runs today)

`uv run warmgift-research <linkedin_url> [--x-handle H] [--skip-uni] --out runs/<id>/profile.json`

1. `linkedin_treg.py`: `anyapi.linkedin.user.profile.full` via the logged-in `treg` CLI
   (~$0.003). Education, roles, honors, projects, skills. Cache `01-linkedin.json`.
2. `uni_surfer.py`: ONE combined `h/web-surfer-flash` session per degree (max 2, parallel):
   sports, societies, competition teams, volunteering + club colours/kit/emblem. Tries
   native-script name spellings. Cache `02-uni-<n>.json` (successes only).
3. `x_handle.py` + `x_treg.py`: explicit handle or an x.com link on LinkedIn only; follows
   only (3 pages, mega-accounts >2M followers dropped). Cache `03-x-follows.json`.
4. `signals.py` -> `rank.py`: one `holo4-35b-a3b` structured-output call proposes 3-8
   candidates citing signal ids (cache `04-candidates.json`); code scores and keeps top 5.
   Candidates with no verified signal are dropped.
5. `images.py`: images the uni agent saw, picked per interest by the ranker; download,
   convert, sha256. SVGs fail to open and are skipped.

Delete a cache file to rerun that stage.

## Cut from v0 (add back when the demo needs it)

Master's as separate facets, student press/competition facets, X posts/reposts, X handle
search, LLM identity judge, vision labelling of images, image search fallback.

## Inputs / outputs

- Keys in `.env`: `HAI_API_KEY`, `HAI_BASE_URL=https://api.hcompany.ai/v1/` (Models API; not
  the agents URL). treg uses the CLI's own login.
- Out: `profile.json` that passes `InterestProfile.model_validate`; every `local_path` exists.

## Test 1 results

See `research/TEST1.md`.
