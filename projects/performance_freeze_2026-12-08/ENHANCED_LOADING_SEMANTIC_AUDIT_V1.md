# Enhanced Loading Semantic Replacement Audit V1

Target: Workshop 3623124595, Enhanced Loading 2.2, Barotrauma 1.15.34.1.

The current exact package passes compile/load and repeated two-round server lifecycle tests. This audit documents a different question: how much vanilla loading/generation behavior it replaces.

## Exact package surfaces

The exact source-shipped package contains four principal components:

### LoadOptimizer

Observed Harmony targets include:
- Level.Generate;
- Level.Load / Unload;
- SaveUtil.LoadGame;
- GameSession.StartRound;
- screen Select;
- campaign LoadNewLevel;
- server StartGameCore;
- a client/game update hook used to track loading state.

The package keeps an optimization window across transitions. An Unload trigger can extend the optimization expiry by 8 seconds.

Dispose unpatches its own Harmony instance.

### GenerationOptimizer

This is a broad generation-semantic component, not merely a timer tweak.

Observed targets include:
- OutpostGenerator.PowerUpOutpost;
- Submarine.RefreshConnectedSubs;
- Level.CreatePathToClosestTunnel;
- Level.GenerateRuin;
- Level.SpawnSubOnPath;
- Level.CalculateTunnelDistanceField;
- Level.GenerateItems;
- Level.GetTooCloseCells;
- MapEntity.InsertToList;
- camera-transition construction;
- additional level/resource helper paths visible in the exact source scan.

The exact package scan finds many Prefix paths that can return false. Therefore parts of vanilla generation can be skipped/replaced when its optimized implementation accepts the input.

Implication:
- a clean StartRound proves the replacement did not crash that scenario;
- it does not prove generated caves/resources/ruins/wreck placement or RNG behavior is globally equivalent to vanilla;
- world-content mods that patch the same generation helpers need semantic compatibility testing, not only Harmony collision counting.

### ParallelLoader

Observed takeover surfaces:
- SubmarineInfo.OpenFile;
- SubmarineInfo.StartHashDocTask;
- MapEntity.LoadAll;
- SubmarineInfo.InitProjectSpecific.

The exact package contains Prefix paths that can return false, so these are active replacement/short-circuit paths rather than observation-only hooks.

Dispose unpatches its own Harmony instance.

### MemoryManager

Observed surfaces:
- client/game update pacemaker;
- GameServer.Update pacemaker;
- level Generate cleanup start/end hooks.

Dispose unpatches its own Harmony instance.

## Lifecycle conclusion

Current real-PTY evidence:
- T02 Enhanced Loading completes two StartRound -> EndRound cycles;
- T04 Enhanced Loading + Rebound completes two cycles;
- all command barriers remain responsive;
- every EndRound unloads the Level;
- zero material errors.

Therefore server **lifecycle cleanup is cleared for the tested profiles**.

## Semantic-equivalence conclusion

Not cleared.

The remaining risk is not primarily "will EndRound hang"; it is whether optimized replacements preserve:
- generated world topology;
- resource/item placement;
- wreck/ruin/outpost side effects;
- deterministic RNG consumption;
- submarine XML/hash/load semantics;
- assumptions made by world/content mods around replaced generation helpers.

This is especially relevant to the final world route, where Dynamic/mission/ruin/wreck mods can share generation surfaces.

## Required next gates

1. Static cross-route target intersection:
   - compare Enhanced Loading exact Harmony targets against final world/exploration MAIN candidates.
2. Fixed-seed generation A/B:
   - vanilla/framework control vs Enhanced Loading;
   - same game version, seed, biome, submarine and content profile;
   - compare generated-object counts and stable identifiers/positions where deterministic equality is expected.
3. Final world-profile smoke:
   - exact selected world stack + Enhanced Loading;
   - repeated generation/start/end/generation.
4. Client timing:
   - only after semantic correctness passes, measure load-time benefit and frame responsiveness.

## Current disposition

Enhanced Loading remains a MAIN performance candidate because:
- it is current-version;
- exact package loads cleanly;
- two-round server lifecycle passes;
- no global MapEntity.UpdateAll / Item.Update ownership is present.

But its risk classification is **MEDIUM-HIGH for generation semantics**, distinct from its now-low observed isolated server lifecycle risk.

The previous complete freeze remains UNATTRIBUTED.


## Accepted fixed-seed semantic gate — 2026-12-08

Authority: `enhanced_generation_equivalence_v1/RESULT.json`, target 1.15.34.1 current Linux Dedicated Server, current FULL base.

Run order: CONTROL#1 -> ENHANCED#1 -> ENHANCED#2 -> CONTROL#2.
Seed: `qyz-enhanced-semantic-v1`.

Accepted result:
- all_runs_valid = true;
- control_repeat_equal = true;
- enhanced_repeat_equal = true;
- semantic_equal = true;
- differences = {}.

The equality gate covers native Level.EqualityCheckValues, generation endpoint entity counts, level metadata/topology, level-cell structural hash, stable world counts and submarine structural hash.

Post-RoundStarted live Item/MapEntity counts and hashes are intentionally non-gating observations. They vary even between CONTROL repetitions in the current FULL content stack, while the native generation endpoint and stable topology remain identical.

Disposition: **server generation semantics CLEAR for the tested fixed-seed FULL profile**.

Still open: real Windows client loading-time efficacy and repeated client transition/task cleanup.
