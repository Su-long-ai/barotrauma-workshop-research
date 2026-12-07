# Lifecycle Model V1

Exact vanilla anchor: FakeFishGames/Barotrauma commit 96009eaeff8668247ee5667aa008f7cd41f6fc3c (v1.15.34.1 DLC release).

## Round start

Client built-in PluginRoundStarted hooks are invoked only after GameSession has finished the round-start path. Server built-in PluginRoundStarted hooks are invoked from GameServer.StartGame after multiplayer-specific initialization.

This distinction matters when comparing:
- a Harmony Prefix/Postfix directly on GameSession.StartRound;
- the built-in PluginRoundStarted hook;
- LuaCs Hook.Add("roundStart", ...);
- background work started from loading/generation patches.

They do not have identical ordering guarantees.

## Round end

Exact v1.15.34.1 GameSession.EndRound performs, in broad order:
1. sets RoundEnding = true;
2. clears Powered grids / changed connections and other static references;
3. processes pending entity spawns/removals without new network events;
4. executes end-round actions, missions and talents;
5. performs client UI and server traitor/end hooks;
6. ends GameMode and EventManager;
7. stops StatusEffect activity and clears affliction effects;
8. marks session not running and updates campaign/analytics state;
9. clears missions;
10. resets RoundEnding in finally;
11. only then invokes built-in PluginRoundEnded hooks.

Therefore a Harmony Prefix on GameSession.EndRound sees substantially more live round state than PluginRoundEnded.

## Candidate consequences

### ItemOptimizer

The exact package contains an EndRound Prefix and a StartRound Postfix in addition to its optimizer state. Its author comments indicate the EndRound Prefix is intentionally early so entities are still alive.

For 1.15.34.1 testing, this means the lifecycle gate must verify:
- caches and callbacks are cleared exactly once;
- no worker continues after EndRound;
- a second StartRound reconstructs all indexes/state;
- a failed/partial StartRound cannot leave the optimizer half-enabled.

This is independent of whether the MapEntity.UpdateAll takeover can register on 1.15.34.1.

### Enhanced Loading

The exact package patches StartRound, Load/Unload and generation methods. It should be stressed with:
- initial campaign load;
- enter mission;
- end mission;
- return to lobby/map;
- second StartRound;
- repeated generation with and without outposts/ruins.

A single successful initial load is not a sufficient regression test.

### Rebound Guard

Exact package source includes lifetime/assembly-loader patches and bounded tracking of mod work. The important gate is not merely EndRound; it is whether tracked work is drained or abandoned correctly across plugin/content unload and whether LuaCs disposal ordering remains valid when another mod also alters loader lifetime.

### Shadow Culling

It does not currently own StartRound/EndRound. Its lifecycle risk is primarily built-in plugin Dispose/unpatch plus client-side render worker cleanup.

## Transition watchdog markers

A test harness should emit or capture a monotonic marker for:
- BEFORE_START_ROUND
- AFTER_LEVEL_LOAD
- AFTER_PLUGIN_ROUND_STARTED
- BEFORE_END_ROUND
- AFTER_END_ROUND_CORE
- AFTER_PLUGIN_ROUND_ENDED
- AFTER_CONTENT_UNLOAD
- BEFORE_SECOND_START_ROUND
- AFTER_SECOND_START_ROUND

A complete freeze can then be classified as a transition stall only when the last marker places it inside one of these bounded intervals.
