---
date: 2026-11-28
status: active
---

# maker/: agent B

**Job:** `InterestProfile` -> a 3D-printable gift: `runs/<id>/gift/` with an STL, PNG renders,
a build log, and `artifact.json` (a `GiftArtifact`).

Edit only this folder. Contract: `contracts/warmgift_contracts/schema.py`. Develop against
`contracts/fixtures/`; never wait on research.

## Modules

- `inputs.py` (done): loads and validates profile.json, resolves reference images from
  `local_path`, adds `--ref-image` files.
- `ideate.py`: choose an interest (or milestone) -> concept paragraph.
- `spec.py`: concept -> mm-level spec (<= 150 mm, walls >= 2 mm, flat base).
- `cad/base.py`: `CadBackend` protocol. `cad/openscad.py`: always-works fallback.
  `cad/desktop_cu.py`: H model drives the CAD app (Tinkercad first) via `h_loop.py`.
- `render.py`: STL -> PNG previews.

## Hard rules

- Never fetch URLs. Read reference images from disk only; send them as base64 data URIs.
- At most 2 reference images per H request (5-image limit; 3 kept for screenshots).
- References inform shape and colour. Never trace logos, crests or artwork.
- Must handle every fixture: `rowing` (refs), `climbing`, `sparse` (low confidence, no refs),
  `milestone-only` (anniversary gift).

## Done when

- `warmgift-maker build <fixture profile> --backend openscad --out ...` produces a valid STL
  and `artifact.json` for all 4 fixtures.
- `--backend computer_use` builds the `rowing` gift live in the CAD app, with a recorded log.
- `uv run pytest` passes.
