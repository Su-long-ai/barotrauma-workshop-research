# Wave 3 decisions — world / missions / exploration

Cloud run **47877574827** downloaded and parsed all **19/19** third-wave root candidates.

## Highest-value discovery

### Europa Ember（BETA） — EXPERIMENTAL_MAJOR

Actual package:
- 450 files / 98.24 MiB
- filelist header 1.15.33.2
- 274 top-level definitions
- 8 Override roots
- 486 English vs 488 Simplified-Chinese localization entries
- content reaches missions, location types, 12 outpost modules, NPC sets, random events, non-player submarines and a large armament/story surface.

This is not a small additive pack. Treat it as a **major alternate world/story/armament ecosystem**. It gets an isolated profile and cross-audit against T.S.M, Enhanced Armaments, Barotraumatic and DynamicEuropa rather than being stacked into MAIN.

A dedicated Europa Ember × DynamicEuropa compatibility patch exists publicly, so a DE stress branch is possible later, but DE's current Home & Harbor blocker still applies.

## Keep / hand off

- **AbyssalAtmosphere** — OPTIONAL_CROSS_LANE. Exact 1.15.34.1 package header and current DLC support; 0 overrides. It is an audio/environment QOL system, requires LuaCs, and dedicated-server synchronization is still unverified, so world lane only records it and hands it to QOL/performance.
- **Europa Survey PDA** — OPTIONAL_CROSS_LANE. Current 1.15.33.2 package, useful wreck/ruin/cave/outpost mapping, but it is client-C# QOL with an external executable rather than world content.
- **NTCS Mission Expansion** — OPTIONAL_CROSS_LANE. Current small mission pack, but hard dependency on Neurotrauma CS makes it a medical ecosystem extension.
- **Submarine Warfare Dynamic Europa** — EXPERIMENTAL_SUPPORT only if the hostile-ecology Submarine Warfare route is selected.

## HOLD / superseded

- **Enhanced Armaments DynamicEuropa Patch Fix 3371111639** — superseded. Its own author now says it is no longer relevant and points users to maintained **3588062852**. Do not combine the two.
- **Undersea Horrors Mission Edition** — HOLD_REDUNDANT while Barotraumatic is baseline: its own page says some missions were extracted from Barotraumatic. It remains a possible BT-free alternate profile.
- **RAID (Outposts)** — HOLD; upstream is waiting for DLC repair and public reports note Lua breakage.
- **Wreck Corpses [Ru En]** — HOLD: Steam currently marks it incompatible; V2 also proves it competes with the original on overridden Skeleton1/SkeletonDive.
- **Wreck Corpses original** — HOLD_SUPERSEDED.
- **[BOS] Beacons / AeonBeaconStations / Timid's Beacon Stations** — statically clean additive packs but legacy and redundant versus maintained ADV / Beacons Extended / optional modern alternatives.
- **project shipwrecks** — 22 zero-override wrecks, but ancient 0.18.15.1 header and no advantage over New Wrecks/BOS/Ssparky.
- **Europan Pastimes** — English-only outpost minigames; cross-lane immersion, not Chinese world baseline.
- **DE Outpost Destruction** — HOLD; stale and current reports say broken.
- **DE EW2 mini patch** — support-only for an EW2 route, not current baseline.
- **Easy Outposts** — old binary QOL, six DLLs; no reason to put runtime risk into world content.
- **Auto-Doors for Outposts** — old and uses three broad outpost/event Override roots for a convenience feature.

## Collision result

The only third-wave internal top-level collision is the two Wreck Corpses variants:
- Skeleton1
- SkeletonDive

Both are override-mediated. They are alternatives, never a stack.
