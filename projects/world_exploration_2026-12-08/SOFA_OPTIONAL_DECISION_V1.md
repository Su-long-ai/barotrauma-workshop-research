# SOFA'S WRECKS Optional Decision V1

Root: **2497415213 — SOFA'S WRECKS**  
Target: Barotrauma 1.15.34.1  
Decision: **OPTIONAL_WRECK_STATIONS**

## Why it survives

SOFA adds a qualitatively different wreck family rather than another near-duplicate set of vanilla submarines:
- 20 parsed station/beacon-style wreck `.sub` files;
- zero internal-name overlap with New Wrecks;
- zero XML Override nodes;
- zero Lua/C#/DLL runtime code;
- no dependency closure;
- the global visible-text scanner found no unresolved player-facing prose/labels beyond technical root `.sub` names.

## Current runtime evidence

Workflow **47973134952** on MAIN V6:
- Dedicated Server 1.15.34.1;
- New Wrecks loaded;
- SOFA loaded;
- M&S absent;
- LuaCs and QYZ New Wrecks CN support loaded;
- **8/8 real rounds started**;
- natural SOFA wrecks observed, including Station17, Station15, Station18, Station11, Station8 and BeaconStation wrecks;
- dependency errors: 0;
- severe errors: 0.

Evidence: `cloud_sofa_optional/SOFA_RUNTIME.json`.

## Why optional rather than MAIN

MAIN V6 already has a large New Wrecks pool. SOFA adds useful station-style variety but is not required for the default world experience. Keeping it optional avoids forcing extra wreck density into every campaign.

## Profile

`profiles/QYZ_WORLD_SOFA_OPTIONAL_V1.xml`

This is MAIN V6 + SOFA only. It does not pull M&S back into the default architecture.
