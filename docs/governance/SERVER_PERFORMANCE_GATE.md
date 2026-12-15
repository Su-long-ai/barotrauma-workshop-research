# Server Performance Gate (SP1)

SP1 is a dedicated-server simulation-performance gate. It is separate from G7 lifecycle stability and from Windows graphical-client acceptance.

A candidate can be stable (G7 PASS) while still producing unacceptable main-loop latency. SP1 exists to fail closed on that case.

## Automatic heavy-vessel trigger

A vessel is SP1-required when any of these static conditions is true:

- Item count >= 3000
- Wire count >= 1500
- signal / logic component count >= 500
- explicitly designated flagship / super-heavy / carrier where the expected gameplay load is materially above the normal fleet baseline

Run `scripts/classify_heavy_vessel_perf.py <submarine.sub>` to produce the static classification.

## Minimum runtime evidence

SP1 must use the exact candidate composition and exact candidate vessel identity. A valid receipt requires:

- fresh DedicatedServer process for the reference vessel;
- fresh DedicatedServer process for the candidate vessel;
- same runner, same exact composition, same game version and same probe implementation;
- real campaign round start;
- at least 15 seconds warm-up before measurement;
- at least 120 seconds measured per vessel;
- main-loop responsiveness probes at <= 2.0 second cadence;
- `showseed` is the primary barrier probe; if it is silent, `campaigninfo` is used immediately as an independent liveness probe within the same cadence window;
- at least 50 primary attempts and 30 successful liveness responses per vessel; primary-command silence alone is not a simulation failure if the independent liveness probe responds;
- process CPU/RSS/thread/handle sampling;
- native Barotrauma `Running slowly (... updates/s)!` warnings captured;
- primary console-command misses remain diagnostic; a true liveness miss requires both the primary and independent fallback command to fail. At least 30 successful liveness samples are still required, so a frozen/unresponsive server cannot pass.

The probe is deliberately server-side. It measures simulation responsiveness, not GPU rendering or client frame pacing.

## Initial fail-closed thresholds

The candidate passes only when all are true:

- reference native slow-warning count <= 2 during the measured window; candidate warnings <= max(1, 2 x reference);
- liveness success count uses primary + independent fallback responses, so command-specific silence cannot masquerade as a freeze;
- latency thresholds compare the **same primary `showseed` operation** between reference and candidate; fallback `campaigninfo` latency is not mixed into that distribution;
- p95 primary RTT <= max(50 ms, 2.0 x reference p95);
- p99 primary RTT <= max(100 ms, 2.5 x reference p99);
- maximum primary RTT <= 500 ms;
- primary RTT samples >250 ms <= 1;
- no material server/load/compile/runtime error;
- exact vessel identity is confirmed for both reference and candidate.

These are release-safety thresholds, not a claim that a 50 ms server stall is visually acceptable on a client. Windows ClientPerf remains independent and can be stricter.

## Promotion rule

For an SP1-required vessel:

- `PENDING`, `STALE`, `BLOCKED` and `NOT_PROVEN` are promotion blockers.
- Only `PASS_EXACT` or `PASS_PROFILE` can satisfy SP1.
- Missing SP1 evidence cannot be substituted by G7 lifecycle, memory soak, protocol-client load, G6 transition or graphical-client acceptance.
- Exact final compositions containing an SP1-required default vessel cannot become READY until the exact-final SP1 gate passes.

Machine tools:

- `scripts/classify_heavy_vessel_perf.py`
- `scripts/probe_heavy_vessel_server_perf.py`
- `scripts/validate_heavy_vessel_perf_receipt.py`

## Current B1 application

The current B1_FINAL candidate contains `DTV-N`. DTV-N is below the automatic static SP1 trigger, but the final release plan explicitly requires an exact-final SP1 qualification because it is the flagship default vessel. Since Revision 23, the SP1 reference is `[LRSS] D-15歼星舰`, a surviving vessel in the exact final composition with existing dedicated-server identity evidence. The former `Bastion F 1.06` reference was retired when its real Steam owner/client `SubscribeItem` path returned `k_EResultFileNotFound`; keeping a removed, unsubscribable Workshop root as the SP1 reference would violate the exact-composition requirement. Reference and candidate still run as fresh DedicatedServer campaigns on the same exact profile and must independently satisfy identity, liveness, slow-warning and latency checks.
