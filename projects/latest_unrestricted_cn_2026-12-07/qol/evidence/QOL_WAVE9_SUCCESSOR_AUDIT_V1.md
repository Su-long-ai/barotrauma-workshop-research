# QOL Wave9 successor audit V1

Scope: targeted successor pass inside the existing 1,488-candidate universe after Waves 1–8. This is not a broad Workshop rediscovery pass.

## Acquisition and evidence

The first Windows SteamCMD/key-aware pass returned Valve's generic `Download item ... failed (Failure)` for seven roots while Barotrauma remained running. No live mod list, config, subscription or foreground window was changed.

That status was **not** treated as incompatibility. Inspection showed several complete payloads had actually landed under SteamCMD `downloads/`, and an independent GitHub-side recapture then downloaded **8/8** Wave9 roots successfully.

GitHub Actions:
- run **47983736930 — PASS**
- artifact: `qol-rolling-wave9`
- artifact ID: **16133947783**
- artifact SHA-256: `140b49a26fa45e9f8b61bba43dbb0f8193677a72de451d4475cd636ac76c1a1b`

All eight package parses reported zero XML parse errors.

## Current package surface

| ID | Candidate | Current package evidence | Static surface | Route result |
|---|---|---|---|---|
| 3153737715 | Soundproof Walls 2.0 | 49 files / ~6.6 MB | 6 DLLs, 0 Barotrauma definitions/Overrides; multilingual payload including Simplified Chinese | OPTIONAL major audio profile, not default QOL |
| 3123289876 | Enhanced Immersion (Zoom only) | 1.0.5 / game 1.11.5.0, 6 files | 1 Lua hook + 1 patch target, 0 definitions/Overrides, no language pack | HOLD default camera/zoom risk |
| 3349452723 | Better Charging (WITHOUT DETERIORATION CHANGES) | 1.5 / game 1.13.4.0, 5 files | XML owns four item definitions: battery, chargingdock, oxygentankshelf, oxygentankshelf2 | OPTIONAL gameplay/balance, not default QOL |
| 3716489248 | Missing No i dont think so! | 1.0.3 / game 1.12.7.0, 7 files | 2 DLLs, 0 content definitions/Overrides | high-value isolated stability candidate; deep audit below |
| 3393519245 | Traumatic Presence | 1.0.7 / game 1.12.6.2, 17 files | 7 DLLs, English-only text/config, 0 definitions/Overrides | HOLD default external presence |
| 3127723131 | Sandbox Menu | 1.23.25 / game 1.13.4.0, 42 files | 6 Lua hooks + 1 patch target, 0 content definitions/Overrides, native Simplified Chinese among many languages | HOLD default debug/admin profile |
| 3726361404 | In Game Character Customizer | 1.4.1 / game 1.15.34.1, 10 files | shipped client/server C# source, one Harmony surface, 0 definitions/Overrides | OPTIONAL major cosmetic/client gate |
| 3573721556 | Hide Your Items / Cloaker | 1.6 / game 1.13.4.0, 5 files | one XML item, no code, native Simplified Chinese | OPTIONAL low-priority cosmetic |

## 3716489248 — Missing No / Missing Entity Guard

The complete current payload was recovered locally and its client/server DLLs were decompiled with ILSpyCmd 11.2.0.10050.

Client exact patches:
- Prefix: `GameClient.ReportError(ClientNetError, ushort, ushort, ushort)`
- Transpiler: `ClientEntityEventManager.Read(ServerNetSegment, IReadMessage, float)`

The client helper selects only ClientNetError numeric values **0 or 1**. For those selected missing-entity/event errors it advances `lastReceivedID`, queues one warning, and changes the specific event-reader error-return path so parsing can continue.

Server exact patch:
- Prefix: `GameServer.HandleClientError(IReadMessage, Client)`

If the first error byte is neither 0 nor 1, the code restores the original bit position and returns control to vanilla handling. Only 0/1 are drained and suppressed. This is therefore a narrow fail-soft network/entity-event intervention rather than blanket exception swallowing.

