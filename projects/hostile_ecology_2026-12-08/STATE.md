# Hostile Ecology Route — 2026-12-08

Target: Barotrauma **1.15.34.1**, Simplified-Chinese-first, with **Barotraumatic + Kubek Advanced AI** as the baseline.

## Objective

Build a layered hostile ecosystem where player power can scale without trivializing combat. The route covers monsters, bosses, pirates, hostile factions, bounties, enemy submarines, boarding combat, enemy weapons, event pressure and combat AI.

This route is deliberately separated from the general collection branch. It does not change the live player profile.

## Baseline

- **Barotraumatic — 2518816103**: MAIN global hostile-event / monster baseline. Existing project evidence already proves the current Barotraumatic route and Chinese closure in the 1.15.34.1 collection.
- **Kubek Advanced AI — 3822006749**: MAIN crew/combat-AI baseline. Existing dedicated-server evidence is PASS with the current 3.5.2 branch. Kubek installs combat/aim/turret/crew gates, so any hostile-human AI mod must be checked for behavioral overlap rather than assumed compatible.

## Round 01 findings

### Enhanced Pirates and Faction Bounty — 3790825866

Target disposition: **MAIN, activation gated**.

Why it is high-value:
- dedicated hostile-submarine and hostile-faction layer rather than another generic monster pack;
- defines a tiered enemy-human progression through a boss tier;
- custom enemy-sub crew compositions and hostile-sub pools;
- combat missions for Coalition / Separatist lines;
- Lua enemy behavior for looting weapons/ammo, resupplying fuel/batteries/oxygen, suit selection, critical-system repair, ballast draining and ladder firing;
- current author balance doubles hostile-sub hull HP and doubles enemy crew range/detection distance.

Blocking risks:
1. It requires **Better Submarine Upgrades — 3786423733**.
2. The Better Submarine Upgrades Workshop page also declares Enhanced Pirates as a required item, forming a Workshop dependency cycle.
3. Better Submarine Upgrades still documents its tested game version as 1.13.4.0.
4. Recent public feedback includes a 2026-12-02 report that the new version did not work normally.
5. It generates many hostile AI actors and explicitly warns about performance.
6. It changes hostile human AI behavior in the same broad domain where Kubek installs global combat/crew gates. Exact method/hook overlap has not yet been proven safe.

Promotion gate: current-package definition extraction + Kubek hook collision audit + 1.15.34.1 server smoke.

### XCOM:TFTA — 3428506670

Disposition: **OPTIONAL isolated high-intensity route**.

Current surface:
- very broad WIP campaign/total-conversion scope: monsters, missions, maps/outposts, wreck/UFO content, equipment, weapons, medical, environment and gameplay mechanics;
- prerequisites include LuaCs, Affliction Resistance Rework(Cs) 3561979908, Vanilla_Components_Expanded 3606054332, and XCOM Alien Intelligence Patch 3797834409;
- the AI patch changes selected intelligent alien infantry to take and hold cover;
- the root explicitly changes map rules and instructs users to place XCOM below DynamicEuropa / other map-rule changes;
- current root labels itself test version v0.94 / WIP;
- recent public comments include multiplayer/outpost failure reports, including process termination around XCOM military-base entry, although the author also reports fixes for some recent issues.

Decision: do **not** stack XCOM into MAIN until an isolated XCOM profile passes. It is large enough to be a separate combat campaign, not a casual additive enemy pack.

### AVP

**AVP-Aliens — 2510534927: OPTIONAL.**
- Current and actively updated in the project crawl.
- Adds a large Xenomorph roster, missions and map spawning.
- Full lifecycle from facehugger through Xenomorph and queen paths.
- Author explicitly aims to let Xenomorphs and base fauna coexist.
- Existing collection research found **AVP-Aliens CN patch — 3659141035**.

**AVP-Predators — 2542258497: OPTIONAL.**
- Adds three Yautja tiers (unblooded, blooded, elite), armor and eight weapons.
- Author answered that compatibility with Barotraumatic / DynamicEuropa should work as far as they are aware.
- Still needs current-package identifier and spawn-event collision audit.

AVP is a better additive candidate than XCOM for the default ecology, but its combined spawn pressure with Barotraumatic must be measured.

### Other candidates

