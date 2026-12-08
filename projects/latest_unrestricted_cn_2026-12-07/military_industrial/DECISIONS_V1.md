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
- Tidebreaker Arsenals is structurally, runtime and language-cleared as a high-end OPTIONAL tier: 117 items, zero exact EA Item-ID/Override overlap, isolated/EA/EK routes pass, and QYZ Tidebreaker CN Delta 1.0.59 closes current English-visible item text to 0 missing. The stale 1.0.45 replacement package is not part of the current route.
- Ammo Storage is recommended OPTIONAL logistics: seven focused items, zero exact EA structural overlap, EA pair runtime pass. Physical rack fit and long-campaign upgrade behavior remain client/editor gates.
- FFE remains the highest-value EA-native expansion and is now `OPTIONAL_HIGH_VALUE_CN`: 112 items, EA+FFE runtime passes, its 3 shared Job Overrides are intentional extension points, and QYZ FFE CN Delta 1.6.12 closes the prior visible-language deficit to 0 current missing items.
- Deep sea Warfare is `OPTIONAL_CN_GATE`: 445 items, 277 weapon-like, 257 fabricable, zero exact EA Item-ID/Override-target collision, and EA pair startup passes. A separate Chinese patch is discoverable, but exact current parity is not yet established.
- Anomalous Artefacts is `OPTIONAL_SCOPE_CN_GATE`: 235 items, zero exact EA Item-ID/Override collision, EA pair startup passes. Native package is English-only. Exact payload audit shows the current EA Chinese patch covers **0/235** current Anomalous item IDs despite older Workshop prose claiming Anomalous support, so the current split package is not Chinese-ready.

**HOLD / isolated**
- Deep Diving Armory stock Workshop route stays `HOLD_RUNTIME_BLOCKED`. The pinned-source VCE successor is now `COMPAT_CANDIDATE_ISOLATED`: Windows current-server startup PASS, Linux current-server real-round PASS with no external DLL staging, and Windows Client VCE build PASS. It still stays outside EA MAIN because of broad seven-Job/world-generation/economy ownership; graphical client gameplay remains the deployment acceptance gate.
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


### Successor support decisions

- `QYZ SAFS Hide Effect Fix 1.15.34.1` and `QYZ AdvancedArmor Repair Tag Bridge 1.15.34.1` are promoted to military MAIN/Expanded support after both profiles pass real-round regression with 0 target warnings/errors.
- `QYZ Hostile Military Bridge V1` is `OPTIONAL_CROSSROUTE_READY`: real-round validated with and without Adaptive AI; it intentionally changes enemy equipment progression and therefore stays outside default military MAIN.
- The EA depleted-fuel SMG six-amount fix is semantically validated but **not deployed** by mutating Workshop files because that breaks EA expected hash. Keep it as an upstream/minimal patch proposal.
- DDA stock VCE and DDA source-compat are separate decisions: do not rewrite stock failure history into a pass. The source-compat route may advance only through its isolated profile after Linux real-round/client gates.
- Fleet and military remain mostly parallel by default. Guanwai is technically compatible through a real round; new armaments are not claimed as automatically mounted.


### DDA rebuilt-source route

- Do not distribute a hand-patched stock DLL. Rebuild from the pinned upstream VCE source in CI.
- Server targets use 1.15.33.2 publicized refs + Immutable8; the Windows Client target uses the client-required Immutable9.
- Effective config priority must place DDA/dependents before Gunsmith/VCE so dependencies load first under Barotrauma's reverse effective resolution.
- Linux real-round evidence proves the order-only solution works without copying VCE into DDA or the server app base.
- Status is an isolated alternate route, not permission to stack DDA onto EA/FFE/Tide.
