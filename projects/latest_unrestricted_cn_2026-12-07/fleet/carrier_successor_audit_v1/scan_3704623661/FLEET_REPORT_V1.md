# Fleet entity audit V1

- Workshop roots requested: **1**
- Roots downloaded with directories: **1**
- .sub files parsed: **3**
- player-candidate .sub files: **3**
- failures / missing evidence records: **0**
- target game version: **1.15.34.1**

## Guanwai baseline

- **Not resolved in this batch.** T.S.M download/parse evidence must be inspected before using any substitute baseline.

## Highest-scoring player candidates

| Rec | Role | Workshop | Submarine | Score | vs 关外 | Turrets | Large | Docks | Logic | Game | Version | Env | 中文 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|---|---|
| HOLD_VERSION | BATTLESHIP | 3704623661 | 引路人-深潜攻击舰B型 | 1869.19 |  | 38 | 8 | 11 | 557 | 1.13.4.0 | OLDER_LINE | GENERIC | VISIBLE_ENGLISH_REVIEW |
| HOLD_VERSION | BATTLESHIP | 3704623661 | 引路人-深潜攻击舰A型 | 1794.41 |  | 36 | 8 | 11 | 593 | 1.13.4.0 | OLDER_LINE | GENERIC | VISIBLE_ENGLISH_REVIEW |
| HOLD_VERSION | BATTLESHIP | 3704623661 | 引路人V3深潜攻击舰 | 1794.16 |  | 36 | 8 | 11 | 557 | 1.13.4.0 | OLDER_LINE | GENERIC | VISIBLE_ENGLISH_REVIEW |

## Interpretation rules

- MAIN is a first-pass entity-backed fleet slot, not a final gameplay acceptance.
- OPTIONAL is entity-valid but currently redundant or lower-scoring within its role.
- HOLD_VERSION / HOLD_DEPENDENCY_REVIEW / HOLD_MILITARY_CONFLICT require explicit compatibility work before activation.
- GameVersion 1.15.33.x is treated as the current 1.15 line for static audit; exact 1.15.34.1 remains separately marked.
- Speed is represented by engine-force and a size-normalized mobility index; no fake km/h is inferred without runtime physics.
- Military compatibility is conservative: external ModDir references are held for dependency review; sub-only packages are low override risk.

Successor work: expand the download batch from the full roster, inspect top role winners, and build a stable battleship/carrier/attack/support fleet profile.