- **高难狩猎 — 2750789266: OPTIONAL**: combat-mission layer; station navigation-terminal mission acquisition, station-defense event and altered weapon/monster strength. Good for opt-in mission density, not a global baseline.
- **Evil Fish That Kills You — 3637873201: OPTIONAL**: single late-difficulty boss/set-piece candidate; useful as a boss slot because it does not duplicate an entire ecosystem.
- **Astrobiology — 3745737955: OPTIONAL support ecology**: non-hostile species with separate spawn events; author states it adds rather than replaces spawn events and reports Barotraumatic compatibility. Useful to keep the world from becoming 100% combat encounters.
- **Barotraumatic Nightmare — 2538084355: HOLD / stress profile**: intentionally cranks Barotraumatic event pressure toward constant waves; load order is explicitly Nightmare above Barotraumatic. This defeats layered pacing if enabled in MAIN.
- **EuropaWar — 2902324647: HOLD**: strong conceptual fit (>40 human/alien/Cthulhu enemies) and native Chinese, but broad overlap with Barotraumatic and an older root. The author's compatibility statement is only “it seems yes”; this is insufficient for MAIN.
- **Improved Husks — 2085783214: HOLD**: explicitly overrides Husk Infection, Husk Stinger, Calyxanide, Human Husk, Husk and Crawler Husk. Old root and high override surface.
- **Enhanced Husks — 3101033027: HOLD**: even broader override surface and current Steam compatibility warning. The 2026 ecosystem contains compatibility patches, but the root itself is not a safe default candidate.

## Current target architecture

MAIN target (after gates):

**Barotraumatic + Kubek + Enhanced Pirates/Faction Bounty (+ its required Better Submarine Upgrades only if the dependency/runtime gate passes).**

OPTIONAL layers:
- AVP-Aliens + CN patch;
- AVP-Predators;
- 高难狩猎;
- late-game boss modules;
- Astrobiology as non-hostile ecosystem contrast.

Isolated alternate:
- XCOM:TFTA + required AI/framework prerequisites.

HOLD:
- Barotraumatic Nightmare as stress profile;
- EuropaWar until current compatibility proof;
- Improved/Enhanced Husks until override collisions are resolved.

## Evidence boundary

Round 01 uses:
- current repository crawl / selection artifacts;
- existing KUBEK and Barotraumatic runtime evidence;
- current Steam Workshop descriptions, requirements and public issue comments.

Third-party Workshop packages are **not** committed into this repository. Package-level work records only hashes, manifests, identifiers, override relationships and hook signatures.

The local Windows Operator was unavailable during this round, so current package extraction for Enhanced Pirates/XCOM/AVP remains an explicit gate rather than being guessed.

## Next executable work

1. Acquire current package manifests from an existing Workshop cache without touching the live profile.
2. Extract ContentPackage dependencies and file categories.
3. Extract identifiers from Character, RandomEvents, Missions, NPCSets, Items and Submarine definitions.
4. Extract Lua/C# hook targets for Enhanced Pirates and XCOM AI patch.
5. Compare those hooks against Kubek 3.5.2 combat/crew gates.
6. Build isolated server profiles and run: BASE → +Enhanced Pirates → +AVP → XCOM isolated.
7. Promote only combinations that pass definition collision + startup + mission/spawn smoke.


## Round 02 expansion

The second pass searched the current 7,033-object crawl for missing hostile-ecosystem roles rather than more generic creature packs.

### Promotion candidates

- **Adaptive Europa — 3810623890**: campaign-persistent tactical adaptation is a materially different difficulty axis from stat inflation. Species remember how the crew fights them and change behavior over multiple stages. This is the strongest newly found candidate for keeping a powerful player fleet tactically challenged. It remains OPTIONAL until its server-side hook targets and CPU cost are measured beside Barotraumatic + Kubek.
- **Anomalous Artefacts — 3169653196**: high-value wreck/ruin threat module aligned with the Enhanced Armaments ecosystem. It fills the interior-exploration combat gap instead of duplicating open-water monsters. Current public feedback includes a mission portrait/prefab issue, so runtime promotion is gated.
- **Fake Mission — 3844806077**: adds reputation-dependent false contracts, traps, rescues and faction conflict around beacon stations. This can supply hostile faction unpredictability without another monster roster, but its mission/event definitions must be diffed against Enhanced Pirates and Barotraumatic.
- **Sellable Pirates — 2810462005**: useful support module for the pirate combat loop because captured pirate vessels become marks/XP. It is not an enemy-strength mod by itself; value depends on clean lifecycle integration with the selected hostile-sub system.
- **Time of Sins — 3776732396**: retained as an isolated faction-war route because corporate warfare, mercenary pirates and border conflict are highly relevant but the package is broad enough to overlap the existing T.S.M and pirate/event stack.

