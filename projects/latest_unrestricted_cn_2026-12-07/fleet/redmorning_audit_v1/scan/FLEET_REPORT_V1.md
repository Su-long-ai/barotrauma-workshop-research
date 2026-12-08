# Fleet entity audit V1

- Workshop roots requested: **1**
- Roots downloaded with directories: **1**
- .sub files parsed: **2**
- player-candidate .sub files: **2**
- failures / missing evidence records: **0**
- target game version: **1.15.34.1**

## Guanwai baseline

- **Not resolved in this batch.** T.S.M download/parse evidence must be inspected before using any substitute baseline.

## Highest-scoring player candidates

| Rec | Role | Workshop | Submarine | Score | vs 关外 | Turrets | Large | Docks | Logic | Game | Version | Env | 中文 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|---|---|
| MAIN | BATTLESHIP | 3844743799 | 红晨T级超重型潜艇 | 4177.42 |  | 67 | 64 | 2 | 270 | 1.15.34.1 | EXACT | GENERIC | VISIBLE_ENGLISH_REVIEW |
| MAIN | BATTLESHIP | 3844743799 | 红晨级重型潜艇 | 3037.92 |  | 48 | 45 | 2 | 267 | 1.15.34.1 | EXACT | GENERIC | VISIBLE_ENGLISH_REVIEW |

## Interpretation rules

- MAIN is a first-pass entity-backed fleet slot, not a final gameplay acceptance.
- OPTIONAL is entity-valid but currently redundant or lower-scoring within its role.
- HOLD_VERSION / HOLD_DEPENDENCY_REVIEW / HOLD_MILITARY_CONFLICT require explicit compatibility work before activation.
- GameVersion 1.15.33.x is treated as the current 1.15 line for static audit; exact 1.15.34.1 remains separately marked.
- Speed is represented by engine-force and a size-normalized mobility index; no fake km/h is inferred without runtime physics.
- Military compatibility is conservative: external ModDir references are held for dependency review; sub-only packages are low override risk.

Successor work: expand the download batch from the full roster, inspect top role winners, and build a stable battleship/carrier/attack/support fleet profile.
