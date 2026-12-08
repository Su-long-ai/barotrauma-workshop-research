# Localization aggregate repair — 2026-12-08

The latest 275-target intake completed all five audit shards successfully. Aggregate failed after the new semantic submarine-text review was integrated because the merge loop referenced `semantic_state`, `semantic`, and `semantic_visible_count` without loading them from `SUBTEXT_SEMANTIC_REVIEW.csv`.

Repair:
- Resolve semantic review by WorkshopId from the already-loaded `semantic_subtext` map.
- Read the CSV's actual `State` column (not a nonexistent `ReviewState`).
- Parse `PlayerVisibleCandidates` as an integer, defaulting to zero for absent/blank values.
- Keep conservative behavior: `PLAYER_VISIBLE_REMAINS` blocks closure only when the recorded candidate count is positive; `NONPLAYER_ONLY` is allowed through the existing version/runtime gate.

No source candidate decisions are modified by this repair. Re-run the same all-scope intake and aggregate.
