# Cloud integration status — 2026-12-08

Target: Barotrauma 1.15.34.1, Simplified-Chinese-first curated collection.

## Authority

- Current integration branch: `integration/cloud-continuation-2026-12-08`.
- Historical baseline: `latest-unrestricted-cn-2026-12-07`.
- Do not merge `main` wholesale: it is diverged.
- Route branches are evidence producers. Final composition/promotion is decided here.
- Current generated profiles are under `global_compat/generated/`; content/order, runtime, candidate and vessel evidence are persisted under `global_compat/*_results`.

## Current profile topology

- **CORE**: accepted neutral baseline.
- **FULL**: BetterHealthUI + Kubek + Tactical Sonar composition plus accepted high-value extensions.
- **COMBAT**: Kubek + Tactical Sonar combat baseline plus accepted military extensions.
- **FLEET**: neutral baseline plus latest role-balanced `final_complete` fleet.
- **EXPERIMENTAL**: isolated alternates and promotion candidates; failures here do not block CORE.

Latest static composition gate: PASS.
Latest persisted counts before the next exact-hash convergence run:
- CORE: 15 Workshop + 4 local support.
- FULL: 22 Workshop + 6 local support.
- COMBAT: 19 Workshop + 5 local support.
- FLEET: 23 Workshop + 5 local support.
- 17 named experimental variants are modeled.

## Cross-route content/order gate

Latest fresh content audit:
- 30/30 current Workshop targets downloaded.
- 0 missing downloads.
- 0 material ERROR findings.
- FULL / COMBAT / FLEET dependency order re-generated from fresh current package metadata.
- `profile_order_pass=true` for all three.
- Translation binding drift is checked against explicit validated root versions, not the support package's own modversion.

Important evidence:
- `global_compat/content_results/CROSSROUTE_CONTENT_AUDIT_V1.json`.

## Runtime gate

One complete composed run has already passed all six checks:
- FULL Windows compile/start: PASS.
- FULL true PTY round-start: PASS.
- COMBAT Windows compile/start: PASS.
- COMBAT true PTY round-start: PASS.
- FLEET Windows compile/start: PASS.
- FLEET true PTY round-start: PASS.

That run preceded the fresh content-order profile regeneration, so its hashes are not used as final READY evidence. The runtime workflow has been changed to consume the persisted content-audited XML directly; an exact-hash rerun is the authoritative successor.

## FLEET

Fleet route static sweep:
- 2,601 parsed player-submarine candidates.
- current latest MAIN: 9 role-complete vessels including the T.S.M `关外` baseline.
- latest route also retains a large OPTIONAL/HOLD library; static rank is not client-driving acceptance.

Current MAIN selected vessels:
- ATTACK: Bastion F 1.06; 双鱼座~Pisces.
- BATTLESHIP: CRUX 欧若拉号 MK-X; [LRSS] D-15歼星舰; T.S.M 关外 baseline.
- CARRIER: 海夜曲级洋誓歌号; Humpback Großreinigung.
- SUPPORT: Typhoon-Is-C -100th-; 奇点级.

Fresh all-field vessel audit found narrow player-visible English residues on Pisces / Guanwai / Humpback / Typhoon. Rather than dropping high-value ships, integration adds:
- `QYZ Fleet MAIN CN Runtime 1.0`
- 40 mapped ItemLabel literals total
- exact-submarine scoped
- no hull/wiring/AI/balance modifications.

The vessel runtime gate now requires real patch log evidence on the four affected vessels in addition to exact selection and true round start.

## QOL

- BetterHealthUI V4 remains inherited client PASS.
- BetterFabricatorUI remains MAIN support.
- ConditionBars Fixed is source-audited and has a narrow 4-key CN closure; client UI/perf acceptance remains.
- old ConditionBars is not stacked with the fixed fork.
- Crew Health Display remains code/UI/client/performance gated.
- Improved Quick Interactions remains C# pollution HOLD.

## Military

