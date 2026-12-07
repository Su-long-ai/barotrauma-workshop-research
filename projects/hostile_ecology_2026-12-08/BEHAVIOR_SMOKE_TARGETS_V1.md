# Hostile Ecology Behavior Smoke Targets V1

Target game: Barotrauma 1.15.34.1

This file turns package-level evidence into concrete behavior tests. Startup alone is not enough for promotion.

## AVP-Aliens — 2510534927

Static facts:
- current gameversion 1.15.34.1;
- zero Lua hooks, zero Harmony/C# patch targets;
- zero exact top-level definition collisions with the audited Barotraumatic package;
- explicit mission and event content is present.

Primary mission targets:
- `killxenoqueen` — queen + escort;
- `killxenocarrier` — carrier + escort;
- `killEmpress1` / `killEmpress2` — Queenempress encounters;
- `killpredalien1` — mixed/unknown Xenomorph swarm;
- `huntinggroundsxeno1` — queen mother + guards.

Event targets:
- `XENO Difficulty level 0..10`;
- `XENO Caverns entry`, `XENO Ridge`, `XENO GreatSea`, `XENO Wastes`.

Promotion smoke:
1. clean Windows round start beside Barotraumatic + Kubek;
2. force or naturally issue one AVP monster mission;
3. verify target character prefabs spawn and mission completes/rewards;
4. run a high-actor encounter and record CPU / actor counts;
5. verify Barotraumatic events continue to occur rather than being shadowed.

## AVP-Predators — 2542258497

Static facts:
- old manifest gameversion 1.11.5.0;
- zero Lua/C#/Harmony patch surface;
- zero exact top-level definition collisions with Barotraumatic.

Mission targets:
- `killpredhuntingparty1`;
- `killpredhuntingparty2`.

Event family:
- `Yautja avp Caverns...`, `Ridge...`, `Plateau...`, `GreatSea`, `Wastes`.

Gate:
current-version definition load + both hunting-party missions + Yautja equipment/loot validation. Old manifest remains the primary blocker, not code collision.

## High Difficulty Hunting — 2750789266

Static facts:
- current 1.15.34.1;
- zero Lua/C#/Harmony patches;
- zero exact top-level definition collisions with Barotraumatic.

Representative mission targets:
- `huntinggroundsnoreward10DH` — 凝视深渊;
- `huntinggroundsnorewardEND1DH` — 深渊共舞;
- `huntinggroundsnorewardEND3DH` — 机械侵袭;
- `killmolochblack11DH` — 摩螺克神速种;
- `killgiantspineling10DH` — “冈钉”达因斯雷夫;
- `killcrawlerswarm10DH` — 爬行者之母歼灭战;
- `outposteventsDHH` — station event set.

Promotion smoke:
mission-board availability, station event trigger, reward completion, and aggregate encounter pressure beside Barotraumatic. This candidate should be judged primarily on pacing and performance, not compatibility fear.

## XCOM:TFTA — 3428506670

Static facts:
- root manifest is current 1.15.34.1;
- 1,148 definition candidates;
- 77 Lua hooks;
- 7 Harmony patch sites / 5 exact C# method targets in the root;
- zero exact top-level definition collisions with Barotraumatic in the current package audit;
- Alien Intelligence patch adds 12 Harmony patch sites and 15 exact method targets.

Representative mission/event targets:
- `XCOM_ocean_floater`, `XCOM_ocean_Muton`;
- `XCOM_ocean_Cyberdisc1..5`;
- `XCOM_TheGateKeeper`;
- `ADVENT_Retaliate1..4`;
- `XCOMmissionset1..5`;
- `XCOMmissionset_WFA`, `XCOMmissionset_ADVcity`;
- `XCOM_Welcome` / `XCOM_Welcome2`.

Alien Intelligence exact AI targets that matter for coexistence:
- `AIObjectiveCombat::Attack`;
- `AIObjectiveCombat::Move`;
- `EnemyAIController::Update`;
- `HumanAIController::Update`;
- plus projectile visibility/raycast and animation targets.

Because Kubek overlaps the first combat/crew targets, XCOM remains isolated even if its standalone runtime passes.

Isolated smoke sequence:
1. dependency-complete server compile and real round start;
2. round transition / `GameSession::EndRound` because XCOM patches this lifecycle;
3. one basic alien interception mission;
4. one ADVENT/cover-AI encounter;
5. one XCOM outpost/base transition;
6. only after those pass, consider an explicit Kubek coexistence experiment—never default-stack by assumption.

## Enhanced Pirates patched route

Compile/round proof is no longer the only gate. The next behavior targets are:
- hostile-sub crew reload/resupply behavior around `AIObjectiveLoadItem.IsValidContainable`;
- turret ownership/operation around `Turret.CrewAIOperate`;
- enemy-sub navigation;
- if Adaptive Europa is added, `ShipCommandManager.UpdateNavigation` patch-order semantics.

These must be behavior-tested even when both assemblies load because the shared methods can produce silent AI regressions.
