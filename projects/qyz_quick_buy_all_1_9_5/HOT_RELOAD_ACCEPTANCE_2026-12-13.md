# QYZ Quick Buy All 1.9.5 — Hot Reload Acceptance (2026-12-13)

## Scope

Real Windows client acceptance on Barotrauma 1.15.38.1 using the user's current enabled mod environment. Tests were run from the main menu with disposable/isolated artifacts and no mutation of the real campaign save.

## Production artifacts

- Loader: `QuickBuyAll_Loader.dll` — assembly version **1.9.5.0**
  - SHA-256: `4BF42761D489E3CED3BA98DB135705CE73CF84E863726F12C68A78A05E8B29D2`
- Runtime: `QuickBuyAll_Runtime.dll` — assembly version **1.9.5.0**
  - SHA-256: `CC12A3C59CDC6C1DBFBDBA5A6A21A24C3AB2AAC15A5780A8D4E6FE2D4218C150`

## Collectible ALC fix

The production runtime no longer uses generic `System.Text.Json.JsonSerializer` over runtime-owned types.

- `SmartState` load uses `JsonDocument` primitive-field parsing.
- `SmartState` save uses `Utf8JsonWriter` with the existing JSON schema.
- Read-only logistics / sell / craft snapshots use explicit in-memory deep copies.
- Runtime trade-coverage evidence uses `Utf8JsonWriter`.
- This removes runtime-owned reflection metadata from the global JSON serializer caches while preserving the existing on-disk state format.

## Real hot-reload acceptance

### Known-good runtime -> same known-good runtime

Result: **PASS**

- Loader became ready normally.
- Runtime hot reload: `1.9.5.0 -> 1.9.5.0`.
- `oldContextCollected=True`.
- Active runtime SHA remained the production SHA above.
- After v3 migration had converged, semantic state hash was unchanged across reload.
- `QuickBuyAll_Runtime.transaction`: absent after success.
- `QuickBuyAll_Runtime.next.dll`: absent after success.

### Known-good runtime -> deliberately invalid replacement

The staged replacement intentionally had assembly identity `QuickBuyAll_Runtime` / version `1.9.5.999`, but no valid Barotrauma plugin metadata.

Result: **PASS (automatic rollback)**

- Replacement load failed with `MissingMetadata`.
- Loader reported `rollback SUCCESS`.
- Production runtime 1.9.5.0 was restored automatically.
- Active runtime SHA matched the production SHA above.
- Transaction marker was cleared.
- Staged next DLL was cleared after rollback.
- No Barotrauma client process was left running by the test.

## State migration note

The first post-fix runtime cycle performed the remaining delayed v3 sanitation once the full prefab registry was available. Exactly 25 stale utility/building-component learning records were cleared (EK Dockyard alarms/pipe-wire decorations and `oxygear_buzzer`). No material, medical, ammunition, fuel, or other genuine consumable learning history changed.

A second same-version hot reload after sanitation showed an identical semantic state hash before/after, proving stable state persistence across real collectible-runtime reload.

## Regression gates

Before real client hot-reload acceptance:

- Runtime build: **0 warnings / 0 errors**
- Loader build: **0 warnings / 0 errors**
- v1.8 planner/logistics acceptance: **25/25 PASS**
- v1.9 safe-sell acceptance: **11/11 PASS**
- Real disposable Windows campaign transaction: **PASS**
  - immediate duplicate purchase: 0
  - native save/reload duplicate purchase #1: 0
  - native save/reload duplicate purchase #2: 0
  - first-purchase items persisted across both native save/reload cycles
  - real campaign crew count stable at 8

## Loader timeout hardening

If the old runtime has not released its collectible context/file handle before the bounded timeout, the loader reloads the unchanged known-good runtime and clears the transaction marker because the active DLL was never replaced. The staged next DLL is retained for an explicit retry. This prevents a safe timeout from being misclassified as an interrupted replacement on the next startup.


## Final post-fix rerun

After replacing generic runtime-owned JsonSerializer usage and finalizing Loader 1.9.5.0, the full disposable Windows client transaction was rerun from the current production sources.

Result: **PASS**

- first purchase pending delta: 28
- immediate duplicate purchase delta: 0
- first native save/reload new shortage: 0
- second native save/reload new shortage: 0
- no same-item repurchase after reload: true
- purchased items preserved across both native save/reload cycles: true
- balance never increased during buy: true
- real crew count: 8 / 8 / 8
- production Runtime restored after the acceptance harness: `CC12A3C59CDC6C1DBFBDBA5A6A21A24C3AB2AAC15A5780A8D4E6FE2D4218C150`
- no Barotrauma client process left running

## Final cloud reruns on the hot-reload-hardened head

All three fresh workflows passed:

- dedicated-server acceptance: run **49088278365**
- vanilla real-round lifecycle: run **49088282153**
- R20 real-round lifecycle: run **49088286300**


## Steam Workshop publication

Production 1.9.5 was submitted to the existing private Workshop item **3854340017** on 2026-12-13. No new Workshop item was created.

Publisher receipt:

- result: **PASS**
- file id: **3854340017**
- legal agreement required: **false**
- local version submitted: **1.9.5**
- Steam client valid/logged on: **true / true**
- local publish receipt time: **2026-12-13 17:03:41 +08:00**

Independent post-publish Steamworks readback:

- result: **PASS**
- title: **QYZ Quick Buy All**
- visibility: **Private** (unchanged)
- remote latest update: **2026-12-13 09:03:39Z** / **17:03:39 +08:00**
- downloaded raw Workshop directory: `steamapps/workshop/content/602960/3854340017`
- raw `filelist.xml`: **modversion 1.9.5**
- new Workshop manifest: **2062073418082958860**
- Loader SHA-256: `4BF42761D489E3CED3BA98DB135705CE73CF84E863726F12C68A78A05E8B29D2`
- Runtime SHA-256: `CC12A3C59CDC6C1DBFBDBA5A6A21A24C3AB2AAC15A5780A8D4E6FE2D4218C150`
- Steam download result: **true**
- `NeedsUpdate` after readback/download: **false**
- item installed after readback/download: **true**

A final normal Barotrauma startup with all temporary publisher/verifier packages removed loaded:

- `QuickBuyAll Runtime 1.9.5 capability-family logistics controller loaded successfully`
- installed Loader assembly version **1.9.5.0**, matching the production Loader SHA above
- installed Runtime assembly version **1.9.5.0**, matching the production Runtime SHA above
- no temporary publisher/verifier package remained enabled
- client process count after acceptance: **0**


## Workshop visibility update

The existing Workshop item **3854340017** was changed from **Private** to **Public** on 2026-12-13 without creating a new item and without changing the 1.9.5 production binaries.

Steam publisher receipt:

- result: **PASS**
- file id: **3854340017**
- remote visibility: **Public**
- legal agreement required: **false**
- Steam client valid/logged on: **true / true**
- local receipt time: **2026-12-13 18:49:09 +08:00**

After the visibility update, the temporary publisher package was removed, `config_player.xml` and the approved-assemblies file were restored, and no Barotrauma process remained running.
