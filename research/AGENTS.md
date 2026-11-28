---
date: 2026-11-28
status: active
---

# research/: agent A

**Job:** LinkedIn URL [+ optional X handle] -> `InterestProfile` at `runs/<id>/profile.json`,
with up to 5 ranked interests, evidence for each, physical `motifs`, and optional downloaded
reference images in `runs/<id>/refs/`.

Edit only this folder. Contract: `contracts/warmgift_contracts/schema.py`.

## Stages (one module each, all stubs today)

1. `linkedin_treg.py`: profile, roles with start dates (-> `Milestone`), bachelor's and master's.
2. `uni_surfer.py`: one `h/web-surfer-flash` session per degree, in parallel. Sports, societies,
   committees, student press. Identity check: name + school + overlapping years, else
   `identity_verified=false`. Prompt: `prompts/uni_search.md`.
3. `x_handle.py` then `x_treg.py`: handle (explicit > LinkedIn links > search, else None),
   then follows and posts/reposts via treg. Web-surfer fallback if an endpoint needs a key.
4. `images.py`: download candidate refs, convert to PNG/JPEG/WebP, sha256, max 3 per interest.
5. `rank.py`: group evidence -> score (evidence count, source diversity, recency, nicheness,
   giftability) -> top 5. Fewer than 5 -> set `shortfall_reason`.

## Inputs / outputs

- In: LinkedIn URL, optional `--x-handle`. Keys: `TREG_API_KEY`, `HAI_API_KEY`, `HAI_AGENTS_URL`.
- Out: `profile.json` that passes `InterestProfile.model_validate`, and every `local_path` exists.
- Cache each stage's raw output in `runs/<id>/research/NN-<stage>.json` so reruns can skip stages.

## Done when

- `warmgift-research <url> --out runs/x/profile.json` works on 3 real public profiles of
  consenting teammates and the output validates.
- At least one uni-era interest found with `identity_verified=true` on a real profile.
- `uv run pytest` passes; `--fixture` keeps working.
