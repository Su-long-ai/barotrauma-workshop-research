# Hostile ecology ↔ fleet/military alignment V1 — 2026-12-08

Authority:
- `docs/governance/GLOBAL_MOD_REGISTRY.csv`
- `docs/governance/SERVER_ACCEPTANCE_GATES.md`

This note consumes existing fleet/military work as cross-route evidence. It does **not** promote any hostile candidate to G8.

## Current player-power baseline

Latest integration branch: `integration/fleet-military-continuation-2026-12-08`.

`projects/fleet_military_2026-12-08/profiles/QYZ_FLEET_MILITARY_G5G6_V1.xml` contains:
- D-15 歼星舰 (3116931023)
- Enhanced Armaments + its CN layers
- S.A.F.S + hide-effect support
- AdvancedArmor + repair bridge
- Ssparky's Gunnery
- Ammo Storage
- LuaCs

Actions run **48100221062** passed the current G5 campaign contract on this exact profile:
- exact profile/package identity receipt;
- campaign create + initial real round;
- save artifact;
- clean second-process reload;
- no hard errors.

This is now the minimum fleet/military persistence baseline that hostile G8 must respect. A vanilla/Dugong-only hostile pass is still useful for candidate-local G2–G4, but is not sufficient for final balance/integration.

## Existing hostile military bridge evidence

Source: `agent/military-industrial-2026-12-08`.

Actions run **47982979462** passed two real-round bridge profiles:
- EXPANDED_EP_BRIDGE_ROUND
- EXPANDED_EP_ADAPTIVE_BRIDGE_ROUND

The runtime bridge reported:
- targets = 7/7
- itemsets = 18
- weapons = 18
- ammo = 36
- blockerSkips = 0
- missingPrefabs = none
- hard errors = 0

The bridge already proves that hostile human NPC loadouts can be lifted to the strengthened player-military ecosystem instead of leaving enemy crews on vanilla weapons.

A later full-ecosystem DDA+EK combat/fleet real round, Actions run **48002756973**, also passed with:
- T.S.M 关外 selected;
- T.S.M + Adaptive Europa + Enhanced Pirates + Kubek + Barotraumatic loaded;
- the Hostile Military Bridge active;
- the expanded military ecosystem including DDA/EK support;
- hard errors = 0;
- bridge targets/itemsets/weapons/ammo = 7/18/18/36.

This is strong cross-route feasibility evidence, **not G8**, because:
1. it predates the EP ShipCommandTweaks 5/6 production compatibility fix;
2. it uses 关外 rather than the current D-15 Fleet+Military G5 persistence baseline;
3. it proves load/round/bridge application, not the final G4/G5/G6/G7 behavior chain;
4. final profile identity/order has continued to change.

## Hostile strength matching rule

For candidates that strengthen human/hostile-sub encounters:
- EP/Faction Bounty and Adaptive Europa should use the Hostile Military Bridge (or an equivalent exact loadout mapping) when promoted into the strong-player final profile.
- Candidate-local G3/G4 may use minimal profiles to isolate behavior.
- Final G8 must use the current accepted fleet + military profile plus the exact hostile roots/support patches.
- Real enemy submarine/crew instances must be observed in that final-composition run; merely loading the bridge is insufficient.
- A profile that leaves all enemy humans on vanilla tiers while the player has EA/FFE/Tidebreaker/DDA/EK-class equipment does not satisfy the project's “玩家强、敌人也强” integration objective even if it is technically crash-free.

For creature/boss routes:
- AVP, HDH, Evil Fish and Barotraumatic do not need the human loadout bridge merely to satisfy candidate-local G3/G4.
- Their final balance acceptance still needs a strong-player profile round because ship firepower/armor materially changes encounter pressure.
- GUI/player feel remains LOCAL_GATE; server-side spawn/state/lifecycle/performance continues in cloud.

## Next cross-route gates

1. Finish EP 5/6 production-patch campaign regression and Adaptive Raider G4.
2. Rebuild the final hostile profile on top of the current Fleet+Military G5 baseline (D-15 + accepted military stack), rather than replaying the older Guanwai-only integration as G8.
3. Require at least one real hostile human/enemy-sub instance with bridge-applied non-vanilla loadout in the final-composition G3/G4 receipt.
4. Run campaign save/reload and station-transition gates on the same exact identity/order once the generic G6 protocol harness is green.
5. Run repeated lifecycle/performance G7 and only then mark exact-composition G8.

Old successful cross-route rounds remain reusable feasibility evidence; they are not discarded and are not over-promoted.
