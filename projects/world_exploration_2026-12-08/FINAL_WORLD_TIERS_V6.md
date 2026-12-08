# Final World Tiers V6

Target: **Barotrauma 1.15.34.1**  
Authority date: **2026-12-08**

This supersedes V5 for current world/content tiering.

## MAIN

### Stable world baseline
- **2852411866 — T.S.M MISSIONS**
- **3745737955 — Astrobiology**
- **2518816103 — Barotraumatic**
- **2544952900 — ADV Beacon Stations**
- **2184257427 — New Wrecks For Barotrauma (With sellable wrecks)**
- **2559634234 — LuaCsForBarotrauma**
- **QYZ New Wrecks CN Runtime 1.0**

Default profile: `profiles/QYZ_WORLD_MAIN_V6.xml`.

### Why New Wrecks is now MAIN

The root is no longer gated by Movable and Sellable Wrecks.

Evidence:
- current New Wrecks filelist has no hard dependency on M&S;
- current 1.15.34.1 content-only A/B without M&S: **4/4 real rounds**, natural New Wrecks target observed, real mapped ItemLabel observed, positive production CN patch hit, no dependency errors, no severe errors;
- deterministic generation matrix: **8/8 real rounds**, natural `Structure_Wrecked` observed and QYZ CN runtime patched an actual spawned label;
- fresh multiplayer campaign on MAIN V6 without M&S: campaign created, real round started, save written;
- second current-server process reloaded that save, reported campaign status/current location, no load failure and no severe errors;
- MAIN V6 gate: `cloud_new_wrecks_main_campaign/MAIN_V6_CAMPAIGN_GATE.json` = **pass**.

Latest save artifact in the authoritative V6 run:
- `qyz-world-ci.save`
- **83,295 bytes**
- SHA256 `0FB1BFEB6450F322104A9AEE37693234F99B2849ED0EF0E0DACB428E64202061`

### Ruins/artifacts in strict MAIN

Use vanilla ruins/artifacts for now. Artifacts and Ruins Enhanced remains isolated until its current Home & Harbor incompatibility is fixed and regressed.

## OPTIONAL

### 2772926011 — Movable and Sellable Wrecks
Tier: **OPTIONAL_SALVAGE**

Profile: `profiles/QYZ_WORLD_OPTIONAL_SALVAGE_V1.xml`.

Keep it for players who specifically want towing/recovery/sale gameplay. Do not treat it as a New Wrecks dependency.

Reason:
- New Wrecks content works without it;
- M&S patches `Submarine.MakeWreck`, installs multiple runtime hooks and mutates wreck physics/submarine/campaign state;
- current public guidance still requires all multiplayer clients to carry client-side Lua to avoid wreck-position desync;
- current public reports still include connected-hook-but-no-movement / docking / sale-state edge cases.

Promotion back to default MAIN requires a current client/server towing + movement + sale + mission-state + save-transition acceptance pass.

### 2389600483 — Beacons Extended
Tier: **OPTIONAL_RICH_BEACON**

Use only for extra beacon variety; ADV Beacon remains the stable default.

## EXPERIMENTAL_HIGH_VALUE

### 3169653196 — Anomalous Artefacts
Tier: **EXPERIMENTAL_HIGH_VALUE / LOCALIZATION_CLOSED / VERSION_RUNTIME_GATE**

Current 1.15.34.1 startup with the integrated stack passes, but the package still declares 1.13.5.0.

Localization is no longer the blocker:
- upstream aggregate: 2861028841;
- localization-owned delta: `QYZ Anomalous Artefacts CN Delta 1.0`;
- localization route reports `ComposedMissingKeys=0`, no composed placeholder mismatches/conflicts.

Current profile: `profiles/QYZ_AA_EXPERIMENTAL_V3.xml`.

Remaining gate: current-version campaign/gameplay behavior for anomaly missions, NPCs, artefact effects, fabrication and persistence.

### 2497415213 — SOFA'S WRECKS
Tier: **OPTIONAL_CANDIDATE_RUNTIME_PENDING**

Static result:
- 20 station-style wrecks;
- zero internal-name overlap with New Wrecks;
- zero XML Override;
- zero Lua/C#/DLL;
- global visible-text scan found no unresolved player-facing prose/labels beyond internal `.sub` names.

A current multi-seed natural-generation runtime probe is in progress before optional promotion.

## EXPERIMENTAL / ISOLATED

- **3218219821 — Artifacts and Ruins Enhanced:** DLC fix pending.
- **2532991202 — DynamicEuropa:** DLC-blocked, fresh disposable campaigns only.
- **3696204435 — More Content for Europa:** DLC-fix validation only.
- **Europa Ember route:** major alternate ecosystem; explicit EA/T.S.M compatibility required.
- additive wreck-density labs remain experiments, not default stacking policy.

## Superseded

- `QYZ_WORLD_MAIN_READY_V5.xml`: historical New Wrecks + M&S integrated proof.
- `QYZ_WORLD_MAIN_TRIAL_V4.xml`: historical pre-campaign promotion state.
- V2/V3 older candidates remain provenance only.

## Ownership boundary

World route owns world/content tiering. Performance, QOL, military/armament and fleet items inherited by integrated profiles retain their specialist-route authority.
