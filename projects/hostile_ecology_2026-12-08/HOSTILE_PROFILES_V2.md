# Hostile Ecology Profiles V2

Target: Barotrauma 1.15.34.1  
Authority: use together with `STATE.md`, `ROUND_13_CROSS_PLATFORM_CLOSURES.md`, `ROUND_14_LUACS_HARNESS_REPAIR.md`, `ROUND_15_CAMPAIGN_AND_LUA_API_REPAIR.md`, and `HOSTILE_ROUTE_MATRIX_V1.csv`.

This supersedes the runtime status sections of `HOSTILE_PROFILES_V1.md`.

## 1. CORE_HOSTILE

Default hostile-human / hostile-sub core.

Root order:
1. LuaCsForBarotrauma — 2559634234 (**shared runtime infrastructure**)
2. Barotraumatic — 2518816103
3. Kubek Advanced AI — 3822006749
4. Enhanced Pirates and Faction Bounty - Reconstructed — 3790825866, **patched compatibility copy**

Required transforms:
- apply the fail-closed Enhanced Pirates 1.15.34.1 API patch, including the current `CalculateImportance(bool hostilesOnBoard)` argument-key bridge (exactly two stale `isEmergency` references);
- apply the hostile AI ownership patch:
  - Kubek owns battery/oxygen refill selection;
  - EP keeps weapon/ammo restock;
  - normal EP navigation remains active.

Evidence:
- Windows compile/load/startup PASS;
- real `pirate1` round PASS;
- 24-sample ~120-second normal pirate pressure run PASS with zero hard/command errors.

Evidence correction:
- the reduced Linux pressure harness that produced the 24-sample result omitted explicit LuaCs. Its round/performance evidence remains valid, but it does not certify EP/Kubek Lua behavior.
- explicit-LuaCs campaign testing exposed the stale `isEmergency` hook key; it is now rebound to the current `hostilesOnBoard` argument in the temporary compatibility copy.
- Lua-dependent AI ownership is being re-run with `2559634234` explicitly enabled under Round 15.

Disposition: **MAIN candidate with production dependency already satisfied by V4; Lua-AI cross-stack behavior revalidation active**.

## 2. FULL_HOSTILE

CORE_HOSTILE + Adaptive Europa — 3810623890.

Why use it:
- unique persistent adaptation/director behavior;
- special Raider encounters;
- additional tactical pressure beyond ordinary pirate AI.

Known cost:
- 30-Crawler A/B previously measured roughly 1.349x mean CPU and 1.400x p95 CPU versus the comparison profile.

Ownership status:
- the normal EP + Adaptive `pirate1` path is round/pressure proven;
- special `ae_raiders_small` itself starts and soaks cleanly;
- those reduced Linux harnesses omitted explicit LuaCs, so their Lua-AI ownership conclusions are not authoritative;
- the repaired focused gate includes `2559634234`, starts a real campaign, force-unlocks/selects a Raider route in a temporary copy, and must prove Adaptive bind/navigation markers plus EP entry behavior before ownership is closed. EP's `ShipCommandTweaks.lua` also required the current `hostilesOnBoard` argument-key bridge.

Disposition: **MAIN when performance budget accepts Adaptive**.

## 3. AVP_THEME

Additive xenomorph/predator threat layer.

Roots:
- AVP-Aliens — 2510534927
- AVP-Aliens CN patch — 3659141035
- AVP-Predators — 2542258497

Aliens evidence:
- zero exact Barotraumatic top-level definition collisions;
- no Lua/C# patch surface;
- real `killxenoqueen` round PASS;
- explicit `Xenok-seriesqueenchestburster` spawn PASS;
- 24-sample ~120-second pressure run PASS with zero hard/command errors.

Predators evidence:
- dedicated workflow run `47984221399` PASS;
- `killpredhuntingparty1` real round + 24-sample ~120-second pressure PASS, zero hard/command errors, mean CPU ~12.05%, max 112.7%, mean RSS ~598.71 MiB;
- `killpredhuntingparty2` real round PASS;
- `predpirate1` hostile-sub mission real round PASS.

Disposition: **OPTIONAL theme layer; both Aliens and Predators now have direct behavior evidence**. Remaining work is campaign/save transition and long mixed Aliens+Predators density soak.

## 4. HARD_MISSIONS

Root:
- 高难狩猎 — 2750789266

Evidence:
- current-version package;
- 29 MonsterMission definitions + one EventSet;
- zero exact Barotraumatic top-level definition collisions;
- real `killcrawlerswarm10DH` round PASS;
- 24-sample ~120-second pressure run PASS with zero hard/command errors.

Remaining gate:
- completion/reward semantics and long mixed-event pacing, not basic compatibility/performance.

Disposition: **OPTIONAL**.

## 5. FACTION_INTRIGUE

Root:
- Fake Mission — 3844806077

Evidence:
- campaign create -> initial round -> end -> restart -> save reload PASS against baseline A/B;
- reward call-site audit completed;
- Haven reward path consumes/removes the relevant outcast state;
- Beacon claim persists ownership before grant and consumes the choice metadata;
- receipt sequence dedupe protects synchronization/UI state.

Important limitation:
- `CanGrant` is resource availability, **not** the idempotence lock;
- a direct representative repeated-settlement runtime A/B is still preferred before declaring server-side exactly-once behavior fully proven.

Disposition: **OPTIONAL, campaign lifecycle + static reward guards proven**.

## 6. BOSS_OPTION

