# Cloud / runtime validation ladder V1

The hostile route uses a promotion ladder so a flashy enemy mod is not promoted solely because its Workshop description sounds compatible.

## Gate A — repository integrity (cloud, now)

GitHub Actions runs `scripts/validate_hostile_ecology_v1.py`.

It verifies:
- unique candidate Workshop IDs;
- dispositions restricted to MAIN / OPTIONAL / HOLD;
- mandatory Barotraumatic + Kubek baselines;
- pairwise matrix references only known candidates;
- compatibility statuses and required tests are populated;
- MAIN candidates are never silently active without an activation state.

This gate is intentionally independent of Steam so it remains deterministic.

## Gate B — package manifest extraction

For every current package, record without committing third-party assets:
- package title / version / gameversion;
- SHA-256 of filelist/content package metadata;
- dependencies and load-order clauses;
- file category counts;
- Lua/C#/DLL presence;
- localized text package counts.

Priority order:
1. Enhanced Pirates 3790825866 + Better Submarine Upgrades 3786423733.
2. XCOM 3428506670 + AI patch 3797834409 + framework prerequisites.
3. AVP-Aliens 2510534927 + AVP-Predators 2542258497.
4. Mission/boss candidates.

## Gate C — definition collision extraction

Extract identifier sets from:
- Character;
- RandomEvents / EventSet / MonsterEvent;
- Missions;
- NPCSets;
- Items / Afflictions;
- Submarine references.

Report:
- exact duplicate identifiers;
- explicit overrides;
- conditional definitions;
- order-sensitive definitions;
- unresolved references.

## Gate D — AI hook collision extraction

For Kubek, Enhanced Pirates and XCOM AI:
- enumerate Lua Hook.Patch / Hook.Add targets;
- enumerate Harmony / C# patch target types and methods when inspectable;
- classify pre/post/replace behavior;
- identify shared targets.

The primary question is whether Enhanced Pirates enemy-human behavior can coexist with Kubek's global combat/crew gates without double-owning the same objective methods.

## Gate E — isolated runtime matrix

Profiles:

1. **HOSTILE_BASE** = Barotraumatic + Kubek.
2. **HOSTILE_PIRATES_STANDALONE** = BASE + Enhanced Pirates only. Package audit shows no runtime ContentPackage dependency on Better Submarine Upgrades.
3. **HOSTILE_PIRATES_SCALING** = PIRATES_STANDALONE + Better Submarine Upgrades. Compare enemy upgrade sync, sight scaling and update cost against profile 2.
4. **HOSTILE_ADAPTIVE** = BASE + Adaptive Europa. Validate monster learning, raids, airlock siege, jammer/turret behavior and long-campaign persistence.
5. **HOSTILE_ADAPTIVE_PIRATES** = BASE + Adaptive Europa + Enhanced Pirates. Run only after exact hook-method diff because both patch hostile AI/navigation domains.
6. **HOSTILE_AVP_ALIENS** = best passing MAIN base + AVP-Aliens + CN.
7. **HOSTILE_AVP_FULL** = previous profile + AVP-Predators only if its old 1.11.5.0 manifest still passes runtime.
8. **HOSTILE_INTERIORS** = best passing MAIN base + Anomalous Artefacts only if its 1.13.5.0 package passes wreck/ruin smoke.
9. **HOSTILE_MISSIONS** = best passing MAIN/OPTIONAL stack + 高难狩猎 or Fake Mission, one mission layer at a time first.
10. **HOSTILE_XCOM_ISOLATED** = XCOM and exact prerequisites; no Barotraumatic / Adaptive / pirate layer initially.
11. **HOSTILE_NIGHTMARE_STRESS** = Barotraumatic Nightmare + Barotraumatic; stress only.

Minimum pass signals:
- server reaches started state;
- LuaCs reaches running state;
- zero material compile/unhandled/fatal errors;
- mission/event generation completes;
- hostile submarine spawns and crew remain alive/functional;
- hostile humans can equip/reload/repair/fire;
- XCOM intelligent aliens reach cover and engage without pathfinding storm;
- actor count and frame/update cost do not explode under ordinary encounter density.

## Promotion policy

- MAIN requires Gate B–E pass.
- OPTIONAL requires Gate B–C pass and at least isolated startup smoke before recommendation.
- HOLD remains disabled until the specific hard risk is resolved.
- No giant pack is stacked merely because each pair individually boots; the final combined profile receives its own runtime test.


## Package-audit findings now enforced by the runtime ladder

The current cloud package extraction proves the following version boundaries and changes the order of testing:

- Adaptive Europa: package gameversion 1.15.34.1.
- AVP-Aliens: package gameversion 1.15.34.1.
- XCOM:TFTA: package gameversion 1.15.34.1.
- XCOM Alien Intelligence Patch: package gameversion 1.15.33.2.
- Enhanced Pirates reconstructed: package gameversion 1.13.4.0.
- Better Submarine Upgrades: package gameversion 1.13.4.0.
- Anomalous Artefacts: package gameversion 1.13.5.0.
- AVP-Predators: package gameversion 1.11.5.0.

Therefore current-version declarations are not inferred from Workshop update dates. Old-manifest modules must prove compatibility in a 1.15.34.1 runtime before they can become enabled recommendations.

The first-pass parser also found that Adaptive Europa and Enhanced Pirates both patch hostile-human / enemy navigation domains. The second-pass cloud audit resolves those patches to exact type+method targets before the combined profile is allowed to run.