### Boarding design references

- **Dickard's Wrath — 3382275716** demonstrates self-propelled enemy boarding pods for Clowns, Husks and Pirates. The whole mod is HOLD because it requires DynamicEuropa + Barotraumatic and also changes jobs, Husk behavior and balance.
- **BT-EW-T.S.M EventSet ALPHA — 3146260597** demonstrates direct boarding through ballast tanks and airlocks. The package is HOLD/reference-only because it carries many hard dependencies, overrides EventManagerSettings and most vanilla creature definitions, and currently has a missing-prefab report.

The preferred MAIN design remains layered:
1. Barotraumatic owns broad encounter pressure and monster variety.
2. Kubek owns friendly/crew combat competence.
3. Enhanced Pirates is the preferred hostile-human / enemy-sub layer if its dependency/runtime gate passes.
4. Adaptive Europa is the preferred tactical-scaling candidate if its hook/performance gate passes.
5. Wreck/ruin, boss, boarding and faction-trap layers remain narrow OPTIONAL modules rather than one giant replacement pack.


## Round 03 runtime checkpoint

Newest cross-route runtime evidence is recorded in `ROUND_03_RUNTIME.md`.

- COMBAT baseline: Windows dedicated startup PASS.
- COMBAT + Adaptive Europa: Windows dedicated startup PASS.
- Adaptive Europa 30-Crawler / 60-second A-B: mean CPU ratio 1.349 and p95 CPU ratio 1.400 versus COMBAT. This is a performance gate, not an automatic rejection, because the tactical-adaptation role is unique.
- Raw Enhanced Pirates 3790825866: confirmed 1.15.34.1 C# compile failure on removed `SubmarineInfo.IsEnemySubmarine` and `Turret.ActiveUser` APIs.
- The fail-closed Enhanced Pirates compatibility recipe now applies cleanly and reaches a real Linux dedicated round. The remaining red signal is a Kubek Linux CI path exception, not a new Enhanced Pirates compiler failure. Windows patched-stack and shared-method behavior proof remain required.
- AVP additive runtime, isolated XCOM runtime, the lower-coupling pirate fallback, patched Enhanced Pirates on Windows, and patched Enhanced Pirates + Adaptive are now separate cloud gates so no single candidate stalls the route.


## Round 04 Windows wave checkpoint

- AVP-Aliens + CN beside Barotraumatic + Kubek: Windows DedicatedServer startup PASS, zero hard errors. Interactive round/mission pressure remains gated.
- Original pirate/faction route 3006663408 beside Barotraumatic + Kubek: Windows startup PASS, zero hard errors; now a proven lower-coupling fallback candidate.
- XCOM isolated dependency-complete profile: current-version blocker confirmed. Vanilla_Components_Expanded cannot load System.Collections.Immutable 9.0.0, and XCOM root fails current C# API compilation at Inventory.IsLimbIntactForSlot plus an unresolved LINQ Any call.
- Windows redirected-stdin was identified as a harness limitation for round-start; Windows gates now score compile/load/startup separately from interactive round proof.


## Round 05-08 consolidated checkpoint

### Patched Enhanced Pirates

- The fail-closed four-site 1.15.34.1 compatibility recipe now has both a real Linux round-start proof and clean Windows compile/load/startup proof.
- Patched Enhanced Pirates + Adaptive Europa also reaches clean Windows startup with zero material hard errors.
- Raw Workshop 3790825866 remains unsuitable; the compatibility copy is the supported route.

### Narrow AI ownership layer

Exact source audit reduced the shared-hook problem from generic collision fear to two concrete decision domains.

1. `AIObjectiveLoadItem.IsValidContainable`:
   - Kubek and Enhanced Pirates both override exactly the same battery/oxygen refiller domains.
   - Collection ownership assigns those two domains to Kubek.
   - EP weapon-ammo restock remains enabled.

