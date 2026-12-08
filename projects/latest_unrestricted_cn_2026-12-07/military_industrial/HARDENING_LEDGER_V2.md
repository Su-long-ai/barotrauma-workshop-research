# Military Industrial Hardening Ledger V2

Status date: 2026-12-08
Branch: `agent/military-industrial-2026-12-08`

This is the durable successor/hardening ledger after MAIN V1 and expanded OPTIONAL V1 closure. It records only evidence-backed current state and does not reopen generic candidate search.

## Stable baseline

- MAIN V1: EA + SAFS + AdvancedArmor + Ssparky's Gunnery + Ammo Storage.
- Expanded OPTIONAL V1: MAIN + FFE + Tidebreaker + current local CN deltas.
- Expanded package runtime: PASS.
- Expanded + TSM Guanwai real round-start: PASS.
- FFE/Tide CN hardening: PASS; duplicate/empty/color-markup drift gates are active.

## New round-start finding: AdvancedArmor repair recipes

A four-profile real-round matrix now exists:

- `ADVANCED_ARMOR_ONLY`: round starts; 3 AdvancedArmor repair-recipe errors.
- `ADVANCED_ARMOR_SAFS`: round starts; same 3 errors.
- `MIL_MAIN`: round starts; same 3 errors.
- `MIL_EXPANDED`: round starts; same 3 errors.

The three missing ingredient tags are:

- `advancedarmorrepair_standard`
- `advancedarmorrepair_diving`
- `advancedarmorrepair_exosuit`

Current AdvancedArmor XML defines repair jobs requiring those tags, but its static prefab catalog does not expose those tags. Because the exact same error reproduces with AdvancedArmor alone, SAFS, EA, FFE/Tide and Guanwai are excluded as root causes.

Evidence:
- `hardening/advancedarmor_round_diag_v1/RESULT.json`
- per-profile `RESULT.json`
- per-profile `XML_REPAIR_SURFACE.json`

Current action:
- IL probe is checking whether AdvancedArmor dynamically creates those tags.
- If no runtime tag injection exists, build a narrow local compatibility layer that supplies only the missing repair-tag anchors without changing armor protection values or economy.

## Hostile military bridge

`QYZ Hostile Military Bridge V1` is now runtime validated on Windows against the current patched Enhanced Pirates route.

Two profiles pass:
- Expanded Military + Enhanced Pirates bridge.
- Expanded Military + Enhanced Pirates + Adaptive AI bridge.

Current runtime evidence:
- targets: 7/7
- changed itemsets: 18
- weapons replaced: 18
- ammo entries replaced: 36
- blocker skips: 0
- missing military prefabs: none
- hard errors: 0

Bridge policy remains narrow:
- MID tiers use EA.
- HEAVY tiers use FFE.
- ELITE tiers use Tidebreaker.
- weapon + compatible ammo migrate together.
- recruit/boss tiers are not globally upgraded.

This is an OPTIONAL cross-route bridge, not default MAIN, until a real hostile round/mission behavior gate is added.

Evidence:
- `hardening/hostile_bridge_windows_v1/RESULT.json`
- `local_support/QYZ_Hostile_Military_Bridge_V1/`

## DDA + VCE compatibility route

Binary field-rebind and field-visibility diagnostics did not fix the current VCE failure.

Upstream source is available and buildable:
- source: `NotAlwaysTrue/Vanilla-Components-Expanded`
- pinned source commit: `cb4a0fa1fbbb2f5f05ca02627489ca11bd3b030a`

Immutable8 rebuild was proven to compile when NuGet selected newer 1.15.36.x Barotrauma references, but that is not a valid 1.15.34.1 compatibility proof.

Attempting to pin nonexistent 1.15.34.1 NuGet reference packages caused NuGet to fall forward to 1.15.36.x and then fail with CS1705 because those newer reference assemblies already depend on Immutable9.

Current successor:
- rebuild VCE from the pinned source against the 1.15.33.2 publicized reference baseline used by the existing VCE binary, while forcing Immutable8;
- run that rebuilt server DLL on the actual current 1.15.34.1 Dedicated Server with DDA isolated;
- if this passes, proceed to client/server pair and real round;
- if it reaches a new semantic API break, adapt source rather than patching the user's game DLL.

No patched third-party binary is committed as a shipping payload.

Evidence:
- `vce_api_probe_v1/RESULT.json`
- `dda_vce_rebind_runtime/`
- `hardening/vce_source_rebuild_v1/`
- `.github/workflows/military_vce_source_rebuild_v1.yml`

## Fleet / military integration

Expanded Military has strict package-runtime passes with TSM Guanwai, Yamato, Typhoon and King Immortal.

Guanwai has a valid real-round proof:
- exact submarine selected;
- no fallback;
- round started;
- no hard package/runtime errors.

Static fleet evidence still says selected fleet ships mostly retain vanilla/ship-native weapons. New military packs are compatible but not automatically adopted. Guanwai remains the best retrofit candidate because it exposes generic hardpoints.

Evidence:
- `hardening/crossroute_runtime_v1/RESULT.json`
- `hardening/fleet_guanwai_round_v1/RESULT.json`
- `FLEET_HARDENING_V1.md`

## Current active gates

1. AdvancedArmor repair-tag IL probe -> minimal compatibility layer if needed -> four-profile real-round regression.
2. VCE 1.15.33.2-reference + Immutable8 rebuild -> current 1.15.34.1 DDA isolated runtime.
3. Hostile bridge real round/mission behavior proof after the current Windows compile/load pass.
4. Preserve FFE/Tide CN version-drift gates.
5. Only after military-specific blockers close, hand proven optional hostile bridge and fleet composition into final COMBAT/FLEET integration.
