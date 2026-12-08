# More Content for Europa subtext refinement — 2026-12-08

The previous SUB_TEXT_REVIEW count of **1332** is a runtime-context count, not 1332 independent translations.

| Surface | Instances | Unique texts | Next gate |
|---|---:|---:|---|
| CircuitBox headers | 1090 | 12 | runtime API review |
| ItemLabel | 159 | 57 | exact-sub/exact-text runtime map |
| Submarine selection names | 45 | 45 | client metadata review |
| Submarine descriptions | 35 | 35 | client metadata review |
| Other visible fields | 3 | 3 | client metadata review |

The CircuitBox debt is highly repetitive: eleven generic headers appear 99 times each, plus one battery-indicator instruction.

The ordinary Text XML layer is already composition-closed by `QYZ_MCFE_CN_Delta_1.0`: seven missing visible keys become zero with zero placeholder mismatches.

Policy:
- reuse the proven ADV/Beacons ItemLabel mechanism for the 159 ItemLabel instances;
- do not invent a CircuitBox API before verifying it;
- do not copy hundreds of root `.sub` files just to translate metadata;
- keep the root at `SUB_TEXT_REVIEW` until these distinct surfaces are closed or explicitly accepted as LOCAL_GATE.
