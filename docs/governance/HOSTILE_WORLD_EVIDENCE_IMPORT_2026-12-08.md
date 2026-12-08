# Hostile + World G0–G8 evidence import — 2026-12-08

Target: Barotrauma **1.15.34.1**  
Governance authority: `docs/governance/GLOBAL_MOD_REGISTRY.csv` + `docs/governance/SERVER_ACCEPTANCE_GATES.md`.

This file imports already-existing route evidence into the global gate model. It does **not** broaden an old result beyond what the run actually proved.

## Evidence authorities consumed

### Current release / preplay evidence on main
- T.S.M controlled authored mission: `docs/preplay/b0-authored-encounter/B0_CONTROLLED_TSM_EVIDENCE.json`, Actions run **48081996639**.
  - exact authored `tsmmission_origin4`;
  - real Cyborgworm mission object instantiated;
  - mission state advanced 0 -> 1 after controlled target elimination;
  - separate-process exact save reopen passed;
  - no claim of player combat, reward settlement, or natural multiplayer departure.
- Natural no-client counterexample: `docs/preplay/b0-authored-encounter/NATIVE_NO_CLIENT_COUNTEREXAMPLE.json`, Actions run **48080133852**.
  - exact T.S.M and AA missions can be unlocked/selected;
  - without a connected living client the native multiplayer transition does not supply a valid G6 proof.
- Frozen no-BT world endurance: Actions run **48062144767**.
  - exact profile SHA `929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a`;
  - Astrobiology + New Wrecks + ADV Beacon + LuaCs + T.S.M plus project support;
  - three sustained ~95 s campaign rounds, two authenticated save reentries, 18/18 live campaign status responses, zero hard errors.
  - this is G7 profile evidence, **not G6**.
- Barotraumatic native event differential: Actions run **48082570308** (Linux/Windows scoped event gate) and run **48079847787**.
- Stock B0 T.S.M authored mission positive control: Actions run **48081996639**.

### World route
Authority branch: `agent/world-exploration-ecosystem-20261208`.

- Current content-only profile: `projects/world_exploration_2026-12-08/profiles/QYZ_WORLD_MAIN_V6.xml`.
  - New Wrecks is enabled.
  - **Movable and Sellable Wrecks is not enabled and is not a New Wrecks dependency.**
- New Wrecks:
  - multi-seed natural wreck generation: runs **47895505137**, **47896985096**;
  - fresh campaign + real round + separate-process save reload without M&S: runs **47972611460**, **47974293167**.
- Anomalous Artefacts:
  - campaign persistence: run **47975019225**;
  - real entity instantiation: run **47977154604**;
  - item instantiation: run **47982978822**;
  - 7 mission prefabs registered and 4 scripted events initialized: run **47983866897**.
- Artifacts and Ruins Enhanced:
  - current 1.15.34.1 campaign/round regression run **47985887539** is green;
  - content-path probe remains red, latest run **47999428491**; do not infer natural ruin generation from startup.

- More Content for Europa:
  - fresh campaign/round/save/reload: Actions run **47984794296**;
  - natural G3: run **47999640185** observed four distinct authored wrecks in real 1.15.34.1 rounds with `severe=[]`, New Wrecks present, and M&S absent;
  - the run was red only because the probe also demanded completion of a 12-seed sampling matrix. That breadth target is now tracked separately and does not invalidate the already-observed G3 instance proof.

- Large world replacements remain isolated:
  - DynamicEuropa: upstream DLC/new-campaign/removal risk is a hard default-profile blocker.
  - Europa Ember: material EA/T.S.M NPC/job overlaps require an explicit compatibility layer before any combined promotion.

### Hostile route
Authority branch: `hostile-ecology-2026-12-08`.

- CORE Enhanced Pirates:
  - deterministic 1.15.34.1 API patch + `hostilesOnBoard` rebind;
  - explicit-LuaCs normal `pirate1` real round and ~120 s pressure pass;
  - Windows compile/load/startup and military bridge evidence are reusable.
- FULL Enhanced Pirates + Adaptive:
  - campaign exception A/B run **48005274673** persisted `projects/hostile_ecology_2026-12-08/ep_lua_isolation/RESULT.json`.
  - FULL: **40,432** ScriptStackOverflow occurrences + **55** index-range errors.
  - same stack with only EP ShipCommandTweaks disabled: **0** stack overflows + **0** index-range errors.
  - diagnosis: `SHIPCOMMANDTWEAKS_LIKELY_CAUSAL`.
  - therefore Adaptive/EP FULL campaign behavior/lifecycle stays blocked; this does not erase the clean normal `pirate1` proof.
