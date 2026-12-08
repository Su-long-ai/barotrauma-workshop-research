# Military successor / hardening status — 2026-12-08

Target runtime: **Barotrauma 1.15.34.1**. This document records the post-audit integration work; it does not replace the underlying source audits or runtime evidence.

## Decision snapshot

| Lane | Decision | Current evidence / boundary |
|---|---|---|
| Enhanced Armaments 1.45 + Simplified Chinese delta | MAIN | Stable in composed MAIN and expanded real-round profiles |
| S.A.F.S + hide-effect fix | MAIN | Runtime profile passes; retain the narrow local fix for the overlapping `hide` effect |
| AdvancedArmor + repair-tag bridge | MAIN | Runtime bridge reports all three repair categories ready; exact tag additions are recorded below |
| Ssparky's Gunnery + Ammo Storage | MAIN | Included in the composed military profile and real Guanwai round |
| Fuel for the Fire Expansion | OPTIONAL | EA/FFE ordering A/B: both orders start and round-start with zero FFE recipe errors; retain the tested FFE-before-EA ordering as preferred |
| Tidebreaker Arsenals + Chinese delta 1.0.59 | OPTIONAL | Included in the expanded military and hostile loadout bridge; no exact item/override collision with EA |
| EK Remastered full suite | OPTIONAL — runtime PASS | Four-package suite passes with expanded military, hostile ecosystem, and Guanwai; keep separate from MAIN pending client-side economy/recipe playtest |
| DDA + VCE + GunsmithFramework + Supporter Pack | OPTIONAL — Windows + Linux integrated PASS | Exact 1.15.34.1 Windows and Linux VCE source rebuilds both bind to Immutable8; DDA, GunsmithFramework, and the full Guanwai COMBAT/FLEET round pass |
| EK Mods — Definitive Edition (3454053631) | HOLD / alternative | Do not stack with EK Dockyard: static audit finds 323 exact item-ID overlaps |
| EA depleted-fuel SMG warning patch | HOLD / no patch promoted | Warning-only; patch removes two warnings but mutating the Workshop payload creates a package hash mismatch, and local override does not suppress the parser warning |

## Runtime evidence

### Composed MAIN + expanded COMBAT/FLEET

- Dedicated server: 1.15.34.1 Linux.
- Selected vessel: `【TSM】重型火力支援舰 '关外'`; exact selection and `Round started` both PASS.
- Hostile military bridge: `targets=7/7 itemsets=18 weapons=18 ammo=36 blockerSkips=0 missingPrefabs=none`.
- AdvancedArmor repair bridge: `ready=True/True/True failed=0`.
- Hard material errors: 0; support issues: 0.

Evidence: `hardening/combat_fleet_integrated_round_v1/RESULT.json` and `.github/workflows/military_combat_fleet_integrated_round_v1.yml`.

### EK Remastered expanded COMBAT/FLEET

Profile: `QYZ_TEST_MIL_EK_REMASTERED_EXPANDED_COMBAT_FLEET_V1.xml`.

Included EK packages:
- EK Armory Remastered 1.0.83 — 2995424153
- EK Gunnery Remastered 1.0.39 — 3000949045
- EK Utilities Remastered 1.0.50 — 3008781099
- EK Dockyard Remastered 1.0.28 — 3012187347
- Simplified Chinese deltas for Armory, Gunnery, and Utilities

Static comparison against EA and Tidebreaker: no exact item-ID or override-target collision; shared store identifiers and recipe ingredients are economy-integration signals, not structural conflicts. EK Armory and EK Dockyard repeat two affliction definitions (`EKR_ElectricParalysis`, `EKR_electricshockwearoff`) with identical attributes; the real-round run emitted no duplicate-affliction warning.

Runtime: exact Guanwai selected, round started, hostile bridge 7/7 and 18 itemsets applied, hard errors 0, support issues 0. Treat EK Remastered as a substantial OPTIONAL expansion, not an automatic MAIN addition, until client-side crafting, stock, and campaign economy are checked.

