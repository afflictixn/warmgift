---
date: 2026-11-28
status: active
---

# AGENTS.md: warmgift

Standalone hackathon repo. Two halves built in parallel by separate agents, joined by one
contract file.

| Folder | Owner | Edits allowed |
|---|---|---|
| `research/` | agent A | only agent A |
| `maker/` | agent B | only agent B |
| `contracts/` | the human | nobody else; propose changes in `contracts/CHANGES.md` |
| `app/`, root files | the human | small fixes only, say so in the commit |

## Rules

1. Read your side's `AGENTS.md` (`research/AGENTS.md` or `maker/AGENTS.md`) before starting.
2. Never import the other side's package. The only shared code is `warmgift_contracts`.
3. Need a contract change? Append a proposal to `contracts/CHANGES.md` and keep building
   against the current version. Do not edit `contracts/` yourself.
4. Both sides are judged against `contracts/fixtures/`: research must produce files that
   validate like them; maker must handle all of them, including `sparse` and `milestone-only`.
5. `uv run pytest` must pass before every commit. Commit small, only files you changed, on
   your own branch. No pushing unless the human asks.
6. Secrets live in `.env` (gitignored). Never print or commit keys.
7. Public data only. No logged-in LinkedIn automation. Reference images are never traced.

## Commands

`uv sync --all-packages`, `uv run pytest`, `uv run ruff check .`,
`uv run python -m warmgift_contracts.export` (= `just schema`).
