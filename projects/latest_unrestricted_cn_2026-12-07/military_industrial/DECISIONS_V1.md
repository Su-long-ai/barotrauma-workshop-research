# Military-industrial decisions V1

Branch: `agent/military-industrial-2026-12-08`

## Current route topology

**MAIN V1**
- Enhanced Armaments 1.45 remains the base armory.
- S.A.F.S remains the powered-infantry/exosuit MAIN extension.
- AdvancedArmor is promoted into the MAIN V1 protection layer after exact 1.15.34.1 static 0/0 collision evidence and EA+SAFS+AdvancedArmor runtime PASS.
- Ssparky's Gunnery is promoted into the MAIN V1 ship-gunnery layer after EA and EK runtime PASS and 0/0 exact collision evidence against EA/EK Gunnery/Tidebreaker.
- Ammo Storage is promoted into the MAIN V1 logistics layer.
- The full EA+SAFS+AdvancedArmor+Ssparky+Ammo Storage composition passes current 1.15.34.1 Dedicated Server strict startup with 0 material errors and has 639 combined unique top-level item IDs with no cross-package duplicate IDs or shared concrete Override targets.

S.A.F.S evidence: Current Workshop payload: 51 items, 11 Repairable components, native Simplified Chinese, no Lua/C# dependency, zero exact EA Item-ID overlap, zero exact EA Override-target overlap. Isolated and EA-pair current 1.15.34.1 Dedicated Server profiles both pass.
- BetterFabricatorUI remains industrial support rather than armament content.

**OPTIONAL promoted / technically cleared**
- Tidebreaker Arsenals is structurally and runtime-cleared: 117 items, 75 weapon-like, 46 ammo-like, 94 fabricable, zero exact EA Item-ID/Override-target overlap; isolated, EA pair and EK-Remastered pair all pass. **Chinese is the blocker**: the current replacement package only gives direct Chinese name/description coverage to 44/117 current items (41 both) and its embedded package metadata is 1.0.45 / game 1.12.7.0, while the main package is 1.0.59 / 1.15.34.1. Treat it as OPTIONAL_ENGLISH / HOLD_CN rather than Chinese-ready.
- Ammo Storage is recommended OPTIONAL logistics: seven focused items, zero exact EA structural overlap, EA pair runtime pass. Physical rack fit and long-campaign upgrade behavior remain client/editor gates.
- FFE is the highest-value EA-native expansion but remains `OPTIONAL_HIGH_VALUE_CN_GATE`: 112 items, 61 weapon-like, EA+FFE startup passes, and its 3 shared Job Overrides are consistent with being an EA extension. Native Simplified Chinese directly covers only 38/112 current item names+descriptions versus English 103/112; the current EA Chinese patch adds **0/112** FFE item coverage. It therefore does not meet this project's Chinese-first MAIN bar yet.
- Deep sea Warfare is `OPTIONAL_CN_GATE`: 445 items, 277 weapon-like, 257 fabricable, zero exact EA Item-ID/Override-target collision, and EA pair startup passes. A separate Chinese patch is discoverable, but exact current parity is not yet established.
- Anomalous Artefacts is `OPTIONAL_SCOPE_CN_GATE`: 235 items, zero exact EA Item-ID/Override collision, EA pair startup passes. Native package is English-only. Exact payload audit shows the current EA Chinese patch covers **0/235** current Anomalous item IDs despite older Workshop prose claiming Anomalous support, so the current split package is not Chinese-ready.

**HOLD / isolated**
- Deep Diving Armory stays `HOLD_RUNTIME_BLOCKED`. Current Workshop 0.5.205 is exact 1.15.34.1 and has strong native Chinese (direct names 1062/1198; descriptions 885/1198), but its required VCE 2.1.0 fails on a fresh 1.15.34.1 server. Supplying the missing official Immutable 9 assembly removes the first error and exposes a second binary API mismatch: `Field not found: Barotrauma.ItemPrefab.tags`. DDA also shares seven Job Override targets with EA and replaces broader job/location/outpost-generation roots.
- Animated Arms startup with EA passes, and its Simplified-Chinese item-name coverage is close to English, but it remains `HOLD_SYSTEMIC`: 2,842 concrete Override target rows, six shared EA Job Overrides, 8 C# source files and 55 Lua files make it a whole-combat layer rather than a neutral add-on.
- Spicetrauma Immersive Ammunition startup with EA passes but remains `HOLD_DUPLICATE`: no Simplified Chinese and it semantically competes for the same ammunition/magazine behavior.
- EK Armory/Gunnery/Utilities/Dockyard remain a proven alternative ecosystem; Tidebreaker is validated on top. EK Definitive stays mutually exclusive with the Remastered route.
- Combat Overhaul Legacy remains a whole-combat alternative, not an additive EA layer.

## Evidence standard

Promotion requires current Workshop payload parsing, exact identifier/Override comparison, fabrication/deconstruction/store extraction, language coverage inspection, and current 1.15.34.1 Dedicated Server startup. A headless startup PASS is deliberately not treated as proof of client visuals, AI behavior, physical sub fit, economy balance or long-campaign safety.

## Second-wave static frontier

- **Ssparky's Gunnery** is the strongest current turret/gunnery supplement candidate: 119 items, 89 weapon-like, 72 ammo-like, no code and no Override targets. It has 0 exact Item-ID/Override overlap with EA, EK Gunnery and Tidebreaker. Native Simplified Chinese directly covers 89/119 item names+descriptions; the 30 uncovered IDs are overwhelmingly wrecked loaders/racks, blueprints and other helper prefabs. Runtime on EA and EK routes is running.
- **先进装甲 AdvancedArmor** is the strongest protection-system candidate: exact 1.15.34.1, 38 armor definitions, 0 Override targets, 0 exact overlap with EA and SAFS. Native Simplified Chinese covers 33/38 names+descriptions; the five uncovered IDs are all hidden durability helpers. It uses managed client/server/core DLLs, so runtime plus client mechanical acceptance is required before MAIN promotion.
- **VGM** has excellent Chinese coverage (37/38) and 0 exact EA Item/Override collision, but its purpose is semantic modification of vanilla guns/attachments. Keep it niche until runtime and actual weapon-behavior checks.
- **Ursa Industry** and **PolyCorp** are structurally additive (EA 0/0), but Chinese coverage is partial and power/balance value must beat overlap with EA/SAFS/Tide.
- **LeCrazyy's Item Variety** is HOLD_CN/high-overlap: no Simplified Chinese and one exact shared EA Override target.
- **Unusual Guns** is HOLD_CONFLICT despite its compatibility claim: the current payload contains 774 direct Override targets and shares **44 exact Override targets with EA**.