Evidence: `hardening/ek_remastered_expanded_combat_fleet_round_v1/RESULT.json` and `.github/workflows/military_ek_remastered_expanded_combat_fleet_round_v1.yml`.

### AdvancedArmor repair-tag compatibility

The three repair recipes reference tags that are not supplied by static prefab definitions:
- `advancedarmorrepair_standard`
- `advancedarmorrepair_diving`
- `advancedarmorrepair_exosuit`

The local bridge adds tags to existing item prefabs without changing armor values or recipes. In the expanded DDA content profile it reports:
`standardAdded=1 divingAdded=27 exosuitAdded=28 ready=True/True/True failed=0`.

The original three errors reproduce with AdvancedArmor alone; they are not caused by SAFS, EA, Tidebreaker, or DDA. The bridge is a narrow compatibility layer rather than a rewrite of AdvancedArmor.

### DDA / VCE binary compatibility

The earlier EA+DDA Windows probe failed because the Workshop VCE server DLL referenced `System.Collections.Immutable 9.0.0.0`, absent from the 1.15.34.1 server runtime.

The source rebuild now uses actual 1.15.34.1 DedicatedServer and BarotraumaCore references, with Immutable 8.0.0. Its Windows build identity is:
- DedicatedServer 1.15.34.1
- System.Collections.Immutable 8.0.0.0

The rebuilt Windows DLL passes the isolated DDA runtime probe with zero material errors; GunsmithFramework startup validation reports 0 errors / 0 warnings. The Linux full-profile probe confirmed the same Immutable9 failure in the original Linux Workshop DLL. The successor workflow now rebuilds the Linux target from the same pinned source against actual Linux 1.15.34.1 assemblies, stages it into the DDA loader locations, and patches only the missing DDA dependency-graph edge. The full Guanwai COMBAT/FLEET round now passes: DDA autorun and three external slot declarations load, GunsmithFramework reports 0 errors / 0 warnings, hostile bridge remains 7/7, AdvancedArmor repair bridge is ready, and hard/support errors are both zero.

Evidence:
- `hardening/vce_real11534_source_rebuild_v1/BUILD_IDENTITY.json`
- `hardening/vce_real11534_source_rebuild_v1/DDA_RUNTIME.json`
- `hardening/full_ecosystem_dda_combat_fleet_round_v1/RESULT.json`
- `hardening/full_ecosystem_dda_combat_fleet_round_v1/VCE_LINUX_BUILD_IDENTITY.json`
- `hardening/full_ecosystem_dda_combat_fleet_round_v1/VCE_LINUX_LOADER_SURFACE.json`

## Economy and recipe notes

- EA/FFE order A/B: both EA→FFE and FFE→EA server profiles start and round-start with zero FFE recipe errors. The preferred ordering remains FFE before EA, matching the dedicated order A/B result.
- The EA depleted-fuel SMG variant emits two parser warnings about inherited ingredient amounts. File-level inspection shows the final recipe amounts are explicitly represented in the source definition. The six-attribute patch removes the warnings in an ephemeral copy but triggers an expected Workshop hash mismatch; the local override does not suppress the parser warning. No active patch is promoted without a client fabrication/recycle behavior discrepancy.
- Do not confuse the FFE missing-ingredient messages in the mutated-EA hash-mismatch diagnostic with the composed profile: the dedicated EA/FFE order A/B and current integrated profile have zero FFE recipe errors.

## Next hardening gates

1. Run one combined DDA + EK Remastered profile to test the two optional ecosystems together; do not infer this compatibility from their separate passes.
2. Run the EK Remastered optional profile through client-side fabricator, ammo/loader linking, store stock/price, repair, and campaign save/reload checks before considering promotion beyond OPTIONAL.
3. Keep EK Definitive as an alternative profile, not a stack member of EK Dockyard.
4. Extend the hostile/fleet bridge from NPC loadout application to player-submarine hardpoint retrofit evaluation on Guanwai; do not alter the live submarine without a separate profile.
5. Keep all changes in this independent branch and preserve the runtime artifacts and profile files.
