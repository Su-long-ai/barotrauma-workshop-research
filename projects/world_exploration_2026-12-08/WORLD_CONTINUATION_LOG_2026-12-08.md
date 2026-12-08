# World continuation log — 2026-12-08

This file records current-lane decisions and evidence checkpoints. It is append-only in spirit; older decision files remain provenance.

## Continuation checkpoint — current world lane

### New Wrecks / M&S split
- New Wrecks is now **MAIN** in `QYZ_WORLD_MAIN_V6.xml`.
- M&S is **OPTIONAL_SALVAGE** in `QYZ_WORLD_OPTIONAL_SALVAGE_V1.xml`.
- Evidence includes content-only 4/4 real rounds, 8-seed natural-generation matrix, positive runtime CN label hit, fresh campaign, save creation, second-process reload and zero severe errors.
- M&S remains opt-in because its Harmony/hooks/physics/campaign state surface is separable from New Wrecks content value and current multiplayer guidance still has synchronization caveats.

### AA progression
- AA localization composed closure: complete.
- AA fresh campaign/save/reload on MAIN V6 architecture: PASS.
- AA representative creature instantiation: 6/6 targets observed in a real 1.15.34.1 round, zero severe errors.
- Next gate launched: representative AA artefact/device/medical/hazard item instantiation.

### Beacon progression
- Beacons Extended: current-runtime optional PASS, 8/8 rounds and natural station generation observed; profile `QYZ_WORLD_BEACON_RICH_OPTIONAL_V3.xml`.
- ADV Beacon Stations remains the default beacon root, but a newly discovered player-visible-English surface is being closed by `QYZ ADV Beacon CN Runtime 1.0`.
- Static ADV translation gate is 233/233 exact ItemLabel translations.
- First runtime gate exposed a probe bug: Unicode Chinese was counted by `%a` as alphabetic and item-created translations happened before the roundStart counter.
- Fix committed: ASCII-only residual detection, cumulative translation count, bounded startup sweeps and dynamic templates for runtime-written station displays. Revalidation is running.

### Upstream refresh
Checked current public Workshop state again:
- DynamicEuropa still says it is not yet DLC-compatible and requires a new campaign; removal from an ongoing campaign can destroy the map.
- More Content for Europa still has an active Home & Harbor issues thread and current DLC error reports even though its design is additive and it includes Simplified Chinese.
- Artifacts and Ruins Enhanced remains marked incompatible.
- Anomalous Artefacts remains marked incompatible despite recent maintenance, so direct current-version runtime evidence remains the promotion authority.

### Trace policy
Every promotion/demotion in this lane must have:
1. a repository profile or decision record;
2. machine-readable/static or runtime evidence when applicable;
3. a GitHub Actions run or explicit upstream citation for time-sensitive public state;
4. no silent mutation of the user's live game configuration.

## Continuation checkpoint — AA/BOS/ADV expansion

### Anomalous Artefacts promoted
- AA is now **OPTIONAL_ANOMALY** rather than EXPERIMENTAL.
- Current 1.15.34.1 evidence now covers: composed Chinese closure, fresh campaign/save/reload, 6/6 representative creatures, 12/12 representative artifact/device/medical/hazard items, 7/7 runtime mission prefabs and 4/4 scripted events actually initialized through the game's own event command.
- Profile: `QYZ_WORLD_AA_OPTIONAL_V1.xml`.
- Decision: `ANOMALOUS_ARTEFACTS_DECISIONS_V5.md`.
- The remaining reason not to place AA in default MAIN is collection theme/content density, not a known selected-stack runtime blocker.

### BOS wreck route closed as ordered optional
- 8/8 current real rounds PASS; natural BOS-unique wrecks observed.
- 13 BOS wreck names are unique against New Wrecks.
- Two names collide materially: `Berilia_Wrecked2` and `Winterhalter_Wrecked`; both raw and normalized semantic hashes differ.
- BOS is therefore **OPTIONAL_WRECKS_ORDERED**, with New Wrecks required above BOS.
- Profile: `QYZ_WORLD_BOS_OPTIONAL_V1.xml`.
- SOFA remains the preferred first additive wreck pack because it has zero internal-name overlap and adds a more distinct station/beacon wreck category.

### ADV Beacon Chinese closure
- Static support remains 233/233 exact label coverage.
- Runtime stress exposed signal-written variants not visible in the source-only table.
- World 12-seed gate narrowed the real residue to one Europalines boarding announcement; localization stress seeds independently exposed `ORANGE LINE: NEXT SHUTTLE TO "..."` and `CLOSED`.
- World support now contains normalized whitespace handling, scoped dynamic templates and exact fixes for all observed variants.
- The global `signalReceived` hook is now scoped to ADV station ItemLabels and debounced per item to avoid scheduling timers for unrelated game text signals.
- Final runtime revalidation is running; default MAIN profile will not claim full ADV Chinese closure until it passes.

### More Content direct DLC evidence
- A fresh MAIN V6 + More Content campaign/save/reload gate is running on current 1.15.34.1.
- Public DLC reports remain a caution, but direct selected-stack evidence will decide whether the tier can move beyond static-only EXPERIMENTAL.
