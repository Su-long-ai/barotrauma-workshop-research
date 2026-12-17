# D5 repair route isolation on licensed Barotrauma 1.15.40.0

Exact stock R68 ship SHA-256 `18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4`; official native server revision `dc101808c1` and automatically loaded installed Home & Harbor DLC. The previous frozen 8-pump test was **2/8**. Two clean background control servers tested the six failures with a new mechanic, stock diving suit and wrench for each pump, the same 14 s window and native repair. The close-range control starts the worker at an actual Path waypoint in the target hull; the cross-deck control keeps the original D4 source-room rule. These diagnostic results do not replace the original 8-target gate.

| Pump in original run | From within target D5 hull | From original D4 source with a fresh mechanic |
| --- | --- | --- |
| 1 / Z1 | 99.98%; interacts/repairs | Enters Z1, remains about 301 px across and 65 px higher at deadline; no interaction, 25%. |
| 3 / Z2 | 99.98%; interacts/repairs | In Z1 at deadline, misses Z2; no interaction, 25%. |
| 4 / Z3 | 100%; interacts/repairs | Enters Z3, about 334 px across and 42 px higher at deadline; no interaction, 25%. |
| 6 / Z4 | 100%; interacts/repairs | In Z3, misses Z4; no interaction, 25%. |
| 7 / Z4 | 100%; interacts/repairs | In Z3, misses Z4; no interaction, 25%. |
| 8 / Z5 | 100%; interacts/repairs | Reaches Z5 and repairs to 100%, unlike the original reused-worker test. This means one fresh success; it does not erase the original failure. |

All 12 fresh workers were alive at their case deadlines and properly equipped; zero actual interaction in the five cross-deck failures. This isolates a real traversal bottleneck rather than a broken fixture's equipment or pump prefab. Near-case 6/6, cross-case 1/6. The read-only path graph has no direct D4⇄D5 hatch in Z2 or Z4; some closest-path routes span 1,196–2,656 px. Z1/Z3 also may stall at a ladder landing before moving sideways, even when the worker is in the correct hull.

Two isolated candidate geometries preserve all eight D5 pump prefabs, positions, IDs, settings, containment, power wires and original hull-level water. One candidate supplies missing graph edges and lowers the existing ladder-foot nodes by 32 px; the second additionally introduces two stock, normally closed hatch-and-ladder paths in the two missing zones, with matched Gap and real floor opening. Both preserve the earlier position-only shoulder repair. The original 8-pump probe is byte-locked at `4c1fdfb5ac9bb96345f244e816434732e790585f`; it still uses the original D4 starting rule, eight physical pump objects, 14 s deadline and the unchanged >=80%/native repair/target-hull verdict. Runtime candidate results are required before promotion.

The user's live game, desktop foreground, Steam and campaign files were not used by these test servers. No graphical gameplay, released ship update, or promotion is claimed.

## First native candidate comparison

Both variants loaded on licensed 1.15.40.0 and reached the unchanged byte-locked eight-pump verdict (native start and end, exit 0, no hard server errors). Neither should be installed or promoted.

| Candidate SHA-256 | Change | Original eight-pump gate |
| --- | --- | --- |
| `305817b3911e1e2c0b7019f22baed4953d9c5affd8a69323ded558018dfb5299` | Corridor and ladder waypoint changes only, apart from already-known shoulder positioning | **3/8** (#2, #5, #8). |
| `37b3fbe395c7669288d1654729596d50bae78d48373c6a3fd87e0dac72d77872` | Same graph plus two direct normally closed official hatch/ladder assemblies | **2/8** (#2, #8). Z4 pumps #6 and #7's mechanic enters the correct room this time but cannot reach the device; #5 regresses to 25%. Z2 #3 still takes the old detour. |

The contrast rules out a waypoint-only correction and shows why reaching the room cannot stand in for a repair. The third isolated candidate restores the original landing nodes, offsets the new direct entry points away from ambiguous source/exit waypoints, and uses the **same official deck prefab at its default 0.5 scale** on short jamb aprons (no device parameter edits). This adds physical head clearance by the ladders. Its acceptance is still pending; do not present it as a repaired ship.

## Native topology and the first clearance correction

An independent read-only game probe started and loaded the exact C2 experimental .sub. It resolved both added hatch items to their own gap, found both initially closed, and the native gap graph explicitly linked the matching D4 and D5 hull in sectors 2 and 4. Thus adding the hatches did actually change the native map; its 2/8 failure cannot be dismissed as the server silently choosing the wrong .sub.

The third candidate `4292c09882e9afa3c5c6643b88b3f57f76f4ca6b283173991c5636d00b2d39ec` produced **6/8** at the unchanged 14 s gate: #2 99.99%, #3 100%, #5 100%, #6 99.98%, #7 89.10%, #8 99.99%; #1 and #4 still 25%, despite reaching the right hull. The two remaining stops moved from roughly 342/333 px away to roughly 199/189 px away. This is consistent with reaching the transition between the new thin aprons and the original deeper deck; that interpretation is not counted as a pass. A fourth candidate extends the narrow aprons along the affected aisles without moving the pumps, changing device values, widening the hull/Gaps, or changing the fixed probe.
