# Network Synchronization Audit V1

Target: Barotrauma 1.15.34.1.

## Rebound Guard 0.4.17

Exact package is built for 1.15.34.1 and does not replace MapEntity.UpdateAll or Item.Update.

Its server networking work is targeted rather than a new movement protocol:

- PositionIntervalShortcut transpiles GameServer.ClientWriteIngame. It explicitly validates the expected IL shape/site count before applying.
- NetworkQueuePatch also patches GameServer.ClientWriteIngame and has reset/report paths.
- EntityEventIndex optimizes duplicate checks for ServerEntityEventManager.CreateEvent.
- PendingEventIndex changes lookup/cleanup strategy for pending entity events.
- InputBacklogMonitor instruments Character.ServerReadInput.
- NetUpdateTimer measures GameServer.Update.
- the client CorrectionPatch changes correction behavior through a transpiler.
- several hotpath patches use PatchSafety / foreign-Harmony detection and can refuse an unsafe fast path.

This is still a significant network-ownership surface, but it remains much narrower than replacing the entire movement protocol.

### Risk gates

P04 must capture:
- client correction frequency / visible rollback;
- server input backlog;
- entity-event queue size / send pressure;
- ClientWriteIngame time;
- disconnect/reconnect and late-join behavior;
- round transition and content/plugin unload.

Any networking optimization that requires an exact IL shape must be considered disabled/fallback, not "passed", if the package logs that its fingerprint/site check failed.

## NoMoreRubberbanding 0.3.2

Exact package declares gameversion 1.15.33.2 and ships client + server managed assemblies.

Its architecture is qualitatively different from Rebound Guard:
- uses IGameNetwork handlers;
- defines its own control/heartbeat/input/pose/snapshot/interaction/handshake message families;
- patches GameScreen / Character update and input-related paths;
- registers both PluginRoundStarted and PluginRoundEnded hooks.

This is an authority/protocol route, not a small correction tweak.

### Policy

NoMoreRubberbanding and Rebound Guard are mutually exclusive in the default configuration.

The correct comparison is:
- RG00/P04: Rebound Guard alone;
- N00: NoMoreRubberbanding alone;
- identical network/load scenario;
- compare rollback, input latency, server tick cost, packet/event pressure and disconnect/round lifecycle.

A combined RG+NMR run is a conflict probe only and cannot be used as evidence for either mod's standalone quality.

## ItemOptimizer 1.0.30

Current package targets 1.12.6.2 and also touches GameServer.ClientWriteIngame plus server performance/network diagnostics.

Because it already has a 1.15 API compatibility blocker at the MapEntity layer, its network code is never combined into the safe network baseline until the package can first compile/load and its registered feature set is captured.

## Legacy NetworkTweaks 1.3

Exact package declares gameversion 1.5.9.2.

It is excluded from the 1.15.34.1 safe route regardless of whether its small config/script surface appears to load. "Still loads" is not enough evidence for a network-timing mod across this version gap.

## NG Network Tweaks

Exact package sweep is queued in the V2 cloud run. It stays ALTERNATIVE pending:
- exact gameversion;
- server/client target inventory;
- whether it changes protocol/authority or only timing/constants;
- overlap with Rebound Guard ClientWriteIngame / input/event paths.

## Freeze relevance

A network correction storm can look like a gameplay freeze while rendering and parts of simulation continue. It must be distinguished from a true main-thread/deadlock freeze.

For any future recurrence, record:
- audio/UI responsiveness;
- whether remote peers still advance;
- input backlog/correction counters;
- entity-event queue behavior;
- process CPU activity.

The previous complete freeze has no such evidence and remains UNATTRIBUTED.