Current composed military MAIN:
- Enhanced Armaments
- S.A.F.S
- AdvancedArmor
- Ssparky's Gunnery
- Ammo Storage
- BetterFabricatorUI as industrial support.

Evidence:
- composed server runtime PASS;
- 639 unique top-level item IDs;
- no cross-package duplicate Item IDs;
- no shared concrete Override targets.

Expanded MAIN + FFE + Tidebreaker:
- 868 unique Item IDs;
- 0 duplicate IDs;
- only three intentional EA↔FFE Job integrations;
- runtime PASS;
- current-version FFE and Tidebreaker CN closure PASS.

DDA remains HOLD_RUNTIME_BLOCKED: VCE 2.1.0 first needs Immutable9 and then fails the current `ItemPrefab.tags` ABI, with broad job/world overlap still unresolved.

## Hostile ecology

- Barotraumatic + Kubek remains the baseline architecture.
- AVP full stack, High Difficulty Hunting and Evil Fish have current Windows loadability evidence.
- Adaptive Europa loads with the combat baseline; short 30-Crawler A/B showed CPU pressure and it remains behavior/performance gated.
- raw Enhanced Pirates reconstruction fails removed 1.15.34.1 APIs.
- fail-closed patched Enhanced Pirates loads on Windows, including +Adaptive, but hostile AI item/turret/navigation semantics remain unproven, so it is not default COMBAT yet.

## World / exploration

New Wrecks route has advanced to **MAIN_READY**, not unconditional MAIN:
- current server/Lua clean;
- fresh campaign creation PASS;
- save PASS;
- campaign reload PASS;
- 8/8 deterministic real rounds reached Round started;
- a real New Wrecks target was naturally generated;
- the production CN runtime layer produced a positive live ItemLabel patch hit.

The remaining material gate is actual Movable/Sellable Wrecks recover/move/sell interaction with a real client (or a faithful equivalent). Do not promote New Wrecks into default FULL until that interaction closes.

DynamicEuropa remains isolated experimental because of DLC/new-campaign/removal and broad world-override risk.

## Performance / freeze

Current preferred performance route remains:
- LuaCs
- Enhanced Loading 2.2
- Rebound Guard 0.4.17
- Shadow Culling 3.2.3

Current machine lifecycle gate: PASS.
- main server lifecycle ready: true.
- FULL server lifecycle ready: true.
- vanilla/framework/Enhanced Loading/Rebound/Enhanced+Rebound two-round Start→End lifecycle: PASS.
- FULL repeated two-round lifecycle: PASS.
- Rebound feature state equals isolated MAIN trio: 18 installed paths + same three guarded fail-closed paths.
- ItemOptimizer current package remains incompatible on 1.15.34.1.
- previous complete client freeze remains unattributed.

Still client-only: Shadow Culling render/frame-time/disposal, Enhanced Loading client efficacy/worker cleanup, real multiplayer Rebound behavior, and freeze/hang capture if reproduced.

## Active convergence gates

1. Exact-hash FULL / COMBAT / FLEET Windows + true round-start rerun against persisted content-audited XML.
2. Nine-vessel FLEET true round-start with required live CN-patch evidence on the four affected vessels.
3. Experimental candidate runtime matrix convergence.
4. Final client-only gates: M&S move/recover/sell, fleet driving/AI/drone/FPS, Humpback current-client acceptance, subjective performance/freeze reproduction, multiplayer behavior where relevant.

No broad discovery restart is required. New route work should be successor/hardening or targeted leak detection, not another generic Workshop crawl.


## 2026-12-08 03:58Z intake refresh

This section supersedes stale route details above when they conflict.

### Global compatibility successor
- latest `compat/global-adversarial-2026-12-08` static gate is PASS;
- CORE / FULL / COMBAT are READY there;
- isolated experimental failures no longer block the safe-stack static gate;
- FLEET remained blocked only because that branch was still using an older vessel roster with visible-English blockers.

