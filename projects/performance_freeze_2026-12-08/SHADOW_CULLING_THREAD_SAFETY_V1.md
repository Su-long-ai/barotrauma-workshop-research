# Shadow Culling Thread / Freeze Safety Audit V1

Target: Shadow Culling 3.2.3, source commit `715e26de30b704e8da3f9e3cdf5b889a98c161c3`.

This audit addresses whether the current client rendering optimization has an obvious task-lifetime, lock-cycle, or cross-pass race mechanism that could explain a complete freeze. It is source evidence only; client runtime remains required.

## Execution model

The culling pass runs from the client render path:

- `GameScreen.Draw` is transpiled to bracket the main viewport draw with `MainViewportDrawStart/End`.
- `LightManager.UpdateObstructVision` Finalizer calls `PerformEntityCulling` only while culling is allowed.
- culling is allowed only when:
  - `CullingEnabled` is true;
  - the main viewport is being drawn;
  - LOS is enabled and not `None`;
  - a singleplayer session is running or the multiplayer client has started.

There is no runtime `Task.Run`, background loop, custom scheduler, semaphore, monitor, or explicit lock in the culling path.

## Parallel work

Only two collections use PLINQ parallelism:

1. candidate hulls;
2. other visible map entities.

Both use:

```
Partitioner.Create(..., rangeSize: 50)
    .AsParallel()
    .WithDegreeOfParallelism(min(Environment.ProcessorCount, 4))
    .ForAll(...)
```

Parallel execution starts only above the tolerance derived from the 50-element partition size. Characters are culled serially.

Important properties:

- `ForAll` is a synchronous terminal PLINQ operation; the calling draw/culling pass does not continue until all partitions complete.
- maximum degree of parallelism is 4.
- the source does not keep worker tasks between frames.
- source lists (`hullsForCulling`, `entitiesForCulling`) are populated before the corresponding `ForAll` and are not cleared/rebuilt until it returns.
- workers read the already-built `sortedShadowIndices` and shadow buffers.
- each worker processes a non-overlapping index range.
- total-cull counters use `Interlocked.Add`.

This does not exhibit a fire-and-forget lifetime or an explicit wait-cycle structure.

## Per-entity result publication

`AttachedProperty<T>` is the per-entity result store.

The implementation explicitly supports parallel workers with one writer per key:

- backing store: `ConditionalWeakTable<object, Slot>`;
- a worker writes `slot.Value` and then publishes the current generation with `Volatile.Write`;
- readers check the generation with `Volatile.Read`;
- `InvalidateAll()` is a generation increment via `Interlocked.Increment`;
- the source explicitly requires invalidation not to run during a parallel write pass.

Current call ordering satisfies that requirement inside one culling pass:
- invalidate first;
- freeze source collections;
- run blocking PLINQ;
- resume main flow only after workers have joined.

## Temporary clipping storage

Each worker calls `segmentListPool.RentLease(...)`.

The pool:
- uses a per-thread LIFO cache plus a `ConcurrentQueue` shared pool;
- uses Interlocked/Volatile state, not user locks;
- returns the rented list through a scoped lease;
- drops or drains objects safely when disposed;
- thread-cache finalizers catch exceptions to avoid taking down the finalizer thread.

This prevents workers from sharing one mutable clipping list.

## State cleanup

`ClearCullingState()` clears:
- shadow buffers/state;
- sorted/candidate lists;
- pooled linked-list scratch state owned by the main culling state;
- predictable-occluder sets;
- hull/entity/character candidate lists;
- AttachedProperty tables;
- previous interpolated view position;
- dirty flag.

It is called by:
- client `DisposeProjectSpecific()`;
- `Entity.RemoveAll` Finalizer through `TryClearAll()`;
- disabling culling through UI/command when dirty.

The plugin itself delegates Harmony ownership to the built-in host `IHarmonyProvider`; source does not manually unpatch in `Dispose`. The plugin's own development guidance states host-registered services/hooks are released with the plugin service/load context. Therefore manual-unpatch absence is not, by itself, evidence of a leaked patch.

Residual lifecycle risk:
- source does not contain an explicit mutex preventing host-driven `DisposeProjectSpecific` from another thread while a PLINQ pass is executing;
- current game/plugin architecture normally invokes draw and lifecycle transitions on controlled threads, but this audit does not prove that host-side ordering;
- a client runtime unload/reload test is still required.

## Patch fallback behavior

Three important transpilers are wrapped in try/catch and return the original instruction stream if their expected IL pattern is not found:

- `GameScreen.Draw`;
- `LightManager.UpdateObstructVision`;
- `Structure.IsVisible`.

This is fail-open to vanilla behavior for those transpilers instead of deliberately leaving a partially emitted instruction stream.

Other render hooks are narrow Prefix/Finalizer patches:
- `Submarine.DrawBack/DrawDamageable/DrawFront`: inject a predicate;
- `Character.Draw`: skip a character only when its culling result says hidden;
- `Entity.RemoveAll`: state cleanup.

## Settings / isolation capability

There is **no separate parallelism toggle** in current source.

Supported runtime settings include:
- `cullingenabled` (default true);
- `cullinginterval` (default 0.05 s);
- debug logging/drawing options.

Supported local console command:

`shadowcullingtoggle`

It flips `CullingEnabled`; when disabling, it immediately clears culling state.

Therefore a valid freeze A/B must compare:
- A: package loaded, culling enabled;
- B: same package/load order, culling disabled;
- A2: culling enabled again;

not an invented “parallel off” configuration.

## Complete-freeze assessment

Source inspection does **not** show a classic:
- orphaned background task;
- lock-order cycle;
- semaphore wait;
- cross-frame worker task;
- unbounded worker count.

A synchronous PLINQ worker can still stall the render/main path if:
- one worker enters pathological computation;
- a runtime/library bug blocks inside PLINQ;
- another mod mutates data the pass assumes stable;
- the host invokes teardown concurrently with a pass;
- GPU/driver/render work outside this culling CPU path stalls.

Therefore the user's earlier complete freeze remains **F0 / UNATTRIBUTED**.

## Promotion / diagnostic gates

Before MAIN client promotion:
1. same scene, Shadow Culling OFF vs ON vs OFF/ON repeat;
2. large submarine / high visible-entity scene that actually crosses the parallel threshold;
3. capture frame-time mean + p95/p99, culling-time counter and visible-entity counts;
4. repeat round end / next round / return to menu;
5. verify no stale culling state after `Entity.RemoveAll`;
6. visual acceptance: no missing visible entities, flicker, stale shadows, or incorrect character disappearance.

If a complete client freeze becomes reproducible, the first isolation arm is `shadowcullingtoggle`, not removal of unrelated performance mods.
