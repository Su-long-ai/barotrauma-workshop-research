# Scoped / Alternative Performance Candidates V2

Target: Barotrauma 1.15.34.1.

This document separates candidates that solve a real performance problem from candidates safe enough to join the default performance stack.

## PerformanceEnhancement — 3618710101 / 0.89.4

Exact package declares Barotrauma 1.15.34.1 and is current-version, but its architecture is a **second global scheduler**, not a narrow optimization layer.

Exact package findings:
- patches `Character.Update` and `Character.UpdateAll`;
- has multiple GameScreen draw/update surfaces;
- inspects `MapEntity.UpdateAll` Harmony ownership;
- owns an `UpdateScheduler` that can replace the vanilla MapEntity update frame;
- configurable `clientMapEntityUpdateInterval` and `poweredUpdateInterval`;
- manually calls `Powered.UpdatePower`, `Item.UpdatePendingConditionUpdates`, item update paths and `UpdateAllProjSpecific`;
- Prefix can return false to skip the original path on scheduled frames;
- package logs an explicit warning if LuaCs also patches `MapEntity.UpdateAll`, because another interval-changing LuaCs mod can cause items to update twice;
- has round-start/round-end lifecycle hooks and explicit runtime disposal.

Disposition: **ALTERNATIVE / HIGH semantic risk**.

Policy:
- do not stack with ItemOptimizer;
- do not add to the Rebound + Enhanced Loading + Shadow Culling MAIN stack as a routine extra;
- if evaluated, run as its own scheduler branch with MapEntity interval=1 control first;
- require fixed-seed gameplay/logic regression, power/signal/door/reactor/fabricator timing tests and multiplayer synchronization tests.

A current game-version label is not enough to offset the breadth of its scheduler replacement.

## EntityDisableDistance — 3617551399 / 1.92.3

Exact package declares 1.15.33.2.

Patch surface is broad and simulation-semantic:
- `Character.UpdateAll`;
- `Character.Update`;
- Character.Enabled setter;
- `Submarine.Update`;
- `Item.Update`;
- `Gap.Update`;
- `GameSession.EndRound` Prefix;
- `GameSession.StartRound` Postfix;
- HumanAIController.Update Finalizer;
- EnemyAIController.Update Finalizer;
- additional EP compatibility path for Gap.UpdateFlow.

Dispose restores species DisableDistance values.

This is not a generic “free FPS” tweak. Its design changes how much of the world remains fully simulated at distance.

Disposition: **EXPERIMENTAL actor/entity LOD branch**.

Potential value:
- extremely large hostile populations;
- very large world/content profiles where distant simulation dominates.

Required isolated evidence before any promotion:
1. exact 1.15.34.1 compile/load;
2. two-round Start/End lifecycle;
3. same actor count with EDD off/on;
4. verify near-player enemies, mission entities, flooding/gaps, submarine movement and scripted events remain correct;
5. AI teleport/wake-up and network correction checks when an entity crosses the disable boundary;
6. never combine with another global item/character throttler until both are individually proven.

It is a candidate for a high-load optional profile, not the default safe stack.

## Item IO Framework — 2950383008 / 1.0.0

Exact Workshop package declares 1.15.33.2. Current public source uses the 1.15 built-in plugin services.

It is much narrower than whole-world update throttling:
- custom `ConditionStorage` item component;
- Inventory.PutItem Prefix+Postfix;
- Inventory.RemoveItem Prefix+Postfix;
- Inventory.TrySwapping Prefix that blocks swapping in ConditionStorage inventories;
- no MapEntity.UpdateAll / Item.Update takeover;
- host-owned Harmony lifecycle.

### Positive correctness properties

- `currentItemCount` is saved;
- item prefab identifier is saved;
- stacked quality is saved;
- stacked condition is saved;
- server is authoritative for item count;
- client discards out-of-order count events by sending time;
- count sync is one-shot: a count change activates the component, Update emits the state event, then sets `IsActive=false`;
- `Submarine.Unloading` explicitly suppresses replacement-item spawning;
- the plugin uses built-in `IHarmonyProvider`, whose patches are removed with the plugin;
- visible items are preserved in the physical slot; excess items become virtual count.

### Important semantic limit

The virtual stack stores only **one**:
- prefab;
- quality;
- condition;

for the whole hidden count.

It does not preserve per-item:
- condition distribution;
- quality distribution;
- arbitrary component state;
- contained items;
- unique metadata;
- status/history.

`OnPutItemDone` takes stack metadata from a visible representative item and later replacement spawn uses that shared condition/quality.

Therefore it is safe conceptually only for **homogeneous bulk resources** where those per-item distinctions are irrelevant or deliberately normalized.

It is not a transparent virtualizer for arbitrary equipment, weapons, medical items, mission items or uniquely stateful objects.

### Performance role

Potentially valuable on very large ships because reducing the number of physical item entities can reduce:
- Item list traversal;
- per-item components;
- physics/network state;
- inventory/UI entity pressure.

But the performance benefit is workload-dependent and comes with storage semantics.

Disposition: **SCOPED OPTIONAL / bulk-storage optimization**, not a global performance mod.

Promotion gate:
- exact 1.15.34.1 compile/load;
- save/load quantity persistence;
- multiplayer authoritative count;
- round transition;
- bulk-resource insertion/removal under load;
- no virtualizing mission/unique/stateful items;
- actor/item stress A/B measuring actual Item count and tick/frame tail.

## Default decision

Default safe performance stack remains:

1. Rebound Guard;
2. Enhanced Loading;
3. Shadow Culling.

These candidates are not “rejected because any regression exists”. They are routed by architecture:

- PerformanceEnhancement: powerful but competing scheduler → ALTERNATIVE.
- EntityDisableDistance: useful high-load simulation LOD → EXPERIMENTAL.
- Item IO Framework: narrow entity-count reducer → SCOPED OPTIONAL.

This preserves useful candidates without stacking mutually confounded mechanisms.