2. `ShipCommandManager.UpdateNavigation`:
   - Adaptive Europa exposes `AdaptiveEuropaRaiders.Owns(sub)` for its special Raider state machine.
   - EP navBefore/navAfter yield only while that predicate is true.
   - EP normal hostile-sub pursuit/retreat/ram remains enabled.

`Turret.CrewAIOperate` does not require an ownership shim: EP is an After observer and Kubek is a conditional postfix/top-up path.

Windows ownership-stack run 47896845879 passed every step, including both compatibility patches and final compile/load/startup.

### Additive hostile-content Windows gates

The following profiles now have clean Windows compile/load/startup evidence beside Barotraumatic + Kubek:

- AVP-Aliens + CN patch.
- AVP full stack including the old-manifest Predators package.
- High Difficulty Hunting.
- Evil Fish That Kills You.
- original lower-coupling pirate/faction route 3006663408.
- Better Submarine Upgrades.
- Fake Mission.
- Anomalous Artefacts.

Time of Sins also passes a dependency-complete **isolated** Windows startup profile.

Startup is not treated as campaign/AI behavior proof. Behavior gates are documented separately.

### Static collision refinements

- AVP-Aliens, AVP-Predators and High Difficulty Hunting have zero exact top-level definition collisions with Barotraumatic in the current package audit.
- Evil Fish has one exact collision with Barotraumatic: `Item::fishscale`; startup remains clean, so loaded-definition semantics are the remaining question.
- Better Submarine Upgrades, Fake Mission and Anomalous Artefacts have zero exact top-level definition collisions with both Barotraumatic and Kubek.
- Improved Husks 2085783214 and Enhanced Husks 3101033027 share a large set of identical affliction/item/event IDs and are mutually exclusive alternatives, not stackable additions.
- Time of Sins is current-version but broad: package audit finds exact `AIObjectiveCombat.Move` overlap with Kubek plus wide combat/projectile/turret domains. Keep it isolated from the default hostile stack.
- BT-EW-T.S.M EventSet ALPHA collides with multiple generic event-set IDs used by AVP/EuropaWar/Husk routes; it remains an explicit compatibility/event-topology experiment rather than a free additive pack.

### XCOM blocker decomposition

XCOM root compatibility is no longer the main blocker.

The collection patch:
- makes `System.Linq` available to the server-side prosthetic code;
- turns the removed `Inventory.IsLimbIntactForSlot` compile-time reference into a fail-closed optional reflection lookup.

Those root errors disappear in the patched probe.

The active blocker is required `Vanilla_Components_Expanded` 3606054332:
- current Barotrauma server ships `System.Collections.Immutable 8.0.0.0`;
- VCE binaries reference `System.Collections.Immutable 9.0.0.0`;
- VCE also throws `Field not found: Barotrauma.ItemPrefab.tags` on 1.15.34.1;
- the Workshop package contains compiled DLLs but no C# source.

A focused VCE/current-ItemPrefab binary bridge audit is the next XCOM step. XCOM remains isolated regardless because its Alien Intelligence patch overlaps Kubek/Adaptive controller methods.

## Latest checkpoint — Round 13

Current authoritative follow-up: `ROUND_13_CROSS_PLATFORM_CLOSURES.md`.

- XCOM:TFTA isolated route: Windows compatibility bridge PASS + Linux real `XCOM_ocean_floater` PASS + isolated campaign create/initial-round/end/restart/save-reload/resumed-round PASS (run `47983004546`). API recovery is closed; remaining XCOM work is outpost-heavy evolution, multiplayer and longer soak.
- EuropaWar: real `killEWmonster1` mission PASS; isolated OPTIONAL, not MAIN.
- Military x Enhanced Pirates bridge: both EP and EP+Adaptive Windows profiles PASS.
- Evil Fish: material `fishscale` collision repaired by fail-closed namespace patch; real `killfish` round PASS; semantic audit run `47983755888` proves 1 renamed prefab + 12 renamed character loot/drop references. Namespace patch is mandatory; only balance/economy soak remains.
- Fake Mission: campaign create/end/restart/reload PASS plus final static reward guard audits PASS; direct repeated-settlement A/B remains.
- AVP-Aliens and High Difficulty Hunting: real mission + ~120-second pressure subprofiles PASS even though the aggregate behavior workflow later failed on the separate Raider assertion.
- Adaptive Raider: real `ae_raiders_small` round healthy. The focused dual-side instrumentation now owns the remaining question: prove Adaptive bind/navigation activity and whether EP EnemyScaling enters the same submarine at all.

