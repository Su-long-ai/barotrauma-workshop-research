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

The contrast rules out a waypoint-only correction and shows why reaching the room cannot stand in for a repair. The third isolated candidate restores the original landing nodes, offsets the new direct entry points away from ambiguous source/exit waypoints, and uses the **same official deck prefab at its default 0.5 scale** on short jamb aprons (no device parameter edits). This adds physical head clearance by the ladders. Its terminal result and the later correction are recorded below; this is not ship-wide acceptance.

## Native topology and the first clearance correction

An independent read-only game probe started and loaded the exact C2 experimental .sub. It resolved both added hatch items to their own gap, found both initially closed, and the native gap graph explicitly linked the matching D4 and D5 hull in sectors 2 and 4. Thus adding the hatches did actually change the native map; its 2/8 failure cannot be dismissed as the server silently choosing the wrong .sub.

The third candidate `4292c09882e9afa3c5c6643b88b3f57f76f4ca6b283173991c5636d00b2d39ec` produced **6/8** at the unchanged 14 s gate: #2 99.99%, #3 100%, #5 100%, #6 99.98%, #7 89.10%, #8 99.99%; #1 and #4 still 25%, despite reaching the right hull. The two remaining stops moved from roughly 342/333 px away to roughly 199/189 px away. This is consistent with reaching the transition between the new thin aprons and the original deeper deck; that interpretation is not counted as a pass. A fourth candidate extends the narrow aprons along the affected aisles without moving the pumps, changing device values, widening the hull/Gaps, or changing the fixed probe.

## Final D5 candidate: native 8/8, do not auto-install

- Exact fourth candidate .sub SHA-256 **`0f5eb3f33f5f1567e17e174abeb2fe973d973885c720533cbfecdb1580a5b591`**; exact native Windows Dedicated Server 1.15.40.0 SHA-256 `835c3c94dc9a0f0e492d464e1007105696cbbf7ba9c3c01b0ee91285b20ef484`. Original canonical R68 and active game were not changed.
- Preserved the third candidate's accessible Z2/Z4 transitions. Extended the physically thin aprons near the Z1/Z3 approaches and at the Z4 side using the existing official deck prefab's normal geometry ratio; the same eight pumps retain their original positions, IDs, normal parameters and wires. The earlier shoulder position-only correction is preserved. LuaCs is test instrumentation, not a ship dependency.
- Unchanged original official-native D5 probe `4c1fdfb5ac9bb96345f244e816434732e790585f` reached `tested=8, passed=8, PASS=true, DONE=true`. Final condition by original target index: **95.44%, 100%, 100%, 91.02%, 100%, 100%, 100%, 99.99%**. Every case reached the correct target hull and performed native repair within the unchanged 14 s / ≥80% gate. Native StartRound and EndRound, licensed DLC, server exit 0, no hard errors.
- Reproduction: [standalone builder](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/4d85c74fdac4cdc98d65226f44ca5c5715e92841/projects/qyz_omega_ship_2026-12-12/probes/build_r69_d5_review_candidate.py) reads only the exact known R68 submarine and creates a new output; it never launches a client, server, Steam, or touches an existing file. It was run independently and reproduced the exact tested compressed SHA. Example: `python build_r69_d5_review_candidate.py --source QYZ-OMEGA-RUNTIME_R68.sub --output QYZ-R69-D5-review.sub`.
- **Still not independently accepted on this complete candidate:** graphical piloting/visual quality, multi-stop G6, an actual campaign save/reload, all other failures/drainage/cover spots and repeatability across varying seeds/crew layouts. Earlier R68 tests and specific first shoulder proof are not promoted to ship-wide PASS for this newer .sub. The repaired candidate was not installed into or written over the user's game, default saves, release, or Workshop.
