# Military-industrial route — V1 working state

Branch: `agent/military-industrial-2026-12-08`

## Baseline

Enhanced Armaments 1.45 remains the reference baseline because the existing project already has exact 1.15.34.1 metadata, runtime evidence in the accepted neutral route, and complete current Simplified-Chinese closure. The objective is not to replace it merely because another pack has more items; additions or alternatives must increase total ecosystem value after collision, economy, language and runtime costs.

## First decision frontier

- **MAIN:** Enhanced Armaments.
- **MAIN candidate:** S.A.F.S, because its exosuit/repair/nanochip niche is unusually distinct and it intentionally avoids Lua.
- **OPTIONAL candidates:** Tidebreaker Arsenals, EK Utilities/Dockyard, Anomalous Artefacts.
- **ISOLATED alternatives:** Deep Diving Armory, EK Armory/Gunnery Remastered route, EK Definitive, Combat Overhaul Legacy.
- **HOLD:** EK Turret Vanilla Rework when any EK suite is active; DDA Supporter Pack stays coupled to the DDA test route.

These labels are provisional promotion states, not final compatibility claims.

## DDA source audit

A reproducible GitHub Actions audit clones `Sherdrom/Deep-Diving-Armory` and parses the current source rather than relying on Workshop prose. The first run found:
- source package 0.5.197, declared gameversion 1.15.33.2;
- 357 registered files / 334 registered XML entries, with no truly missing registered paths;
- 1,296 unique top-level item identifiers with no duplicate identifiers inside DDA;
- 928 Weapon-category / 246 Equipment-category prefabs; corrected heuristic finds 945 weapon-like, 493 ammo-like and 167 armor/suit-like prefabs;
- 1,921 fabrication ingredient edges and 634 deconstruction edges; 708 items are fabricable and 719 deconstructable;
- 1,547 store-price rows across 8 named stores; 399 items expose Upgrade components and 3 expose Repairable components;
- 67 C# source files and 239 Lua files;
- four real case-sensitive manifest mismatches (NPC path, Chinese localization path and two OGG paths), which are a Linux portability risk even though Windows is normally case-insensitive.

The source audit is intentionally isolated from the live game and does not alter the user's active configuration.

## Next promotion gates

1. Use the corrected DDA source audit to close player-visible Chinese and Linux/runtime portability; direct Gunsmith/config localization identifier parity is already exact.
2. Extract current Tidebreaker/S.A.F.S static catalogs (Workshop payload when available, or reproducible source if public).
3. Build pairwise identifier/Override/economy comparisons: EA+SAFS, EA+Tidebreaker, then EA+DDA.
4. Promote only combinations that survive isolated and pairwise runtime profiles.
5. Continue into high-value supplements (ammo logistics, repair/manufacturing, shop economy) after the major route topology is stable.