Root:
- Evil Fish That Kills You — 3637873201, **namespace-patched copy only**

Required transform:
- rename Evil Fish's exact `fishscale` token to `evilfish_fishscale` fail-closed.

Evidence:
- all 15 exact tokens rewrite together;
- exactly one renamed `Items.xml` prefab remains;
- exactly 12 character loot/drop references point to `evilfish_fishscale`;
- patched `killfish` real mission round PASS beside Barotraumatic + Kubek;
- namespace semantic workflow run `47983755888` PASS.

Disposition: **OPTIONAL narrow boss module, compatibility closure proven with the namespace patch**. Never use the raw colliding copy beside Barotraumatic. Remaining work is balance/economy soak rather than identifier integrity.

## 7. WAR_ALT

Root:
- EuropaWar — 2902324647

Evidence:
- old manifest but pure-content route;
- zero exact BT/Kubek top-level definition collisions;
- corrected real `killEWmonster1` round PASS with zero hard/command errors.

Why isolated:
- very broad hostile-human/alien/Cthulhu content duplicates the same ecological role that Barotraumatic already occupies.

Disposition: **OPTIONAL isolated broad alternative**, not a default additive layer.

## 8. XCOM_ISOLATED

Roots:
- XCOM:TFTA — 3428506670
- XCOM Alien Intelligence Patch — 3797834409
- Affliction Resistance Rework(Cs) — 3561979908
- Vanilla Components Expanded — 3606054332
- recursive required dependencies

Required transforms:
- fail-closed XCOM 1.15.34.1 source compatibility patch;
- VCE binary bridge:
  - current `ItemPrefab.tags` private Immutable v8 field;
  - six old VCE field reads -> public `Tags` getter;
  - one old VCE field write -> injected narrow bridge;
  - VCE Immutable 9 references -> current server v8;
  - exact 6-read/1-write signature required.

Evidence:
- Windows full compatibility workflow PASS;
- Linux real `XCOM_ocean_floater` mission PASS;
- Linux bridge exact `refs=6 reads=6 writes=1`;
- isolated campaign lifecycle run `47983004546` PASS:
  - fresh campaign created;
  - initial round started;
  - round ended;
  - server restarted;
  - `hostile_xcom_lifecycle.save` rediscovered;
  - campaign reloaded;
  - resumed round started;
  - same `coldcavernsoutpost` level seed persisted through reload;
  - zero hard errors.

Why still isolated:
- broad HumanAIController / EnemyAIController / AIObjectiveCombat overlap with Kubek and other AI routes is architectural, not a narrow patch-order issue.

Disposition: **OPTIONAL isolated high-intensity alternate ecosystem; API, real mission, and basic campaign lifecycle are proven**. Remaining gates are outpost-heavy campaign evolution and multiplayer/long-soak behavior.

## 9. ANOMALOUS_EXPLORATION

Root:
- Anomalous Artefacts — 3169653196

Role:
- interior wreck/ruin threat and anomaly content rather than another open-water monster roster.

Evidence:
- current BT + Kubek stack accepts `scp_anomalousartifactruin`;
- accepts `scp_anomalousartifactcave`;
- accepts `scp_killpsimosses`;
- all three command-selected paths enter real rounds with zero hard errors and zero command errors in workflow run `47983934442`.

Evidence boundary:
- the server adds/forces compatible mission types in these mission-mode probes, so this proves load/selection/round compatibility, not full target salvage objective completion or rewards.

Disposition: **OPTIONAL exploration-threat layer**. Next gate is specialized ruin/cave objective completion and the known portrait/prefab regression.

## 10. Fallback / stress profiles

- 增强海盗、敌对派系清剿任务 — 3006663408: lower-coupling pirate fallback if Enhanced Pirates compatibility regresses.
- Barotraumatic Nightmare — 2538084355: stress/performance only.
- Enhanced Husks — 3101033027: isolated infection ecology candidate; never stack with Improved Husks.
- Improved Husks — 2085783214: HOLD unless fresh compatibility evidence changes.
- Time of Sins — 3776732396: isolated faction-war alternative.
- Dickard's Wrath — 3382275716 and BT-EW-T.S.M EventSet ALPHA — 3146260597: implementation/event references, not default layers.

## Recommended assembly order

For the main hostile collection, grow by role rather than by package count:

1. `CORE_HOSTILE`
2. add Adaptive -> `FULL_HOSTILE` if CPU budget accepts it
3. add `AVP_THEME`
4. add `HARD_MISSIONS`
5. add `FACTION_INTRIGUE`
6. add namespace-patched `BOSS_OPTION` if the boss is wanted

Do **not** merge `WAR_ALT` or `XCOM_ISOLATED` into the default merely because their isolated runtime gates pass.

## Active residuals

1. Adaptive Raider: campaign route bind/navigation and focused EP-entry ownership relationship.
2. Enhanced Pirates: revalidate explicit-LuaCs normal pirate behavior after the 1.15.34.1 `hostilesOnBoard` argument-key repair.
3. After both gates, consume World MAIN V6 and accepted fleet profiles in a combined hostile validation; do not duplicate the military branch's existing EP/Adaptive bridge evidence.
2. Evil Fish: finish namespace semantic/drop proof and then keep the patch as a required compatibility layer.
3. XCOM: isolated campaign lifecycle, then broader outpost/multiplayer soak.
4. AVP-Predators: dedicated two-hunt + predator-sub runtime gate.
5. Fake Mission: representative repeated settlement A/B.
