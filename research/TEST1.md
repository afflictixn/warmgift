---
date: 2026-11-28
status: in progress (1 of 5 subjects)
---

# Test 1: can web-surfer find uni-era hobbies?

Kept anonymous here on purpose; raw runs live in gitignored `runs/`.

| Subject | Degree found | Session | Found | Correct + verified | Colours/kit | Time | Steps | Cost |
|---|---|---|---|---|---|---|---|---|
| 1 (SWE) | BSc, 2022-25 | 1 combined | 2 findings | 2/2 | none | 110 s | 11 | $0.040 |

## Subject 1 notes

- Found the person under a local-language spelling of their name, not the one on LinkedIn.
  The native-spelling instruction in the prompt paid off.
- Found: a university competition-team result (from the university news site) and a
  pre-uni competition result on a public results site. Both verified by name + school + date.
- No sports or societies found; for this subject competition is the uni life.
- Club-colours idea: nothing to report. Competition teams don't have kit; the usable
  reference was a team photo (scene) and an icon (SVG, skipped by the downloader).
- Pipeline result: 3 interests (one high-confidence competition hobby, one side-project topic,
  generic job skills) -> `shortfall_reason` set. X not tried (no handle on LinkedIn).

## Go/no-go so far

1/1 correct. Need 4 more subjects before deciding. Rule: >=3/5 correct -> uni search is the
demo centrepiece; 1-2/5 -> bonus; 0/5 -> drop.
