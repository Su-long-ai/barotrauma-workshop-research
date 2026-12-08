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

**Cleared for the tested current-FULL fixed-seed server profile.**

The accepted A-B-B-A gate below directly tests the generation-semantic risk that was previously open. Stable generation invariants repeat within both arms and are identical between CONTROL and ENHANCED.

This does not make every possible world-mod combination universally proven. If the final world profile later changes generation-patching membership, rerun the same fixed-seed gate against that new profile.

## Remaining gates

1. Re-run fixed-seed semantics whenever the selected world/profile membership changes materially.
2. Real Windows client timing:
   - initial load/generation benefit;
   - repeated transition responsiveness.
3. Client task/lifecycle cleanup:
   - end round / unload / second round;
   - no stale loader/generation worker or state.

## Current disposition

Enhanced Loading remains a MAIN performance candidate with:
- current-version package;
- clean exact compile/load;
- repeated two-round server lifecycle CLEAR;
- current-FULL fixed-seed generation semantics CLEAR;
- no global MapEntity.UpdateAll / Item.Update ownership.

Its remaining risk is now primarily **client efficacy and client transition cleanup**, not the tested server generation semantics.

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
