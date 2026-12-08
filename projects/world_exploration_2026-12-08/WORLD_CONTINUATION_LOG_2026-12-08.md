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
