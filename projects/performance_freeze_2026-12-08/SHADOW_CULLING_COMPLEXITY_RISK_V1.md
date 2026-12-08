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
- each other-shadow comparison can be repeated for every currently surviving clip segment;
- the source contains no hard per-frame work budget or early bailout based on segment count/time;
- a synthetic exact-source test now demonstrates linear fragment growth and quadratic `ClipFrom` calls for one farthest-shadow iteration;
- **superquadratic or exponential growth is not established** by the current evidence.

This remains the strongest static long-frame risk found in the current Shadow Culling implementation.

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


## Exact-source fragmentation experiment V1

A reproducible microbenchmark now extracts the exact `Segment.cs`, `Shadow.cs`, `Ray2D.cs`, `RayRange.cs` and `Quadrant.cs` from the installed 3.2.3 source archive and calls the real `Segment.ClipFrom(Shadow,...)` implementation.

Reproduction:
`shadow_geometry_fragmentation_v1/RunGeometryAudit.ps1`

Evidence:
`shadow_geometry_fragmentation_v1/RESULT_V1.json`

Exact package archive:
- Workshop ID: `3621263586`;
- mod version: `3.2.3`;
- game version: `1.15.34.1`;
- `ShadowCulling.zip` SHA-256: `8790AE492A57DFBA03C9CA69FA31765F9FDB16409C566D69379D7226BC8021DE`.

### Scenario

The harness models the first `FilterOutOccludedShadows` iteration:
- one farthest shadow with a single initial occluder segment;
- N nearer shadows remain in the linked list and are processed sequentially;
- each near source edge has original length 2 world units, above the source's 1-unit rejection threshold;
- endpoint extension of 1 unit per side is reproduced;
- near intervals are disjoint within the far shadow's angular span.

At N=1,024:
- the far edge ends with 1,025 fragments;
- the first farthest-shadow pass performs **524,800 exact ClipFrom calls**;
- this is exactly `N(N+1)/2` for this constructed geometry.

| Near shadows | Remaining fragments | ClipFrom calls |
|---:|---:|---:|
| 64 | 65 | 2,080 |
| 128 | 129 | 8,256 |
| 256 | 257 | 32,896 |
| 512 | 513 | 131,328 |
| 768 | 769 | 295,296 |
| 1,024 | 1,025 | 524,800 |

This confirms:
- fragment count grows linearly in this adversarial pattern;
- the first farthest-shadow iteration grows quadratically in ClipFrom calls;
- there is no fixed fragment cap in the observed path.

### Limits

This is a geometry microbenchmark, not a game-scene reproduction:
- fragment storage uses `List<Segment>`, not the mod's `PooledLinkedList`;
- the harness does not model camera WorldView/AABB admission, full convex hull construction, or the complete quadrant-mask calculation;
- it does not run the remaining outer-shadow iterations;
- elapsed milliseconds were measured on .NET 10.0.15 after roll-forward from a net8.0 target and are not Barotrauma frame timings.

The operation counts are the primary result. The test does **not** establish that an ordinary campaign produces 1,024 such shadows, nor does it establish superquadratic growth. It supplies a concrete high-complexity input for the next client probe.

## Runtime follow-up

The new `shadow_client_probe_v2` records full-arm frame p50/p95/p99/max and directly times `PerformEntityCulling`, without periodic render-loop file writes. Its A/B toggle is in-memory and does not modify the persistent Shadow Culling setting.

The client runtime test remains NOT RUN. Use a clean canonical profile and a user-approved test window before drawing any conclusion about real-world impact.
