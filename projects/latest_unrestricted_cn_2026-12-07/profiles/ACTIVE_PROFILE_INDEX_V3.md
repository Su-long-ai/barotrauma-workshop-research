# Active profile index V3

Authoritative local-test index. Older V1/V2 files not listed here are historical/second-stage references, not the first-choice handoff profiles.

| Priority | Profile | Workshop items | Known Workshop size | Local packages | Purpose |
|---|---|---:|---:|---|---|
| A0 | NEUTRAL | 16 | 943 MiB (16/16 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45 | Neutral baseline |
| A1 | BETTER_HEALTH_UI | 18 | 945 MiB (18/18 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45, QYZ BetterHealthUI CN Delta 2.3.0.2 | Zero-new-definition UI layer |
| A1 | KUBEK | 17 | 951 MiB (17/17 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45, QYZ Kubek CN Full 3.5.0 | Zero-new-definition AI layer; pure-text current CN |
| A1 | TACTICAL_SONAR | 18 | 951 MiB (18/18 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45 | Zero-new-definition sonar route |
| A1 | BAROTRAUMA_3D | 18 | 1.09 GiB (18/18 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45 | Client-only 3D route |
| B1 | REAL_SONAR | 17 | 994 MiB (17/17 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45 | Small-overlap sonar route |
| B2 | NTCS_ISOLATED | 9 | 202 MiB (9/9 sized) | QYZ NTCS CN Delta 2.0.18 | Medical isolation before world-stack integration |
| B2 | EK_REMASTERED | 17 | 972 MiB (17/17 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EK Armory CN Delta 1.0.83, QYZ EK Gunnery CN Delta 1.0.39, QYZ EK Utilities CN Delta 1.0.50 | EA replacement; audited current Chinese trio |
| C1 | VWO_ISOLATED | 8 | 220 MiB (8/8 sized) | — | High-overlap weapon route; isolate first |
| C1 | BAROVERHAUL_ISOLATED | 9 | 231 MiB (9/9 sized) | — | High-overlap overhaul; isolate first |
| C1 | COL_ISOLATED | 9 | 273 MiB (9/9 sized) | QYZ COL CN Delta 1.2 | Highest-overlap combat route; isolate first |

## Use

- Subscribe only the IDs from the selected profile set before its first smoke test; the full 145-item collection is not required.
- Copy only the LocalMod directories named by that profile.
- Profile XML remains the authority for visible load order.
- Known size is the current Steam Workshop file-size sum from the validated collection metadata; actual disk/network use can differ because Steam compression/cache behavior differs.

## Test sequence

NEUTRAL -> A1 routes one by one -> B1/B2 -> C1 isolated routes. Do not layer multiple experimental profiles until each passes alone.
