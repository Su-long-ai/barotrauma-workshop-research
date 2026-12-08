# New Wrecks MAIN Evidence V2

Root: **2184257427 — New Wrecks For Barotrauma (With sellable wrecks)**  
Target: **Barotrauma 1.15.34.1**  
Decision: **MAIN without M&S**

## 1. Root dependency reality

Current downloaded `filelist.xml`:
- modversion 3.15;
- 25 Wreck entries;
- 7 Submarine entries;
- no hard `Dependency` row on Movable and Sellable Wrecks.

Public author guidance also describes movable wrecks as recommended rather than required.

## 2. Chinese closure

Support package:
`generated_support/QYZ_New_Wrecks_CN_Runtime_1.0`

Static gate:
- 10/10 confirmed description keys;
- 26/26 exact high-value ItemLabel mappings;
- submarine-name scoping;
- roundStart + item.created runtime coverage.

Runtime gate:
- current Workshop LuaCs loads;
- QYZ support script loads;
- no Lua/content severe error.

## 3. Real natural generation

`cloud_wreck_generation_matrix/WRECK_MATRIX.json`
- 8/8 rounds start;
- natural New Wrecks target appears;
- actual mapped ItemLabel appears;
- production support reports a positive patch count.

This closes the former global blocker “real spawned New Wreck replacement not observed”.

## 4. Content-only A/B

`cloud_new_wrecks_content_only/CONTENT_ONLY.json`

With M&S absent:
- 4/4 real rounds start;
- New Wrecks loaded;
- LuaCs loaded;
- QYZ support loaded;
- natural `Structure_Wrecked` target observed;
- mapped label observed;
- positive CN patch observed;
- dependency errors: 0;
- severe errors: 0.

Therefore M&S is not required for the world-content value.

## 5. Fresh campaign/save/reload without M&S

Authoritative workflow run: **47972611460**.

`cloud_new_wrecks_main_campaign/MAIN_V6_CAMPAIGN_GATE.json`:
- campaign_started = true
- round_started = true
- msw_absent = true
- severe = []
- reload_pass = true
- pass = true

`PTY_MAIN_V6_RELOAD.json`:
- server_started = true
- saved_campaigns_prompt = true
- campaign_loaded = true
- load_failed = false
- campaign_status = true
- current_location present
- QYZ support loaded
- errors = []
- pass = true

Save:
- qyz-world-ci.save
- 83,295 bytes
- SHA256 `0FB1BFEB6450F322104A9AEE37693234F99B2849ED0EF0E0DACB428E64202061`

## 6. M&S split

`cloud_msw_api/MSW_API_SURFACE_V1.json` shows M&S is a separate invasive mechanic layer:
- 5 C# files;
- 3 Lua runtime files;
- Harmony patch on `Submarine.MakeWreck`;
- roundStart, roundEnd and wreckNearEnd hooks;
- physics/submarine/campaign state mutations.

It remains useful as **OPTIONAL_SALVAGE**, not a default content dependency.

## Final

New Wrecks has passed enough current-version content, language, natural-generation and campaign-persistence evidence to enter world MAIN independently of M&S.
