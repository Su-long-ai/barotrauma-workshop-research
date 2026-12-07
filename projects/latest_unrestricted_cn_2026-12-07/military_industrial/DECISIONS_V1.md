# Military-industrial decisions V1

Branch: `agent/military-industrial-2026-12-08`

## Current route topology

**MAIN baseline**
- Enhanced Armaments 1.45 remains the base armory.
- S.A.F.S is promoted to MAIN extension: the current payload has 51 item prefabs, 11 Repairable components, native Simplified Chinese, no Lua, zero exact EA Item-ID overlap, zero exact EA Override-target overlap, and both isolated and EA-pair Dedicated Server startup passed on Barotrauma 1.15.34.1.

**OPTIONAL promoted**
- Tidebreaker Arsenals: current package 1.0.59 / game 1.15.34.1; 117 items, 75 weapon-like, 46 ammo-like, 94 fabricable; zero exact EA Item-ID/Override-target overlap. Isolated, EA-pair and EK-Remastered-pair runtime profiles all passed. Keep OPTIONAL rather than MAIN until the third-party Simplified-Chinese replacement is re-audited against the Dec 3 main-mod update.
- Ammo Storage: seven focused storage items; zero exact EA structural overlap and EA pair runtime pass. Recommended logistics layer; physical rack fit/submarine-upgrade behavior still needs client/editor validation.

**High-value next promotion frontier**
- Enhanced Armaments Fuel for the Fire Expansion (FFE): current 1.6.12 / 1.15.34.1 package, 112 items, 61 weapon-like, 64 fabricable, 3 intentional Job Override overlaps with EA, and a Simplified-Chinese text file. It is the highest-value EA-native extension candidate. Dedicated-server pair runtime and exact CN item coverage are running.
- Deep sea Warfare: current 1.1.39 / 1.15.34.1 package, 445 items, 277 weapon-like, 257 fabricable, zero exact EA Item-ID/Override collision. Main blocker is verified Simplified-Chinese coverage, not structural compatibility.
- Anomalous Artefacts: 235 items and zero exact EA Item-ID/Override collision. It is a standalone former EA sub-mod and is more world/exploration-facing than core military content, so it stays optional unless its runtime and language gates justify it.

**HOLD / isolated**
- Deep Diving Armory: current Workshop 0.5.205 is exact 1.15.34.1 and newer than its public source snapshot, but fresh Dedicated Server startup currently fails through VCE. The current VCE 2.1.0 Windows server assembly references `System.Collections.Immutable, Version=9.0.0.0`; the fresh server run cannot resolve that assembly. DDA also overlaps EA on seven Job override targets and replaces job/location/outpost-generation roots, so fixing the dependency alone does not make it a safe MAIN stack member.
- Animated Arms: current package has Simplified Chinese, but it is a total combat-mechanics layer with 2,842 direct Override target rows and six shared EA Job overrides. Keep HOLD unless runtime and client-AI behavior prove strong enough to justify whole-route replacement value.
- Spicetrauma - Immersive Ammunition: functionally overlaps ammunition quality/deconstruction definitions and its author explicitly describes precedence interactions with EA. Keep route-specific/HOLD rather than stacking by default.
- EK Armory/Gunnery/Utilities/Dockyard remain a proven alternative ecosystem; Tidebreaker is now validated on top of that route. EK Definitive stays mutually exclusive with the Remastered-suite route.
- Combat Overhaul Legacy remains an isolated whole-combat alternative, not an additive EA layer.

## Evidence standard

A package is not promoted on Workshop prose alone. The current process requires current Workshop payload parsing, identifier/Override comparison, recipe/store/economy extraction, language inspection, and current 1.15.34.1 Dedicated Server startup. Client visual balance, AI interaction and long-campaign behavior are separately tracked gates and are not claimed by server startup.