Localization blocker:
- warning modal is hard-coded English in the DLL;
- it contains diagnostic prose, `open console`, and a profane dismiss button;
- no TextManager localization surface exists, so an XML-only CN delta cannot close it.

Decision: **OPTIONAL_TEST_STABILITY_CN_BLOCKED**. Dedicated runtime is being tested separately in `QYZ_TEST_MISSING_NO_QOL_V1.xml`; Windows reproduction and code-level localization/UX remain required before Chinese-first MAIN promotion.

Full patch audit: `MISSING_NO_DEEP_AUDIT_V1.md`.

## 3573721556 — Hide Your Items / Cloaker

Actual package:
- one `Cloaker` item with a one-slot contained-item UI;
- two buttons make the contained item's SpriteColor/InventoryIconColor transparent or restore it;
- four custom text keys with native Simplified-Chinese equivalents;
- no Lua/C#/DLL.

A read-only scan of the current installed Workshop XML set found **0 occurrences of `Cloaker`**, so no collision with the user's current installed set was found.

Decision: **OPTIONAL_TEST_LOW_PRIORITY_COSMETIC_CN**. Technically small and clean, but global value is too low for the recommended staging stack.

## Remaining Wave9 decisions

### Soundproof Walls 2.0
The actual current package confirms subsystem scale: 49 files, six DLLs and a full audio/immersion implementation. It is valuable but belongs a dedicated audio profile rather than the low-interference default QOL lane.

Decision: **OPTIONAL_MAJOR_AUDIO_PROFILE_NOT_DEFAULT_QOL**.

### Enhanced Immersion (Zoom only)
Actual package is tiny but still patches camera/zoom behavior and is declared against 1.11.5.0. Camera-state/resolution behavior is subjective and not a core information/interaction gap.

Decision: **HOLD_DEFAULT_CAMERA_RISK**.

### Better Charging
Actual package owns four common vanilla charging/battery item definitions. Its convenience changes resource/power/charging semantics and therefore belongs gameplay/balance rather than default UI/QOL.

Decision: **OPTIONAL_GAMEPLAY_BALANCE_NOT_DEFAULT_QOL**.

### Traumatic Presence
Actual package carries seven DLLs plus Discord/Steam presence dependencies and English-only configuration/text. It provides no core campaign-control benefit.

Decision: **HOLD_DEFAULT_EXTERNAL_PRESENCE**.

### Sandbox Menu
Actual package is well localized, including Simplified Chinese, but exposes broad sandbox/admin/GM controls through 42 files and multiple Lua hooks.

Decision: **HOLD_DEFAULT_DEBUG_SANDBOX**; retain only for dedicated testing/admin profiles.

### In Game Character Customizer
Actual current package is **1.4.1 / 1.15.34.1** and ships client/server C# source with no content definitions/Overrides. It is technically current, but it changes multiplayer character-appearance/permission workflow rather than low-interference campaign QOL.

The server-side audit found default `CurrentCrew`, explicit admin-only `AnyCrew`, and validation of names, head presets/tags, traits and attachment indices. A client-only CN companion now maps **17 hard-coded UI literals across four methods**. Its .NET 8 build passed with 0 errors; a Harmony fixture harness matched all four maps, registered 4 transpilers and removed all 4 on Dispose.

Decision: **OPTIONAL_MAJOR_COSMETIC_PROFILE_CN_PATCH_HARNESS_PASS_CLIENT_GATE**. Actual in-game UI acceptance remains pending. Full source/permission/CN audit: `QOL_CHARACTER_CUSTOMIZER_CN_AUDIT_V1.md`.

## Wave9 outcome

No Wave9 root is added to `QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml`.

Two Wave9 candidates now have isolated technical profiles without entering recommended default staging: **Missing No** (stability/fail-soft) and **In Game Character Customizer** (major cosmetic/permission workflow). Missing No has a current-client compatibility replacement and Harmony harness; Character Customizer has a four-method CN UI companion and fixture harness.

The recommended staging remains focused on BetterHealthUI, ConditionBars Fixed, Remove GUI Restrictions, QuickInventoryKeys, All Jobs Lua, Medical Icons, More Orders, Press R and Simple Scannable Plants.
