# Hostile Ecology Profiles V3 — 2026-12-09

Target: Barotrauma 1.15.34.1

Authority:
- `docs/governance/GLOBAL_MOD_REGISTRY.csv`
- `docs/governance/SERVER_ACCEPTANCE_GATES.md`
- `projects/hostile_ecology_2026-12-08/CROSS_ROUTE_FLEET_MILITARY_ALIGNMENT_V2.md`

V3 supersedes V2 as the current hostile-route status. Historical V1/V2 documents remain provenance only.

## Default role assembly

### CORE_HOSTILE
Order:
1. LuaCsForBarotrauma — 2559634234
2. Barotraumatic — 2518816103
3. Kubek Advanced AI — 3822006749
4. Enhanced Pirates and Faction Bounty - Reconstructed — 3790825866, current-version patched copy

Required EP transforms remain fail-closed:
- dedicated-server/client API repair;
- current `hostilesOnBoard` argument bridge;
- recursion guard for the two ShipCommandTweaks order hooks;
- Kubek owns battery/oxygen refill selection while EP keeps weapon/ammo restock.

Closed evidence:
- current EP/Kubek/Adaptive campaign/round no longer reproduces the historical recursion/index blocker;
- EP exact current-version G5 and three-process G7 are reusable;
- a production Pirate round now proves the active mission is exact `pirate1` and a real EP `SP-T-...` enemy submarine is loaded.

Focused G4 residual:
- the real production mission/sub are present, but the current `EnemyScaling.Enable()` lifecycle path was not reached in the first exact G4 witness;
- this is now treated as a module/Init-chain residual, not a mission-generation residual;
- current diagnostic workflow inventories every `PirateAI.Main` require against the downloaded Workshop package and traces `Init.lua -> require(Main) -> Main.Initialize()`.
- synthetic second-submarine construction is no longer used as the acceptance route.

Disposition: **MAIN candidate; G4 EnemyScaling lifecycle receipt pending, G5/G7 already reusable.**

### FULL_HOSTILE
CORE_HOSTILE + Adaptive Europa — 3810623890.

Closed:
- natural campaign Raider G3: 5/6 fresh campaign samples produced authored Raider routes without force-spawning the encounter;
- exact Raider mission object is captured from the engine's successful native unlock;
- exact destination object is captured;
- public `Map.SelectLocation(Location)` succeeds;
- `Location.SelectMission(chosen)` succeeds and the selected mission is confirmed in SelectedMissions.

Focused G4 residual:
- after route selection the production bind/navigation receipts are still absent;
- latest harness now counts only real `Round started` events and dumps active missions, loaded submarines, current/selected locations and Adaptive activation state after the second route starts;
- no extra global difficulty multiplier is introduced while this residual is being isolated.

Performance note:
- historical 30-Crawler A/B showed about 1.349x mean / 1.400x p95 CPU versus the comparison profile. This is a cost signal, not an automatic rejection because Adaptive has unique persistent director/Raider value.

Disposition: **MAIN when exact Raider production bind/nav G4 and final performance budget are satisfied.**

### AVP_THEME
- AVP Aliens — 2510534927
- CN patch — 3659141035
- AVP Predators — 2542258497

Closed:
- Aliens queen mission and explicit authored creature runtime;
- Predators hunt1/hunt2/predpirate runtime;
- exact authored G4 state transition for Aliens and Predators in run 48119915168;
- candidate G5 matrix in run 48117721735;
- hostile candidate G7 in run 48119578636.

Disposition: **OPTIONAL theme layer, G4/G5/G7 closed; shared G6 and exact final G8 remain.**

### HARD_MISSIONS
高难狩猎 — 2750789266.

Closed:
- 29 MonsterMission definitions + EventSet;
- exact `killcrawlerswarm10DH` real mission;
- exact MonsterMission state 0 -> 1 after authored target elimination in run 48113387974;
- candidate G5/G7 relationship is reusable where exact profile identity permits.

Disposition: **OPTIONAL, behavior proven; pacing/reward balance belongs to final composition rather than basic compatibility.**

### BOSS_OPTION
Evil Fish That Kills You — 3637873201, namespace-patched copy only.

Required transform:
- `fishscale -> evilfish_fishscale`, fail-closed across prefab/drop references.

Closed:
- namespace semantic/drop integrity;
- real `killfish` round beside BT/Kubek.

Disposition: **OPTIONAL; raw colliding copy remains forbidden beside Barotraumatic.**

### XCOM_ISOLATED
XCOM:TFTA + Alien Intelligence Patch + Affliction Resistance Rework(Cs) + VCE closure.

Closed:
- current source/API bridge;
- VCE exact 6-read/1-write Tags bridge;
- real XCOM mission;
- campaign create/end/restart/reload.

Disposition: **isolated high-intensity alternate**, not default additive content because AI controller overlap with Kubek/Adaptive is architectural.

## Strong-player balance baseline

The current reference is no longer the older Guanwai/D-15 partial profile.

Exact player-power reference:
- `QYZ_FLEET_MILITARY_FULL_FINAL_V1.xml`
- SHA-256 `3ea91fc21ca47d476a4e4b7f8697a9cef0f632bdd8095106aa7ea2db38ad84be`
- eight-vessel fleet: Bastion, Taurus, D-15, Red Morning T, DTV-N, 海夜曲, Singularity, 海鲨号 MK1
- military stack: EA + FFE + Tidebreaker + SAFS + AdvancedArmor + Gunnery + Ammo Storage.

Existing QYZ Hostile Military Bridge V1 remains the preferred narrow player/enemy equalizer:
- MID -> Enhanced Armaments
- HEAVY -> Fuel for the Fire Expansion
- ELITE -> Tidebreaker

Do not add blanket hostile health/damage multipliers without observed final-composition under-pressure evidence.

## World relationship

Current world main candidate is `QYZ_WORLD_MAIN_V7.xml`, exact SHA-256
`ed6becb1f3945a0547c137b11c1780854c2d1c883fd1c37f0a89382b8ee46c8f`.

V7 has:
- lint PASS;
- fresh campaign -> real round -> save -> independent second-process reload PASS;
- canonical ADV Beacon CN Runtime 1.4 present;
- superseded 1.0 absent;
- New Wrecks CN runtime present;
- Movable & Sellable Wrecks absent.

Exact V7 G7 is now staged in the existing endurance matrix.

Astrobiology natural G3 is being closed separately with the current Workshop package:
- species identities are extracted from the package dynamically;
- authored event references are inventoried;
- real rounds observe `Character.CharacterList`;
- no event or creature spawn is forced;
- Barotraumatic is present to preserve real event-competition context.

## Shared remaining gates

1. EP production EnemyScaling G4 module/Init lifecycle.
2. Adaptive exact Raider production bind/navigation G4 after the selected real route starts.
3. Astrobiology natural authored creature G3 receipt.
4. generic G6 A -> station B -> save -> independent reload at B -> depart B -> real onward C. Reuse the dedicated G6 harness once vanilla closes.
5. exact test-free hostile + World V7 + FULL_FINAL_V1 composition G8 with frozen order/hash and no probe/debug-only payload.

Historical PASS evidence is to be imported/reused; do not rerun a closed candidate-local gate merely because a later cross-route gate is still pending.
