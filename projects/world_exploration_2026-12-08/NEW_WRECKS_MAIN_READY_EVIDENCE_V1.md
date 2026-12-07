# New Wrecks MAIN_READY evidence V1

Target: Barotrauma 1.15.34.1.

## Decision

**New Wrecks + Movable and Sellable Wrecks + Workshop LuaCs + QYZ New Wrecks CN Runtime is now MAIN_READY.**

This is stronger than the previous MAIN_TRIAL state, but it is intentionally not yet called unconditional MAIN because two narrow gameplay proofs remain:
1. a generated New Wrecks target wreck must be observed in a real round and the runtime label patch must show an actual positive hit;
2. M&S move/recover/sell interaction still needs a real interactive client or an equivalent faithful gameplay harness.

## Closed gates

### Static / semantic
- no modeled top-level conflict with the selected world baseline;
- the two New Wrecks ↔ M&S shared docking definitions are intentional:
  - dockingportwrecked byte-identical;
  - dockinghatchwrecked identical after whitespace normalization;
- Derelicts' real thalamusbrain1 conflict remains isolated outside this profile.

### Current server / Lua
Authoritative current runtime:
- Dedicated Server 1.15.34.1;
- Workshop LuaCs 1.0.122;
- New Wrecks loads;
- Movable and Sellable Wrecks loads;
- M&S InternalsAwareAssembly compiles and activates;
- M&S movablewrecks.lua / sellablewrecks.lua / unlockedwrecks.lua execute;
- no severe startup/content/Lua errors.

### Chinese visible-text closure
Support package:
- generated_support/QYZ_New_Wrecks_CN_Runtime_1.0

Static gate:
- 10/10 unique wreck-description localization keys present;
- 26/26 confirmed high-value ItemLabel mappings present;
- exact submarine-name scoping present;
- roundStart hook present;
- item.created hook present;
- zero validator errors.

Current runtime gate 47894890045:
- server 1.15.34.1 started;
- Workshop LuaCs loaded;
- QYZ New Wrecks CN runtime script loaded;
- New Wrecks loaded;
- M&S C# compiled;
- zero severe errors.

The original .sub files intentionally still contain English literals; closure is provided by native Submarine.Description localization and exact Lua ItemLabel runtime replacement. A raw-byte .sub scanner must therefore be support-aware rather than expecting source strings to disappear.

### Fresh campaign / round / save
ConPTY campaign run 47894775539:
- current server 1.15.34.1;
- fresh campaign wizard answered automatically;
- Campaign started!;
- current location created;
- initial round started;
- campaigninfo remained valid after round end;
- qyz-world-ci.save created successfully.

Save artifact:
- size: 82,522 bytes
- SHA-256: D5ECA2D4C05D3AE3969D8E348AD94A4AF3561E31775D2EA1A43D5C469F1A786C

The same run loaded the CN support and invoked roundStart. ItemLabel patched count was 0 because that initial campaign level did not instantiate a mapped New Wrecks target wreck, not because the support hook failed.

## Current profile

profiles/QYZ_WORLD_MAIN_READY_V5.xml

This profile is the preferred world candidate for the next integrated build over MAIN V3 / MAIN_TRIAL V4.

## Remaining narrow gates

- deterministic multi-seed wreck-generation matrix: currently running;
- positive runtime ItemLabel hit on a generated mapped New Wrecks wreck;
- M&S recover/move/sell interaction;
- full cross-level progression with a living client (server campaign transition intentionally checks for a connected living client, so a no-client harness should not fake this).
