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


## Current Workshop caution

Fresh public Workshop state on 2026-12-08 still marks both New Wrecks (2184257427) and Movable and Sellable Wrecks (2772926011) as incompatible with Barotrauma.

This does not erase the stronger direct evidence above: the selected stack loads and creates a fresh 1.15.34.1 campaign successfully. It does mean the remaining interaction gate is material rather than ceremonial.

For M&S specifically:
- upstream change notes fixed the new game version on Nov 27;
- multiplayer/hooks fixes landed Dec 1;
- wreck-recovery / multi-hook fixes landed Dec 6;
- the author is still responding to same-day reports where wreck connection can succeed but movement fails.

Therefore MAIN_READY is the correct level: runtime/campaign proven, but recover/move/sell client interaction and synchronization still require evidence before unconditional MAIN.


## Natural wreck generation and positive translation hit

Run **47895505137** executed eight deterministic real rounds on Dedicated Server 1.15.34.1 with the selected MAIN_READY content stack plus a CI-only observation probe.

Result:
- 8/8 rounds reached `Round started.`;
- zero severe content/Lua errors;
- one round naturally instantiated New Wrecks target `Structure_Wrecked`;
- the probe observed its real ItemLabel;
- the production CN support reported `[QYZ New Wrecks CN] patched ItemLabel count=1` in that same round.

Therefore both of these gates are closed:
1. New Wrecks content is actually eligible for real round generation under the selected stack;
2. the exact runtime ItemLabel translation path has produced a positive hit on a real generated New Wrecks submarine.

The probe's generic wreck-type counter showed zero because `SubmarineInfo.Type` does not stringify as a useful "wreck" discriminator for this case; target identification is by the actual New Wrecks internal submarine name and is the stronger signal.