- AVP Aliens:
  - real `killxenoqueen`, explicit Xenomorph spawn, ~120 s pressure pass.
- AVP Predators:
  - run **47984221399**: two hunt rounds plus `predpirate1` hostile-sub round and pressure evidence.
- High Difficulty Hunting:
  - real `killcrawlerswarm10DH` + pressure pass; objective completion/reward remains open.
- Evil Fish:
  - raw `fishscale` collision is material;
  - namespace patch semantic run **47983755888** + namespaced real `killfish` round pass;
  - raw copy must never be promoted beside Barotraumatic.
- EuropaWar:
  - real `killEWmonster1` round pass; keep as isolated broad alternative.
- Fake Mission:
  - fresh campaign / initial round / end / restart / exact save reload pass;
  - repeated-settlement runtime proof remains open.
- XCOM:TFTA:
  - patched current-version closure + VCE exact binary bridge;
  - Linux real `XCOM_ocean_floater` mission pass;
  - campaign create/end/restart/reload/resumed-round run **47983004546** pass;
  - stays isolated because controller overlap with Kubek/Adaptive is architectural.

## Gate interpretation

### G3
A real candidate-authored entity/mission/wreck/event must be instantiated. Static registration alone is insufficient. Controlled T.S.M and direct hostile mission probes can satisfy scoped G3; they do not automatically satisfy G4 or G6.

### G4
Only behavior/state evidence counts. A round start is not enough. T.S.M's exact mission state 0 -> 1 is a scoped state-machine proof. Fake Mission reward exactly-once, High Difficulty completion/reward, Adaptive Raider bind/navigation, and several combat-AI semantics remain open.

### G5
Separate-process authenticated save reopen is required. New Wrecks content-only world, XCOM isolated, Fake Mission, and Anomalous Artefacts have reusable G5-class evidence. A simple campaign start is not G5.

### G6
**No existing no-client controlled transition is promoted to G6.** The exact gate requires A -> travel -> B arrival/dock -> save -> separate-process reload at B -> depart B -> next travel, preferably continuing to C. Current engine multiplayer transition behavior requires a connected living client for the normal success/save path. Until a legal connected-client harness is available, mark this `PENDING` with blocker `LOCAL_GATE_CONNECTED_CLIENT_REQUIRED`; continue every other cloud gate.

### G7
The frozen no-BT world profile has real three-round/two-reentry lifecycle evidence. Single 120-second pressure runs remain useful behavior/performance evidence but do not by themselves become repeated lifecycle G7.

### G8
Isolated candidate passes are not final-composition passes. Keep G8 pending unless the exact intended final composition/order/support payload has been exercised.

## Separation / isolation rules

- **New Wrecks != Movable and Sellable Wrecks.** New Wrecks content-only is independently proven. M&S is a separate optional salvage/movement/sale layer with Lua/C#/multiplayer/client gates.
- XCOM, EuropaWar, DynamicEuropa and Europa Ember remain isolated profiles even where lower gates pass.
- Evil Fish requires the namespace-patched copy beside Barotraumatic.
- Enhanced Pirates current-version compatibility requires the deterministic API patch; FULL EP+Adaptive additionally requires resolving the ShipCommandTweaks campaign failure.
- Existing military/fleet bridge results are consumed as cross-route evidence; do not duplicate their already-green tests.

## Next gate queue

1. **EP/Adaptive:** replace or narrowly disable/repair the causal ShipCommandTweaks campaign path, then rerun the matched campaign A/B and real Raider bind/navigation G4.
2. **World/hostile G6:** build a connected-client transition harness if feasible; until then retain LOCAL_GATE and continue G3/G4/G5/G7/G8.
3. **New Wrecks:** retain standalone content-only promotion path; M&S gets its own optional salvage profile and must never be treated as required.
4. **Fake Mission / HDH:** objective completion + reward/settlement state G4.
5. **AVP / EuropaWar / XCOM:** campaign save/reload and repeated lifecycle as isolated profiles; then only exact-isolated G8.
6. **ARE:** close real ruin/content-path G3 before reconsidering HOLD.
7. **Final integration:** after candidate-specific blockers close, exercise exact current world + hostile + accepted fleet/military composition instead of replaying old broad searches.
