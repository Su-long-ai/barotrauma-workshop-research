# OPTIONAL_SALVAGE_V1 — New Wrecks + Movable/Sellable Wrecks

This profile is **not** WORLD MAIN. It keeps the salvage/move/sale layer separate from the independently proven New Wrecks content-only path.

## Exact relationship
- Base: `QYZ_WORLD_MAIN_V6.xml`.
- Added only: Workshop **2772926011 Movable and Sellable Wrecks**, after New Wrecks.
- New Wrecks remains independently usable and must never list M&S as a required dependency.
- Promotion of this profile applies to **M&S active gameplay**, not to New Wrecks itself.

## Existing reusable evidence
- Current Barotrauma 1.15.34.1 + current Workshop LuaCs + New Wrecks + M&S startup: Actions **47884668833**.
  - server started;
  - severe startup/content errors = 0;
  - M&S assembly compiled;
  - `movablewrecks.lua`, `sellablewrecks.lua`, `unlockedwrecks.lua` executed.
- API/state-mutation surface audit: Actions **47897108831**.
- New Wrecks content-only campaign/save-reload and natural-generation evidence is tracked separately and is not duplicated here.

## Remaining gates
- G3/G4: actual wreck move/recovery/sale state mutation through the intended gameplay path.
- G5: save/reload after an M&S mutation.
- G6: A -> B -> reload -> depart B while salvage state remains coherent.
- G7: repeated lifecycle and multiplayer synchronization.
- Client gate: interaction/UI/input plus a connected multiplayer synchronization case.

Cloud work continues on package/API/save/lifecycle scaffolding. Steps that fundamentally require a connected client are labelled `LOCAL_GATE_CONNECTED_CLIENT_REQUIRED` instead of being simulated and overclaimed.
