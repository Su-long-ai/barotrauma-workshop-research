# Global evidence migration — Round 01

Date: 2026-12-08  
Authority: `docs/governance/GLOBAL_MOD_REGISTRY.csv` + `docs/governance/SERVER_ACCEPTANCE_GATES.md`

## Scope

This round imports existing route evidence into the new global registry. It deliberately does **not** rerun tests merely to populate the table.

Registry after this round:
- 183 tracked rows;
- 21 B0 active + 2 B0 subscription-only remain unchanged;
- 29 rows now have imported or partially imported route evidence;
- 135 rows remain `IMPORT_PENDING` and are the next evidence-recovery backlog.

`IMPORT_PENDING` means evidence has not yet been mapped into the global registry. It does not mean the mod has never been researched or tested.

## High-confidence evidence imported

### World

**New Wrecks — 2184257427**
- current package/dependency reality recorded;
- 8/8 natural-generation rounds pass;
- 4/4 content-only rounds without M&S pass;
- a real New Wrecks target and mapped ItemLabel were observed;
- fresh campaign + save + second-process reload pass;
- G0/G1/G2/G3/G5 are now carried into the registry;
- G6 station transition remains PENDING.

Evidence:
`agent/world-exploration-ecosystem-20261208:projects/world_exploration_2026-12-08/NEW_WRECKS_MAIN_EVIDENCE_V2.md`

### Hostile ecology

Imported current evidence for:
- XCOM:TFTA;
- AVP-Aliens;
- AVP-Predators;
- High Difficulty Hunting;
- Evil Fish That Kills You;
- Adaptive Europa;
- Fake Mission.

Notable closures:
- XCOM: current Windows/Linux compatibility, real XCOM mission round and campaign save/reload/resumed round;
- AVP: real mission/spawn pressure proofs for Aliens and Predators;
- High Difficulty Hunting: real mission round + pressure proof;
- Evil Fish: mandatory namespace patch + real killfish round + identifier/drop-link static closure;
- Fake Mission: campaign create/end/restart/reload + durable reward-guard audit;
- Adaptive: real Raider round is healthy; navigation-ownership semantics remain deliberately NOT_PROVEN.

G6 remains PENDING for all of these. Behavior cells remain NOT_PROVEN where mission start/spawn evidence does not establish full settlement/AI semantics.

Evidence:
`hostile-ecology-2026-12-08:projects/hostile_ecology_2026-12-08/ROUND_13_CROSS_PLATFORM_CLOSURES.md`

### Military

The registry now explicitly tracks previously missing but already-researched current candidates:
- Ssparky's Gunnery — 2895083880;
- AdvancedArmor — 2964069479;
- Enhanced Armaments Fuel for the Fire Expansion — 2976013863;
- Deep Diving Armory — 3159849099;
- GunsmithFramework — 3827696145;
- DDA Supporter Pack — 3847821021.

Current MAIN/Expanded military packages inherit exact current server materialization + startup + real round evidence:
- Enhanced Armaments;
- S.A.F.S;
- AdvancedArmor;
- Ssparky's Gunnery;
- Ammo Storage;
- FFE;
- Tidebreaker.

The route's structural evidence is retained separately: 639 unique Item IDs / zero cross-package duplicate IDs in MAIN; expanded stack evidence remains profile-scoped.

DDA is kept isolated: rebuilt/pinned VCE route passes Windows server startup, Linux real round and Windows client build, while raw stock VCE must not be treated as equivalent.

Evidence:
- `agent/military-industrial-2026-12-08:projects/latest_unrestricted_cn_2026-12-07/military_industrial/MAIN_COMPOSED_STATIC_V1.json`
- `agent/military-industrial-2026-12-08:projects/latest_unrestricted_cn_2026-12-07/military_industrial/hardening/support_fixes_round_v1/EXPANDED_SUPPORT_FIXED/RESULT.json`
- `agent/military-industrial-2026-12-08:projects/latest_unrestricted_cn_2026-12-07/military_industrial/STATE_V1.md`

### QOL client evidence

The no-Shadow Windows QOL+Kubek combined-client evidence is imported without pretending it is the exact B0 composition:
- BetterHealthUI: ClientGate PASS_PROFILE;
- QuickInventoryKeys: ClientGate PASS_PROFILE;
- More Orders: contextual LeftAlt behavior PASS_PROFILE;
- Press R to Reload: BLOCKED for the tested user keymap until a rebind is chosen.

Evidence:
`integration/cloud-continuation-2026-12-08:projects/local_client_evidence_2026-12-08/QOL_KUBEK_CLIENT_GATE_V1.md`

### Performance

Imported:
- Rebound Guard: clean load + real two-round repeated lifecycle; FULL lifecycle feature state preserved;
- Enhanced Loading: current isolated two-round lifecycle pass;
- Shadow Culling: server clean-load proof retained, but client gate BLOCKED/HOLD because a persistent rendered-black Guanwai transition was reproduced while the process remained responsive;
- ItemOptimizer: current 1.15.34.1 incompatibility recorded as BLOCKED, with no freeze-causality claim;
- NoMoreRubberbanding: clean-load alternative retained;
- NG Logger: clean-load diagnostic-only tool.

Evidence:
- `performance/freeze-diagnostics-2026-12-08:projects/performance_freeze_2026-12-08/runtime_gate_v1/RESULT.json`
- `performance/freeze-diagnostics-2026-12-08:projects/performance_freeze_2026-12-08/full_rebound_lifecycle_v1/RESULT.json`
- `integration/cloud-continuation-2026-12-08:projects/local_client_evidence_2026-12-08/SHADOW_GUANWAI_AB_RESULT_V1.json`

## Next central convergence queue

Highest-value G6 work after evidence recovery:

1. **B0 exact profile first:** Bastion F + D-15 plus the B0 world stack, run a real campaign A -> B -> save/reload -> B -> C station transition receipt.
2. **New Wrecks:** reuse the existing campaign/save evidence and extend only the missing station-transition segment; do not repeat natural-generation tests.
3. **Military MAIN/Expanded:** extend the already-green real-round profile into campaign save/reload + station transition; item/economy behavior remains separately gated.
4. **XCOM isolated:** extend the already-green campaign lifecycle into station transitions/outpost-heavy evolution, rather than redoing compatibility recovery.
5. **Performance candidates:** attach Rebound/Enhanced Loading to a fixed B0 or FULL station-transition scenario; keep Shadow Culling isolated from default until client rendering causality closes.

Unassigned historical rows are not automatically scheduled for G6 merely because they have not yet been classified. Route/evidence import comes first.

## Invariants

- No Steam collection mutation.
- No live local game configuration mutation.
- No historical PASS is invalidated solely because it lived on a research branch.
- No near-equivalent profile is promoted as exact-current evidence.
- The prior complete client freeze remains UNATTRIBUTED.
