# Shadow Culling Geometric Complexity / Long-Frame Risk V1

Target: Shadow Culling 3.2.3, source commit `715e26de30b704e8da3f9e3cdf5b889a98c161c3`.

This is a separate risk from deadlock/task lifetime. Source inspection does not show a classic lock cycle, but it **does** show synchronous geometric work whose cost can grow sharply with visible shadow complexity.

## Synchronous location

`PerformEntityCulling()` runs from the client render/LOS path through the `LightManager.UpdateObstructVision` finalizer.

The entire culling pass completes synchronously before the draw path proceeds. Therefore a pathological CPU spike here presents to the user as:
- the client image stops advancing;
- input/UI may appear frozen if the main/render path is blocked;
- no exception is required;
- after the expensive pass returns, the game may resume.

That symptom class is compatible with a "long frame" and can resemble a deadlock.

It is **not evidence that the user's previous freeze came from this mod**.

## Cost stages

Let:
- `S` = valid visible shadow/occluder count;
- `E` = visible non-character map entities tested for culling;
- `H` = eligible hull count.

### 1. Shadow collection

The source walks visible convex hulls, filters them against camera bounds and builds `validShadowBuffer`.

Then it sorts shadow indices by distance:
- collection: roughly proportional to visible convex hulls;
- sort: `O(S log S)`.

This stage is bounded and straightforward.

### 2. Occluded-shadow filtering

`FilterOutOccludedShadows()` is materially heavier.

For each current shadow, the code:
- detaches it from the linked list;
- iterates the other retained shadows;
- clips a temporary linked list of occluder segments against each other shadow.

A single `Segment.ClipFrom(Shadow,...)` can return up to **3 output segments**.

There is no explicit maximum for `shadowClippingOccluders.Count`.

Therefore:
- even ignoring fragment growth, the nested shadow-vs-shadow structure is at least quadratic-like in dense cases;
- when clipping repeatedly splits surviving segments, the amount of inner work can exceed a simple `S²` model;
- the source contains no hard per-frame work budget or early bailout based on segment count/time.

This is the strongest static long-frame risk found in the current Shadow Culling implementation.

### 3. Shadow prediction while moving

`ApplyShadowPrediction()` runs when:
- culling interval is greater than one simulation step;
- view direction is non-trivial.

It first classifies all shadows, then for each shadow whose start/end is prediction-sensitive it can scan the full shadow list again.

Baseline worst-case shape is `O(S²)` distance/geometric checks.

This work is on the synchronous culling path.

### 4. Entity culling

For hulls/entities above the tolerance, the source parallelizes the outer entity ranges across at most four PLINQ workers.

For each entity it can:
- construct one or two relevant bounding-box edges;
- test those edges against every surviving shadow;
- maintain a temporary clipping list;
- repeatedly split/replace segments with `ClipFrom`.

Ignoring fragmentation, the shape is roughly `O(E × S)`.
Fragmentation can increase the constant/work beyond that simple product.

Parallelizing the outer entity ranges reduces wall-clock cost on suitable CPUs but does not change the total geometric work, and the calling draw pass waits for all workers.

## Why this matters for very large submarines

The user's collection explicitly targets very large/complex player submarines and dense combat/world content.

Those scenes can simultaneously increase:
- visible hull/entity count;
- LOS convex-hull/shadow count;
- moving/animated occluders;
- structures and items inside the camera;
- entity-culling outer work.

A performance mod that is beneficial at normal `S/E` can therefore cross into an unfavorable regime on an unusually large vessel.

This must be measured, not assumed.

## Existing diagnostic observability

When Shadow Culling debug logging is enabled, the source periodically reports:
- mean `Draw:ShadowCulling` time;
- culled hull count / hull candidates;
- culled non-hull count / candidates;
- surviving / valid shadow count;
- clipping-list pool statistics.

These are high-value pre-freeze markers.

If a future apparent freeze occurs and the last logs show rapidly increasing:
- valid shadows;
- culling milliseconds;
- clip-pool creation/rent/discard pressure;

that would materially strengthen the long-frame hypothesis.

Without such evidence it remains a hypothesis.

## Client stress gate

A promotion-quality Shadow Culling client test should include at least two scene classes:

### Normal scene
Representative campaign submarine and typical visible population.

### Worst intended scene
The largest/highest-complexity final player submarine available in the collection, with:
- LOS enabled;
- camera placed where many rooms/structures are in or near view;
- representative moving crew/enemies;
- repeated camera movement to exercise prediction.

For each scene:
1. SC-B culling disabled in-place;
2. SC-A culling enabled;
3. repeat B/A or A/B/A to control drift.

Capture:
- frame-time mean;
- p95/p99/max frame time;
- `Draw:ShadowCulling` timing;
- valid/surviving shadow counts;
- candidate/culled entity counts;
- clip-pool statistics.

Promotion should optimize **tail frame time**, not just average FPS.

## Safety interpretation

Current source evidence supports:

- **deadlock/task-lifetime risk:** low from the culling implementation itself;
- **pathological synchronous long-frame risk:** medium/high until measured on the largest intended scene;
- **client rendering correctness risk:** still runtime-gated;
- **server risk:** low/orthogonal because the feature is client render-focused.

The previous complete freeze remains **F0 / UNATTRIBUTED**.
