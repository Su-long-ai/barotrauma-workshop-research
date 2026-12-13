# QYZ OMEGA D1 Z3→Z4 cloud causal isolation

## Verdict

**Dense waypoint insertion is the necessary cloud-tested fix. The 208 px divider widening is not necessary and should not be migrated to the production ship.**

This evidence uses the real Home & Harbor bytes from the owner's private Library only as an ephemeral runtime input. Paid DLC bytes are not committed to GitHub.

## Corrected test method

- Never select runtime entities by serialized numeric ID; Barotrauma remaps entity IDs at load.
- Select the Z4 leak wall by runtime geometry/hull relation.
- Start the test mechanic on a valid source-hull Path WayPoint, not `Hull.WorldPosition` (which can coincide with a shaft).
- Equip an existing combat diving suit and its existing oxygen tank; no resources are spawned.
- Drive AI with `HumanAIController.SetForcedOrder(FixLeaks)` and elevate only the test objective priority.

## A/B results

| Candidate | Natural start | Result | Time | Final damage | Interpretation |
|---|---:|---:|---:|---:|---|
| R41 baseline | x=160 | FAIL | 50 s | 35 | sparse path chooses a poor executable route |
| R41 same physical start as dense candidate | x=510 | PASS | 4.5 s | 13.028311729431152 | original physical opening is traversable when started at the boundary |
| Opening-only (208 px; sparse path) | x=160 | FAIL | 50 s | 35 | widening alone does not fix natural AI execution |
| Dense-only (original walls) | x=510 | PASS | 3 s | 8.281721115112305 | dense path is sufficient |

## Dense-only stability

Three independent Z3→Z4 dedicated-server repeats: **4.0 s, 3.0 s, 5.5 s; 3/3 PASS**, each reaching Z4, repairing the real leak, ending `damage=0`, `leak=false`. A separate **Z4→Z3 reverse gate also PASSed in 2.0 s**, reaching Z3 and reducing damage 35→6.71 with `leak=false`.

## Static regression

Dense-only changes no non-WayPoint entity: **1996/1996 unchanged**. It adds eight waypoints and changes only waypoints 1864, 1865 and 1889. Structures 1293/1294 remain at the original R41 geometry.

## Product migration rule

The cloud branch is an R41-derived hypothesis harness, not the true post-R45/R50 product baseline. Do **not** replace the product ship with this artifact. When the true local R50/R51 baseline becomes available, transplant only the dense Z3↔Z4 waypoint topology, then rerun the local coverage and broader regression gates.


## Repeated bidirectional stress

A single mechanic was kept alive in one dedicated-server round and the same Z3↔Z4 boundary was damaged/repaired **10 consecutive times**, alternating direction every cycle. Result: **10/10 PASS**. Cycle times were 4.5, 4.0, 3.0, 6.0, 4.0, 4.5, 4.5, 3.5, 4.0 and 4.5 seconds. Every cycle reached the opposite hull and ended with `leak=false`; no path-cache or repeated-order deadlock appeared.
