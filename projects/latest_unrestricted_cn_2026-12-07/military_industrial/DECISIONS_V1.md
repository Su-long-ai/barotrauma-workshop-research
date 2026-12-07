# Military-industrial decisions V1

Branch: `agent/military-industrial-2026-12-08`

## Current route topology

**MAIN**
- Enhanced Armaments 1.45 remains the base armory.
- S.A.F.S is promoted to MAIN extension. Current Workshop payload: 51 items, 11 Repairable components, native Simplified Chinese, no Lua/C# dependency, zero exact EA Item-ID overlap, zero exact EA Override-target overlap. Isolated and EA-pair current 1.15.34.1 Dedicated Server profiles both pass.
- BetterFabricatorUI remains industrial support rather than armament content.

**OPTIONAL promoted / technically cleared**
- Tidebreaker Arsenals is structurally and runtime-cleared: 117 items, 75 weapon-like, 46 ammo-like, 94 fabricable, zero exact EA Item-ID/Override-target overlap; isolated, EA pair and EK-Remastered pair all pass. It stays OPTIONAL because the current main package has no localization and the third-party CN replacement is older than the current main build.
- Ammo Storage is recommended OPTIONAL logistics: seven focused items, zero exact EA structural overlap, EA pair runtime pass. Physical rack fit and long-campaign upgrade behavior remain client/editor gates.
- FFE is the highest-value EA-native expansion but remains `OPTIONAL_HIGH_VALUE_CN_GATE`: 112 items, 61 weapon-like, EA+FFE startup passes, and its 3 shared Job Overrides are consistent with being an EA extension. However, current native Simplified Chinese directly covers only 38/112 current item names+descriptions versus English 103/112, so it does not meet this project's Chinese-first MAIN bar yet.
- Deep sea Warfare is `OPTIONAL_CN_GATE`: 445 items, 277 weapon-like, 257 fabricable, zero exact EA Item-ID/Override-target collision, and EA pair startup passes. A separate Chinese patch is discoverable, but exact current parity is not yet established.
- Anomalous Artefacts is `OPTIONAL_SCOPE_CN_GATE`: 235 items, zero exact EA Item-ID/Override collision, EA pair startup passes. Native package is English-only; the EA Chinese patch states that Anomalous is supported and is under exact tag/item audit.

**HOLD / isolated**
- Deep Diving Armory stays `HOLD_RUNTIME_BLOCKED`. Current Workshop 0.5.205 is exact 1.15.34.1 and has strong native Chinese (direct names 1062/1198; descriptions 885/1198), but its required VCE 2.1.0 fails on a fresh 1.15.34.1 server. Supplying the missing official Immutable 9 assembly removes the first error and exposes a second binary API mismatch: `Field not found: Barotrauma.ItemPrefab.tags`. DDA also shares seven Job Override targets with EA and replaces broader job/location/outpost-generation roots.
- Animated Arms startup with EA passes, and its Simplified-Chinese item-name coverage is close to English, but it remains `HOLD_SYSTEMIC`: 2,842 concrete Override target rows, six shared EA Job Overrides, 8 C# source files and 55 Lua files make it a whole-combat layer rather than a neutral add-on.
- Spicetrauma Immersive Ammunition startup with EA passes but remains `HOLD_DUPLICATE`: no Simplified Chinese and it semantically competes for the same ammunition/magazine behavior.
- EK Armory/Gunnery/Utilities/Dockyard remain a proven alternative ecosystem; Tidebreaker is validated on top. EK Definitive stays mutually exclusive with the Remastered route.
- Combat Overhaul Legacy remains a whole-combat alternative, not an additive EA layer.

## Evidence standard

Promotion requires current Workshop payload parsing, exact identifier/Override comparison, fabrication/deconstruction/store extraction, language coverage inspection, and current 1.15.34.1 Dedicated Server startup. A headless startup PASS is deliberately not treated as proof of client visuals, AI behavior, physical sub fit, economy balance or long-campaign safety.
