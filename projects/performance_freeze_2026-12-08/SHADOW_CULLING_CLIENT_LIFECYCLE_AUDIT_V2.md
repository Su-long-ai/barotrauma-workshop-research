# Shadow Culling Client Lifecycle Audit V2

Target: Shadow Culling 3.2.3 / Barotrauma 1.15.34.1.

Evidence:
- exact currently installed Windows Workshop package;
- embedded source archive in the 3.2.3 package;
- official Barotrauma 1.15.34.1 plugin-loader source at release commit `96009eaeff8668247ee5667aa008f7cd41f6fc3c`;
- a standalone collectible AssemblyLoadContext control experiment for the suspected ThreadStatic retention mechanism.

This is lifecycle/risk evidence, not attribution of the previous complete freeze.

## Execution model

The current culling implementation does not create a private persistent worker pool or fire-and-forget tasks.

For sufficiently large hull/entity sets it uses synchronous PLINQ:
- `Partitioner.Create(...)`;
- `.AsParallel()`;
- `.WithDegreeOfParallelism(Math.Min(Environment.ProcessorCount, 4))`;
- `.ForAll(...)`.

The caller does not continue until `ForAll` completes.

Characters are culled serially.

Disposition:
- worker lifetime is bounded by the synchronous culling call;
- there is no source evidence of an orphaned Shadow Culling Task continuing after a frame or round.

## Parallel write model

Per culling pass:
- `AttachedProperty<T>.InvalidateAll()` advances an epoch before worker writes;
- workers write one attached-property slot per entity key;
- publication uses `Volatile.Write`;
- reads use `Volatile.Read`;
- total counters use `Interlocked.Add`.

The source explicitly requires one writer per key and invalidation between passes. The current partitioning divides list index ranges, so one entity entry is processed by one partition in the normal list model.

This does not prove absence of every race, but it is materially stronger than an unsynchronized global-dictionary parallel loop.

## Round/scenario cleanup

`Entity.RemoveAll` has a Harmony finalizer that calls `TryClearAll()`.

`DisposeProjectSpecific()` calls `ClearCullingState()`.

`ClearCullingState()` clears:
- shadow buffers/quadrant state;
- sorted/index linked lists;
- clipping/prediction sets;
- hull/entity/character working lists;
- all attached-property tables;
- previous view position;
- dirty-state marker.

Therefore stale per-entity culling state has explicit scenario and plugin-dispose cleanup.

## Harmony unload ownership

Shadow Culling obtains `IHarmonyProvider` from the built-in plugin service provider and calls `PatchAll()`.

Its own `Plugin.Dispose()` does not call `UnpatchSelf()`, but this is not an unload leak in the 1.15 host model.

Official 1.15.34.1 host behavior:
1. plugin `IBarotraumaPlugin.Dispose()` executes;
2. plugin data/load context unload is initiated;
3. transient services are disposed;
4. `ImplHarmonyProvider.Dispose()` calls `harmony?.UnpatchSelf()`.

Therefore Harmony cleanup is host-managed for this plugin.

## ThreadStatic object-pool question

The exact package has:
- a static `ObjectPool<PooledLinkedList<Segment>> segmentListPool`;
- per-thread caches stored in `[ThreadStatic] ThreadLocalCache[]`;
- each cache holds an owner reference;
- `Cull<T>` rents from this pool, including when invoked on PLINQ worker threads.

`DisposeProjectSpecific()` does not explicitly dispose `segmentListPool`.

This initially raised a possible collectible-AssemblyLoadContext retention hypothesis.

### Control experiment

A standalone .NET collectible-ALC test was run on the user's machine:
- control plugin executed work on a thread-pool thread without a ThreadStatic reference;
- experimental plugin stored a plugin-owned object in a `[ThreadStatic]` field on a thread-pool thread;
- both ALCs collected after `Unload()` + forced GC;
- result:
  - control: `alc_alive=False`;
  - ThreadStatic case: `alc_alive=False`.

Interpretation:
- a thread-pool ThreadStatic reference alone did **not** reproduce collectible-ALC retention;
- the Shadow pool concern is therefore downgraded from suspected unload bug to **real-plugin unload verification only**;
- no claim of an actual leak is made.

A real Barotrauma hot-unload/reload test remains useful because the exact pool adds finalizable caches and richer references than the minimal control.

## Shared LightManager ownership with Rebound Guard

Both Shadow Culling and Rebound Guard can touch `LightManager.UpdateObstructVision`.

Current canonical load order places Shadow Culling first.

Rebound's own safety logic detects a foreign owner on that surface and fails closed for its LOS vertex-allocation optimization while leaving other client fast paths active.

The real Windows Rebound report already matches this expected shape.

Disposition:
- expected fail-closed shared ownership;
- not a hard conflict;
- reopen if load order or either version changes.

## Remaining runtime gate

Before Shadow Culling becomes fully client-clear:
1. clean canonical client profile, without test probes;
2. identical scene/control seed;
3. Shadow OFF / ON / OFF or symmetric A/B;
4. p50/p95/p99/max frame-time plus allocation/working-set observation;
5. repeated round start/end/reload;
6. plugin unload/reload verification;
7. visual correctness check for entities/characters/lights around viewport boundaries.

Current disposition remains MAIN candidate.

Prior complete freeze remains **F0 / UNATTRIBUTED**.