## Current profile handoff

- Current profile authority: `HOSTILE_PROFILES_V2.md`.
- Machine-readable roots/patch/isolation table: `HOSTILE_PROFILE_ROOTS_V2.csv`.
- `HOSTILE_PROFILES_V1.md` is retained as history and must not override V2 runtime status.


## Latest correction — Round 14 LuaCs harness

Authoritative corrections:
- Round 14: `ROUND_14_LUACS_HARNESS_REPAIR.md`.
- Round 15: `ROUND_15_CAMPAIGN_AND_LUA_API_REPAIR.md`.

Current facts:
- Production V4 already includes LuaCsForBarotrauma 2559634234. Reduced hostile profiles now include it explicitly.
- `ae_raiders_small` is campaign-only; a mission-mode round can accept the ID but cannot prove Adaptive's `ourMission()` binding. The real gate now starts a fresh campaign, forces Adaptive's own outpost unlock in a temporary copy, selects the unlocked route, and starts the next campaign round.
- Current Enhanced Pirates source has two stale `ptable["isEmergency"]` accesses. Barotrauma 1.15.34.1 exposes `CalculateImportance(bool hostilesOnBoard)`; the fail-closed patch now rebinds exactly two references to `hostilesOnBoard`.
- Campaign run 47999290349 exposed that key mismatch plus separate stack-overflow/index exceptions. The new patch is being runtime-revalidated; do not assume the other exceptions share the same root.
- Explicit-LuaCs behavior run 47999644895: baseline and Fake Mission campaign A/B pass; AVP/HDH pressure evidence remains usable; the Adaptive mission-mode subprofile is invalid for ownership because it has no spawned Raider submarine.
- Explicit-LuaCs behavior wave 14: run 48001764784 completed. AVP Aliens, High Difficulty Hunting, and EP+Kubek+Adaptive normal pirate1 all PASS 24-sample pressure with zero hard/command errors; Adaptive mission-mode ae_raiders_small remains an invalid ownership harness because it spawns no Raider.
- Campaign outpost unlock run 48001839021 confirms two Raider routes unlock. Direct `CampaignMode.LoadNewLevel()` inside roundStart was rejected as reentrant; the current harness drives the route after roundStart returns via `campaigninfo`, `campaigndestination 0`, `end`, and `start`.
- Campaign run 48003816986 failed before the next round: the single-connection outpost unlocked one Raider route and selected index 0, but `end` emitted no expected end marker and the harness aborted before `start`. The `isEmergency` key error is absent; MoonSharp stack-overflow/index exceptions remain.
- Current focused campaign runtime: run 48004957088, in progress; it now sends `end` then `start` and uses the second non-outpost round as transition proof.
- EP exception isolation A/B: run 48005201946 in progress (duplicate latest run 48005274673 pending); compares full stack against a temporary copy with only ShipCommandTweaks disabled.

Next: close the campaign Raider bind/nav gate, isolate any residual EP Lua exceptions, then consume current World MAIN V6, accepted fleet and military COMBAT/FLEET results for combined hostile validation.

Cross-route evidence consumed: military branch run 47976747989 passed a real round on exact T.S.M heavy fire-support submarine 「关外」 with Barotraumatic + Kubek + Enhanced Pirates + expanded military bridge; zero hard errors; bridge targets=7/7, itemsets=18, weapons=18, ammo=36, blockerSkips=0, missingPrefabs=none; AdvancedArmor repair bridge ready with 0 failures. This run excludes Adaptive. Later military run 47977466040 fails on a separate SAFS hide duplicate-affliction issue; do not duplicate that route's fix.


## Latest correction — G3 natural Raider + EP production closure

