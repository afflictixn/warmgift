---
date: 2026-11-28
status: active
---

# Contract changes

`contracts/` is the only code shared by `research/` and `maker/`. Neither agent edits it directly.

## How to propose a change

1. Append a proposal below under **Open proposals**, using the template.
2. Stop working on anything that depends on the change. Keep building against the current version.
3. The human reviews it, edits `warmgift_contracts/schema.py`, bumps `SCHEMA_VERSION`
   (minor for added optional fields, major for anything that breaks existing files),
   updates the `Literal` on `schema_version`, regenerates fixtures (`uv run python contracts/fixtures/make_fixtures.py`)
   and the schema (`just schema`), then moves the proposal to **Accepted** or **Rejected**.

## Template

```
### <short title>
- proposed-by: research | maker
- date: YYYY-MM-DD
- change: <field/model, exact type>
- why: <what breaks or what you can't do without it>
- compat: additive | breaking
```

## Open proposals

### Add "school" to Evidence.era
- proposed-by: research
- date: 2026-11-28
- change: `Evidence.era: Literal["school", "uni", "current"]`
- why: first real profile had its strongest signal from high school, before uni. v0 maps it to "uni", which is wrong and hides the pre-uni era from the maker's concept.
- compat: additive for readers that accept unknown literals; breaking for strict validators
  (minor bump to 1.1, fixtures unchanged).

## Accepted

### 1.0 initial contract
- date: 2026-11-28
- InterestProfile (1..5 ranked interests, evidence, optional reference images, milestones) and GiftArtifact.