### FLEET accepted-roster intake
- fleet route authoritative index is now `ACTIVE_FLEET_INDEX_V1.json` with status `ACCEPTED`;
- source state: `EXTENDED_8SHIP_DTVN`;
- deployable roster: 8 ships, exactly 2 ATTACK / 2 BATTLESHIP / 2 CARRIER / 2 SUPPORT;
- accepted roster:
  - Bastion F 1.06;
  - 潜龙级-镇海;
  - CRUX 欧若拉号 MK-X;
  - [LRSS] D-15歼星舰;
  - DTV-N;
  - 海夜曲级洋誓歌号;
  - 奇点级;
  - 海鲨号MK1.
- DTV-N visible-English-after is zero and its four child craft have runtime PASS evidence.
- integration `global_compat/generated/FLEET.xml` has now been replaced with this accepted roster while retaining the current global baseline/support versions.
- the replacement automatically triggered both composed runtime regression and actual-vessel round probes.
- client-safe sibling profile `profiles/QYZ_FLEET_ACCEPTED_NO_SHADOW_CLIENT_V1.xml` is preserved for local testing while Shadow Culling remains client-gated.

### Local Windows client performance evidence
- durable report: `projects/local_client_evidence_2026-12-08/LOCAL_CLIENT_AB_REPORT_V1.md`;
- Shadow OFF control: fresh Orca II campaign -> real GameScreen -> movement -> save PASS;
- Shadow ON: exact same Orca II save loads successfully, so Shadow is not an unconditional startup blocker;
- a fresh Guanwai/Shadow-ON path reproduced a persistent rendered-black transition while the process remained responsive and CPU/GPU-active;
- historical complete freezes remain UNATTRIBUTED;
- integration policy: Shadow Culling is client `HOLD / A-B_ONLY` until fresh-Orca Shadow-ON and Guanwai Shadow-OFF causal tests close.

### Military successor
- old statement “DDA remains blocked by VCE Immutable9/ItemPrefab.tags” is stale as a server-only statement.
- route now rebuilds upstream VCE source commit `cb4a0fa1fbbb2f5f05ca02627489ca11bd3b030a` for Barotrauma 1.15.34.1 / Immutable8.
- rebuilt-VCE + DDA Windows Dedicated Server result: `server_started=true`, `material_error_count=0`, `pass=true`.
- this is a major ABI closure but not yet a default promotion: client/server pair, real DDA profile behavior and wider route semantics remain gated.
- composed military MAIN and expanded optional runtime workflows are green.

### QOL successor
- candidate intake has grown to 70 IDs on the QOL route.
- current recommended staging profile has dedicated-server dependency closure + startup + true Round started PASS, with zero compile/package errors and zero start rejection.
- newly validated successor waves include AI Gear Up, Let Me Craft It, 63 Stack, Press R to Reload, AutoRecycleLoot, Display Ruin Map and Simple Scannable Plants.
- remaining decisive gate is Windows-client combined acceptance.
- local C# testing must explicitly enable the active Workshop LuaCs session; earlier client observations made while `IsCsEnabledForSession=false` are not accepted as ConditionBars/script-C# client proof.

### Hostile ecology Round 13
- XCOM isolated route: Windows full startup PASS + Linux real `XCOM_ocean_floater` round PASS with current XCOM/VCE compatibility bridges.
- EuropaWar: real `killEWmonster1` mission PASS; remains isolated OPTIONAL.
- Enhanced Pirates bridge: EP and EP+Adaptive Windows profiles PASS.
- Evil Fish: `fishscale` collision repaired by fail-closed namespace patch; real `killfish` round PASS.
- Fake Mission: campaign create/end/restart/reload PASS plus reward-guard audits; repeated-settlement A/B remains.
- Adaptive Raider: real `ae_raiders_small` round healthy; EP yield ownership marker is the remaining narrow semantic gate.