Authoritative current facts:
- Enhanced Pirates production compatibility is no longer blocked by ShipCommandTweaks recursion. Run `48102144646` passes the **FULL EP+Kubek+Adaptive** server/campaign/round with **0 stack overflows, 0 index-range errors, 0 hard errors** after the production patch neutralizes only global Character order hooks 5/6. G4/G5/G6/G7/G8 remain evidence-gated; do not revive the old full-stack blocker.
- Adaptive Europa natural Raider G3 is closed by run `48106114820`: six independent fresh campaigns, native `UnlockAround(false)` only, 6/6 runtime-pass, 5/6 natural positive trials, real `ae_raiders_small` / `ae_raiders_medium`, and hard_errors=[] in all trials. No force unlock is used for this G3 claim.
- Adaptive G4 remains open: the remaining requirement is real Raider submarine bind/navigation state, not mission-menu visibility. The Raider prefabs are hidden campaign-only encounters by design.
- Final hostile G8 must be rebuilt against the current strong Fleet/Military baseline (D-15 + accepted military stack) rather than treating old vanilla/Guanwai-only rounds as final-composition proof. See `CROSS_ROUTE_FLEET_MILITARY_ALIGNMENT_V1.md`.
- High Difficulty Hunting G4 remains a control-harness task until the exact `killcrawlerswarm10DH` prefab is instantiated and its state/completion is observed. Earlier random MissionMode fallbacks are not mod failures.


## Latest correction — exact High Difficulty Hunting G4

- Run `48113387974` is the authoritative High Difficulty Hunting candidate G4 proof on Barotrauma 1.15.34.1.
- The test no longer relies on the server `mission <id>` lobby command, which selects mission **types** and caused unrelated vanilla/BT fallbacks in earlier red harness runs.
- In a real running level, the harness resolves the authored `MissionPrefab` `killcrawlerswarm10DH`, instantiates its real `MonsterMission` with current level locations, calls the normal `Start(Level.Loaded)`, then lets the real mission `Update` state machine run.
- Exact runtime receipt: start succeeds at `state=0`; after the authored mission monsters are eliminated, the same exact mission reaches `state=1` repeatedly, with `failed=false`, zero hard errors and zero command errors.
- This closes **G4 candidate behavior/state**. It does **not** yet claim campaign reward settlement, G5, G6, G7 or final-composition G8.
- Adaptive candidate G4 has been separated from EP combination topology: candidate G4 now runs LuaCs + Adaptive only; EP pirate-route occupancy is retained as an explicit G8 cross-stack problem rather than a lower-gate blocker.


## Latest checkpoint — 2026-12-09 production G4 + World V8

Authoritative current facts:

- **Adaptive Europa candidate G4 is now closed.** Actions run `48150438548` / job `147775802271` passed the real production campaign protocol. The source-outpost selected `ae_raiders_small` with `forced=false`, a connected protocol client sent ManageCampaign + ManageRound, the next real travel round contained active `ae_raiders_small`, real `DugongPirate` loaded, and Adaptive emitted both `HOSTILE_AE_BIND` and `HOSTILE_AE_NAV phase=lurk own=true`. Hard errors = 0, command errors = 0. See `ADAPTIVE_G4_PRODUCTION_2026-12-09.md`.
- The previous “selected Raider but no active travel mission” failures were harness-order failures: the harness ended the source outpost before committing production selection. They are not candidate regressions.
- **World MAIN authority is V8**, exact SHA-256 `0cea5e4440cd8180ebf93e88c0a2742316be53fc4ce97fbdf0d0b47f678a6d9d`. Exact V8 G6 and G7 are both PASS_PROFILE (Actions `48142632141` and `48142151125`). Use `HOSTILE_WORLD_FULL_G8_INPUTS_V1.json` for current cross-route inputs; do not fall back to V7/V6.
- **Enhanced Pirates current blocker is narrower than earlier notes.** In the current matched campaign, disabling only ShipCommandTweaks global Character order hooks 5/6 does **not** clear recursion, while disabling the whole ShipCommandTweaks module does. A 1-4 vs 7-9 direct-hook group bisection is running. Do not revive the obsolete claim that 5/6 alone are the production root cause.
- **Astrobiology G3 remains open**, but its prior single-round zero-spawn sample is not a compatibility failure. Current authored XML uses campaign event sets at distance milestones 0.15/0.40/0.60/0.80 and `characterfile` references. A six-independent-seed, four-milestone natural matrix is running without event/spawn commands.
- Final combined G8 now has an explicit order contract and validator. No probe/test-only payload may enter the final profile.

Current blocking sequence:
1. finish EP ShipCommandTweaks exact hook isolation and production-safe repair;
2. close Astrobiology natural G3;
3. freeze patched EP identity/order with the already-closed Adaptive G4;
4. materialize exact World V8 + Fleet/Military FULL + hostile candidate;
5. run exact combined G5 → G6 → G7 → G8.
