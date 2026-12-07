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
