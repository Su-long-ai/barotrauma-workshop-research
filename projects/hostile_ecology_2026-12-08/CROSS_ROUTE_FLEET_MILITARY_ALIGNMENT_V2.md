# Hostile ecology ↔ fleet/military alignment V2 — 2026-12-09

Authority:
- `docs/governance/GLOBAL_MOD_REGISTRY.csv`
- `docs/governance/SERVER_ACCEPTANCE_GATES.md`
- `integration/fleet-military-continuation-2026-12-08`

V2 supersedes V1 for current cross-route planning. Historical V1 receipts remain valid feasibility evidence.

## Current exact player-power baseline

The current strong-player reference is:

- profile: `projects/fleet_military_2026-12-08/profiles/QYZ_FLEET_MILITARY_FULL_FINAL_V1.xml`
- exact profile SHA-256: `3ea91fc21ca47d476a4e4b7f8697a9cef0f632bdd8095106aa7ea2db38ad84be`
- current evidence: `projects/fleet_military_2026-12-08/full_final_g8_v1/RESULT.json`
- relationship: test-free exact G8 candidate on the fleet/military route, not a hostile/world global G8.

The current FULL baseline contains the accepted expanded military stack:
- Enhanced Armaments + current CN support
- Fuel for the Fire Expansion + current CN support
- Tidebreaker Arsenals + current CN support
- S.A.F.S + hide-effect support
- AdvancedArmor + repair bridge
- Ssparky's Gunnery
- Ammo Storage
- LuaCs

It also carries the current eight-vessel fleet set:
- Bastion F 1.06
- Taurus
- D-15 歼星舰
- Red Morning T
- DTV-N
- 海夜曲护航型无人机母舰
- Singularity / 奇点级
- 海鲨号 MK1

The current route evidence also closes a large production/economy surface: EA 361 fabrication recipes, SAFS 32, AdvancedArmor 24 and Gunnery 90 with zero missing ingredient references in the current economy-fit receipt. D-15 itself exposes 3317 items, 6 fabricators, 711 containers and a large ammunition surface. Hostile balance therefore must be measured against a materially stronger player ecosystem, not against vanilla Dugong.

DDA/EK evidence is retained separately, but they are **not** silently treated as members of this exact FULL_FINAL_V1 baseline. A future profile can add them only with its own exact identity and gates.

## Human hostile strength bridge

Existing `QYZ Hostile Military Bridge V1` remains directionally correct for the current FULL baseline because it deliberately uses the same three weapon tiers now present in FULL:

- MID → Enhanced Armaments
- HEAVY → Fuel for the Fire Expansion
- ELITE → Tidebreaker

Verified mappings are narrow weapon+ammo pair replacements inside existing hostile HumanPrefab itemsets; recruits and bosses are not globally upgraded. Existing bridge runtime evidence reports:

- targets 7/7
- changed itemsets 18
- weapon changes 18
- ammo changes 36
- blocker skips 0
- missing prefabs none

This is preferred over a blanket hostile-NPC rewrite because it preserves the original EP/Faction Bounty NPC structure while preventing the player military stack from trivially outclassing ordinary hostile humans.

## Enemy-sub / creature rule

Human loadout strengthening and enemy-sub strengthening are separate layers.

Enhanced Pirates already contains its own enemy-sub classification/scaling path:
- scout / attack / transport / boss roles;
- hull / part-condition / turret-range / capacitor / crew-skill additions by role and tier;
- pursuit, retreat and ram behavior on selected tiers.

The exact production G4 gate must prove this path on a real EP mission/enemy submarine. It must not be replaced by a synthetic second submarine if the production mission already loaded a real EP boat.

AVP, HDH, Barotraumatic and other creature/boss routes do not need the human loadout bridge to close their candidate-local G4. Their final balance still needs to coexist with this strong fleet/military baseline because the player's armor and ship firepower materially change encounter pressure.

No extra global numeric buff is introduced merely because the player baseline is strong. Strength is increased through already-authored enemy tiers and the narrow human bridge first; further buffs require observed under-pressure evidence rather than assumption.

## Current cross-route status

Reusable evidence:
- old full-ecosystem hostile/military rounds prove the bridge can coexist with T.S.M + Adaptive + EP + Kubek + Barotraumatic;
- AVP Aliens and Predators have exact authored G4 state transitions;
- HDH has exact authored G4;
- EP has patched current-version G5 and three-process G7 evidence;
- current EP production run proves the active mission is exact `pirate1` and a real EP enemy submarine is present; EnemyScaling behavior receipt is still being closed;
- Adaptive has natural campaign G3 and currently has a narrowed G4 route-selection harness blocker;
- generic G6 station-transition infrastructure is owned by the dedicated G6 route and should be reused once vanilla A→B→reload B→C is green.

## Promotion contract for hostile-on-strong-player G8

The next hostile G8 candidate must:

1. start from the exact FULL_FINAL_V1 identity above, not the older Guanwai/D-15 partial baseline;
2. add the exact hostile roots and their current-version support patches with a frozen order/hash;
3. include `QYZ Hostile Military Bridge V1` when EP human hostile content is active;
4. observe at least one real production hostile human/enemy-sub instance, not only package startup;
5. require G4 semantics for the hostile roots whose behavior is material to the final profile;
6. reuse passing G5/G7 evidence only where the profile relationship is valid, and rerun exact combined persistence/lifecycle where it is not;
7. attach the generic G6 A→B→reload B→C harness when that base harness becomes green;
8. remain test-free: no probe package, force-bind helper, debug-only mission injector or instrumentation may exist in the final G8 payload.

This keeps the project objective explicit: **player strong, enemies also strong**, without manufacturing difficulty by stacking unverified global multipliers.
