# Active profile index V4

Authoritative candidate index after removing Improved Quick Interactions (3702794488) from every active profile because its embedded IgnoresAccessChecksToAttribute pollutes later LuaCs C# compilations under the current toolchain.

| Priority | Profile | Workshop items | Known Workshop size | Local packages | Purpose |
|---|---|---:|---:|---|---|
| A0 | NEUTRAL | 15 | 943 MiB (15/15 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45 | Neutral baseline; IQI removed for current LuaCs C# isolation |
| A1 | BETTER_HEALTH_UI | 17 | 944 MiB (17/17 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45, QYZ BetterHealthUI CN Delta 2.3.0.2 | UI layer on IQI-free neutral base |
| A1 | KUBEK | 16 | 950 MiB (16/16 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45, QYZ Kubek CN Full 3.5.0 | AI layer; pure-text current CN; IQI-free base |
| A1 | TACTICAL_SONAR | 17 | 950 MiB (17/17 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45 | Tactical sonar route; IQI-free base |
| A1 | BAROTRAUMA_3D | 17 | 1.09 GiB (17/17 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45 | Client-only full 3D route; reproducible attribute patch required; 12-item isolated fallback retained; IQI-free |
| B1 | REAL_SONAR | 16 | 993 MiB (16/16 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EA CN Delta 1.45 | Real Sonar route; IQI-free base |
| B2 | NTCS_ISOLATED | 8 | 202 MiB (8/8 sized) | QYZ NTCS CN Delta 2.0.18 | Medical isolation; IQI-free base |
| B2 | EK_REMASTERED | 16 | 972 MiB (16/16 sized) | QYZ Barotraumatic CN Delta 1.0.282, QYZ EK Armory CN Delta 1.0.83, QYZ EK Gunnery CN Delta 1.0.39, QYZ EK Utilities CN Delta 1.0.50 | EA replacement; audited Chinese trio; IQI-free base |
| C1 | VWO_ISOLATED | 7 | 219 MiB (7/7 sized) | — | High-overlap weapon route; IQI-free base |
| C1 | BAROVERHAUL_ISOLATED | 8 | 230 MiB (8/8 sized) | — | High-overlap overhaul; IQI-free base |
| C1 | COL_ISOLATED | 8 | 272 MiB (8/8 sized) | QYZ COL CN Delta 1.2 | Highest-overlap combat route; IQI-free base |

## Boundary

- Curated subscription collection remains 145 items; IQI stays subscribed/available but is not in V4 active profiles.
- V4 differs from its V3/V2 source profile only by removing Workshop ID 3702794488.
- Promote V4 to local authority only after strict Windows Neutral-no-IQI runtime passes.