### Performance successor
- FULL repeated lifecycle remains PASS.
- valid 32-client Rebound A/B completed with 32/32 clients entering game and zero disconnects.
- optimized aggregate vs baseline:
  - avg update ms ratio 0.9946;
  - p99 update ms ratio 0.9775;
  - allocation MB/s ratio 0.9677;
  - avg network ms ratio 0.9404;
  - p99 network ms ratio 0.9444;
  - network ms/s ratio 0.9404.
- max update spike worsened in the sampled optimized runs, so promotion is based on whole-system benefit, not a claim of monotonic improvement on every metric.
- a new Rebound parallel-path 32-client isolation benchmark is currently running on the performance branch.


## 2026-12-08 05:37Z QOL Windows client closure

Authoritative evidence:
- `projects/local_client_evidence_2026-12-08/QOL_KUBEK_CLIENT_GATE_V1.md`.

Client profile:
- current QOL staging + Kubek Advanced AI 3.5.5;
- 32 active regular packages;
- Shadow intentionally removed for this acceptance pass so render variance did not contaminate QOL conclusions;
- LuaCs C# explicitly enabled (`CsRunPolicy=Enabled`, `IsCsEnabledForSession=true`).

Real Windows-client lifecycle:
- startup/C#/Lua initialization PASS;
- fresh Orca campaign PASS;
- real GameScreen PASS;
- movement PASS;
- save `存档13` created (SHA256 `4058120AECA22CACBD5E1299F514318C77DFCE5C374A4450CDCC2D02B69F5A1E`);
- normal Windows close request -> eventual clean process exit PASS;
- second startup PASS;
- save reload PASS;
- Kubek automation reinitialized PASS;
- post-reload movement PASS;
- no recent client ModConfigs/Workshop log matches for compile/fatal/error patterns.

QOL decisions from the combined client:
- BetterHealthUI: **combined-client PASS**; real localized health UI rendered without layout break.
- QuickInventoryKeys: **combined-client PASS**; OemTilde hand-swap worked in GameScreen and its health-window suppression behaved as designed.
- More Orders LeftAlt: **PASS_WITH_CONTEXTUAL_KEY_REUSE**; source limits the broadcast modifier to order submission and does not globally steal vanilla interaction-label LeftAlt.
- Press R to Reload: **OPTIONAL_REQUIRES_REBIND** for this user/profile. Current keymap already has `Attack=R` and `ToggleChatMode=R`; ReloadKey is also R. Preserve the user's combat bindings rather than silently rewriting them.

Chinese-first corrections:
- Kubek 3.5.5 keyed-text closure does **not** imply zero runtime English. Real client output includes hard-coded/mixed strings such as `Auto - standing by`, `Auto - retrieving supplies`, `Taking the ...`, ammo/supply shortage sentences. Status: `RUNTIME_HARDCODED_ENGLISH_GAP`.
- QoL Medical Icons contains a literal pause-menu label `Medical Icons` in current Lua source. Status: `RUNTIME_HARDCODED_ENGLISH_GAP`.
- These are localization/UX gaps, not stability failures. No Workshop package was modified or uploaded.

Local cleanup:
- QOL staging rolled back with the route's own guarded rollback.
- Barotrauma is not running.
- local worktree is clean.
- live `config_player.xml` restored to pre-test SHA256 `69537A4F00D31AEDD0D3F54E0D74CDF8DABC56E93A40D154A6617DC7B2448EFF`.

### FLEET harness correction in progress
- accepted 8-ship roster remains authoritative; do not demote ships due integration harness failures.
- global profile generator now honors `generated_local_additions`, so `QYZ DTV-N CN Local` survives automatic FLEET regeneration.
- Workshop downloader was hardened from batch/filelist-only acceptance to per-package retry materialization.
- this recovered 潜龙级-镇海 and 海鲨号MK1 in the integration vessel gate.
- remaining DTV-N test failure was an integration-only Python helper drift (`VISIBLE_TEXT_ATTRS` import); generator has now been decoupled from that scanner constant and a successor 8-vessel run is active.
