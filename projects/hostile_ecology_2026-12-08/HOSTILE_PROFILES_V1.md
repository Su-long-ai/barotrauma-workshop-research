# Hostile Ecology Profiles V1

Target: Barotrauma 1.15.34.1
Design goal: player power can scale high while enemy pressure also scales through distinct layers, without stacking broad packages that fight for the same AI/campaign ownership.

## CORE_HOSTILE

Default hostile-human / hostile-sub core.

1. Barotraumatic — 2518816103
2. Kubek Advanced AI — 3822006749
3. Enhanced Pirates and Faction Bounty - Reconstructed — 3790825866, **collection compatibility copy only**

Required compatibility:
- apply the current 1.15.34.1 Enhanced Pirates API patch;
- apply the hostile AI ownership patch:
  - Kubek owns battery/oxygen refill selection;
  - EP keeps weapon-ammo restock;
  - no turret ownership split is required.

Evidence:
- Windows compile/load/startup PASS;
- real `pirate1` mission-mode round PASS;
- no hard or command errors in that round.

Remaining: longer hostile-sub AI behavior soak and live reload/turret instrumentation.

## FULL_HOSTILE

CORE_HOSTILE plus Adaptive Europa — 3810623890.

Additional ownership:
- Adaptive special Raider navigation owns its own submarine while `AdaptiveEuropaRaiders.Owns(sub)` is true;
- EP yields only its two generic navigation entry points for that special Raider;
- EP normal hostile-sub pursuit/retreat/ram remains active.

Evidence:
- Windows patched EP + Adaptive startup PASS;
- full ownership-patched stack Windows PASS;
- real `pirate1` mission-mode round PASS.

Performance:
- previous 30-Crawler / 60s A-B measured about 1.349x mean CPU and 1.400x p95 CPU versus COMBAT baseline.

Recommendation:
- FULL rather than minimum CORE because Adaptive adds unique campaign-persistent tactical behavior but has a real CPU cost.

## AVP_THEME

Additive monster/theme layer.

- AVP-Aliens — 2510534927
- AVP-Aliens CN patch — 3659141035
- AVP-Predators — 2542258497

Evidence:
- zero exact top-level Barotraumatic definition collisions in package audit;
- no Lua/C# patch surface in AVP content packages;
- full AVP Windows startup PASS;
- `killxenoqueen` mission-mode real-round probe reaches a round; final command-filter confirmation is being rerun.

Do not treat the old Predators manifest alone as a blocker after current-version runtime proof.

## HARD_MISSIONS

Optional high-difficulty mission layer.

- 高难狩猎 — 2750789266

Evidence:
- current 1.15.34.1;
- 29 MonsterMission definitions + one EventSet;
- zero exact Barotraumatic top-level definition collisions;
- Windows startup PASS;
- `killcrawlerswarm10DH` accepted in mission mode and entered a real round with zero hard/command errors.

Remaining:
- completion/reward semantics;
- aggregate encounter-pressure/performance soak.

## WAR_ALT

Broad enemy-war experiment, not default stack yet.

- EuropaWar — 2902324647

Why separate:
- 40+ hostile human/alien/Cthulhu-style enemy content is high-value;
- package is old 1.8.8.1 but pure content;
- zero exact BT/Kubek top-level definition collisions;
- Windows baseline-add startup PASS.

Current:
- real `killEWmonster1` mission round reaches a round; a false-positive structure-warning filter is being corrected.

Promotion gate:
- mission behavior, localization, spawn pressure, campaign transition.

## PIRATE_FALLBACK

Lower-coupling fallback if Enhanced Pirates compatibility ever regresses.

- 增强海盗、敌对派系清剿任务 — 3006663408

Evidence:
- Windows baseline-add startup PASS;
- no code-patch ownership problem comparable to reconstructed Enhanced Pirates.

Use only as fallback because it provides less AI/system depth than patched Enhanced Pirates.

## HUSK_ALT

Infection ecology alternative, not additive to another Husk overhaul.

Preferred test candidate:
- Enhanced Husks — 3101033027

Mutually exclusive:
- Improved Husks — 2085783214

Evidence:
- Enhanced Husks + baseline Windows startup PASS;
- zero exact BT/Kubek top-level definition collisions;
- Improved/Enhanced Husks share a large exact affliction/item/event identifier surface.

Promotion gate:
- infection/transformation/antidote behavior;
- save/reload persistence;
- performance.

## XCOM_ISOLATED

Never default-stack with Kubek/Adaptive even if framework repair succeeds.

- XCOM:TFTA — 3428506670
- XCOM Alien Intelligence Patch — 3797834409
- Affliction Resistance Rework(Cs) — 3561979908
- Vanilla_Components_Expanded — 3606054332
- recursively required LuaCs dependencies

Reasons:
- XCOM AI controller methods overlap Kubek and Adaptive at broad HumanAIController / EnemyAIController / AIObjectiveCombat ownership level;
- this is not the narrow kind of conflict solved for EP.

Current compatibility work:
- XCOM root source drift is patched fail-closed;
- VCE binary was compiled against System.Collections.Immutable 9 while current Barotrauma uses 8;
- VCE ItemPrefab.tags FieldRef is also signed with Immutable 9 while the current game still has the same field under Immutable 8;
- all-DLL 9→8 retarget is now the active isolated compatibility experiment.

## HOLD / STRESS

Do not promote merely because startup passes.

- Barotraumatic Nightmare — 2538084355: stress/performance profile; constant pressure defeats layered pacing.
- Dickard's Wrath — 3382275716: useful boarding implementation reference but far broader jobs/infection/balance scope than needed.
- BT-EW-T.S.M EventSet ALPHA — 3146260597: dedicated event-topology experiment; generic EventSet collisions across several routes.
- Time of Sins — 3776732396: isolated faction-war alternative; very broad hooks and exact `AIObjectiveCombat.Move` overlap with Kubek.
- Evil Fish That Kills You — 3637873201: narrow boss option; one `Item::fishscale` collision must have loaded-definition semantics resolved.

## Integration rule

Do not infer compatibility from “all packages start together.”

Default build should grow in layers:
1. CORE_HOSTILE
2. FULL_HOSTILE if CPU budget accepts Adaptive
3. AVP_THEME
4. HARD_MISSIONS
5. choose broad alternatives only when their role is wanted

WAR_ALT, HUSK_ALT and XCOM_ISOLATED are independent profiles until their dedicated behavior gates pass.
