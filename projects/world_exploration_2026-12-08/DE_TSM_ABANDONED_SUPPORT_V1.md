# DynamicEuropa × T.S.M abandoned-site support audit V1

Target: Barotrauma 1.15.34.1.  
Cloud run: 47883318562.

## Packages audited

- DynamicEuropa — 2532991202
- T.S.M MISSIONS — 2852411866
- DE更多废站，更慢的巢穴感染（问君兼容） — 3534180530
- generic non-TSM variant — 3409218319

All four packages downloaded and parsed successfully.

## Decision

### 3534180530 — EXPERIMENTAL_SUPPORT preferred for a future DE + T.S.M route

Actual package:
- 86 files / 3.08 MiB
- modversion 1.0.17
- stale filelist gameversion 1.13.4.0
- 23 Override roots
- 59 outpost modules
- location types, cave generation, ruin config, outpost config, NPC set, mission and random event content
- 6,473 Simplified-Chinese localization entries

Public behavior:
- forces roughly 5–8 abandoned sites per map;
- slows/rebalances lair expansion;
- adds Alien Ruin as a dockable/explorable location instead of heavy route-level ruin generation;
- explicitly carries T.S.M-site behavior.

This is a substantive world-generation patch, not cosmetic support.

It shares only one modeled top-level identifier with DynamicEuropa: `de_nuclearbomb`, under Override. It has no modeled top-level collision with T.S.M itself in the current V2 scan.

A public T.S.M NPC prefab warning (`gunner_Passive`) has been reported; the author stated that warning did not affect play. Treat this as a runtime observation target, not as a proven safe condition.

### 3409218319 — EXPERIMENTAL_SUPPORT alternate for DE without T.S.M

- 84 files / 2.96 MiB
- modversion 1.23
- stale filelist gameversion 1.12.6.2
- 21 Override roots
- same 59-module alien outpost family
- no T.S.M NPC set / mission integration

Its own page says it no longer requires T.S.M and explicitly points T.S.M users to 3534180530.

## Mutual exclusion

The two variants share:
- `de_nuclearbomb`
- `alienoutpost_spawn_enemy`

Both are Override-involved. They are alternatives, never a stack.

## Hard blocker

DynamicEuropa itself is still marked by upstream as not yet compatible with the current DLC. Therefore neither variant can promote a DE route into MAIN. They only refine the isolated fresh-save DE test route.

## Future DE + T.S.M test profile

When DynamicEuropa's DLC blocker closes, prefer:
1. 3534180530 T.S.M-compatible abandoned-site/alien-ruin layer
2. T.S.M
3. DynamicEuropa

Then validate map generation, T.S.M site survival/destruction, `gunner_Passive` warnings, alien-ruin docking, mission availability and save/reload in a fresh disposable campaign before any persistent use.
