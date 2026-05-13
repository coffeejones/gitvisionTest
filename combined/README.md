# gitVision audit - combined view

Merged output from two parallel audit rounds run on 2026-05-13 against `gitvision/`.

## What is in here

- **`summary.md`** - start here. Headline totals, per-agent breakdown, top confirmed findings.
- **`comparison.md`** - round 1 vs round 2 diff: confirmed (both rounds flagged it), r1-only, r2-only.
- **`by-file.md`** - every finding grouped by the file it points at. Most useful when actually fixing things.
- **`all-findings.json`** - flat merged JSON with `round` and `agent` fields on each finding. Source of truth for the markdown files.
- **`build_combined.py`** - regenerator. Re-run after editing any source `findings.json` to refresh the views.

## How rounds were matched

Findings are matched across rounds within the same (agent, file) bucket using a token-overlap (Jaccard) score on the title. Matches above 0.20 overlap are treated as "confirmed". This is fuzzy - a "round-N only" finding may actually correspond to a differently-titled sibling in the other round.

## Original per-round reports

- Round 1 (4 agents, security/bugs/performance/quality): `../security/`, `../bugs/`, `../performance/`, `../quality/`, plus `../summary.md`.
- Round 2 (5 agents, adds UI/UX): `../round-2/{security,bugs,performance,quality,ui-ux}/`, plus `../round-2/summary.md`.
