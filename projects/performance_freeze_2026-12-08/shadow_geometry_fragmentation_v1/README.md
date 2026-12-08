# Shadow Culling 3.2.3 exact-source fragmentation microbenchmark

This harness isolates the exact `Segment.ClipFrom` geometry routine from the installed Shadow Culling 3.2.3 source archive. It does not launch Barotrauma, patch the game, or modify any Workshop configuration.

## Reproduction

From PowerShell:

```powershell
.RunGeometryAudit.ps1 -GameRoot "D:steamsteamappscommonBarotrauma"
```

The runner:
- verifies Workshop package 3621263586 is version 3.2.3 for game 1.15.34.1;
- verifies the exact source archive SHA-256;
- extracts only Segment, Shadow, Ray2D, RayRange and Quadrant source files to an ignored temporary folder;
- compiles the exact geometry code against the game's MonoGame/XNA assemblies;
- writes results to `results/latest.json`.

The test-only `ConvexHull` stub is required only because `Shadow` stores a source-hull reference; `Segment.ClipFrom` does not inspect it. The Vector2 extension stub supplies the exact CrossProduct operation used by the geometry code.

## Scenario

One farthest occluder segment spans 120 degrees at radius 13,038. It is clipped in sequence by N nearer shadows at radius 2,608. Each near source edge has original length 2 world units (above the game's 1-unit rejection threshold), then its endpoints are expanded by 1 unit on both ends exactly as `CollectVisibleShadows` does. The near angular intervals are disjoint; at N=1,024 they cover 75% of each cell.

This models the first farthest-shadow iteration of `FilterOutOccludedShadows`: the current shadow is detached, all N other shadows are still in the linked list, and every current fragment is passed to `ClipFrom` for each other shadow.

## Interpretation and limits

- The observed fragment count grows linearly: N near shadows produce N+1 remaining fragments on the far edge.
- The number of exact `ClipFrom` calls grows quadratically: N(N+1)/2.
- At N=1,024, this single outer iteration performs 524,800 calls and leaves 1,025 fragments.
- The harness uses a List for fragment storage, not the mod's PooledLinkedList; elapsed milliseconds are not a Barotrauma frame benchmark.
- The test does not model camera WorldView/AABB inclusion, the full ConvexHull vertex construction, or the subsequent outer-shadow iterations. It is an adversarial geometry stress case, not proof that an ordinary campaign produces this arrangement.
- No superquadratic or exponential growth is established by this experiment. The defensible result is linear fragment growth and quadratic ClipFrom work for this first farthest-shadow pass.
