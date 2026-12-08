# Rebound Guard 32-Client Protocol Efficacy V1

Target: Barotrauma 1.15.34.1, current sonar-free FULL profile, 32 protocol clients.

Authority: `rebound_protocol_ab_v1/RESULT.json`.

## Validity

The accepted run used:
- symmetric order: baseline #1 -> optimized #1 -> optimized #2 -> baseline #2;
- identical current FULL package set;
- identical seed `qyz-rebound-protocol-ab-v1`;
- 32/32 connected and 32/32 entered the round in every arm;
- zero disconnects;
- zero hard package/compile/runtime errors;
- four stable 10-second Rebound metrics windows per arm.

This supersedes the earlier sonar-contaminated attempt.

## Aggregate result

| Metric | Baseline | Optimized | Ratio opt/base | Direction |
|---|---:|---:|---:|---|
| simulation / wall | 0.999913 | 0.999975 | 1.000063 | neutral/slightly favorable |
| updates/s | 59.9949 | 59.9996 | 1.000077 | neutral/slightly favorable |
| avg update ms | 3.2359 | 3.2183 | 0.9946 | ~0.55% lower |
| p99 update ms | 4.7695 | 4.6619 | 0.9775 | ~2.25% lower |
| **max update ms** | **10.4641** | **17.0373** | **1.6282** | **~62.8% higher** |
| allocation MiB/s | 112.2615 | 108.6326 | 0.9677 | ~3.23% lower |
| GC pause ms | 102.9956 | 101.4674 | 0.9852 | ~1.48% lower |
| working set MiB | 1491.23 | 1480.09 | 0.9925 | ~0.75% lower |
| avg network ms | 1.9412 | 1.8254 | 0.9404 | ~5.96% lower |
| p99 network ms | 8.1392 | 7.6866 | 0.9444 | ~5.56% lower |
| max network ms | 25.0559 | 17.9742 | 0.7174 | ~28.3% lower |
| network ms/s | 116.4594 | 109.5207 | 0.9404 | ~5.96% lower |

## Interpretation

The result is not a blanket "Rebound faster everywhere".

What is currently supported:
- server throughput is unchanged;
- normal update latency is slightly better;
- allocation/GC/memory are modestly better;
- network cost and network tail latency are materially better under 32-client protocol load.

The open tradeoff is **rare simulation-update maximum latency**:
- both optimized repetitions had a materially higher maximum update time than the two baseline repetitions;
- therefore this is not dismissed as a single malformed arm;
- mean and P99 still improve, so removing the whole optimizer would discard real network/allocation gains.

## Successor isolation

The next authority is the dedicated three-arm parallel-path isolation:

1. `baseline`;
2. full `optimized`;
3. `parallel_off` = optimized with only:
   - `ParallelConstraintPreparation=false`;
   - `ParallelConstraintSolver=false`.

The purpose is to determine whether the max-update regression belongs to the two parallel Farseer paths while the other Rebound optimizations preserve the network/allocation gains.

Decision logic:
- if `parallel_off` restores max-update tail while keeping most network gains, prefer a safer default with those two paths off;
- if `parallel_off` does not restore the tail, continue isolating other high-cost paths rather than disabling all of Rebound;
- if the max-update difference disappears with more repetitions, retain optimized defaults but record the uncertainty.

## Freeze attribution

This tail-latency result is **not** evidence that Rebound caused the user's previous complete freeze.

The previous freeze remains F0 / UNATTRIBUTED. A 10–20 ms update spike is a performance-tail observation, not a full-freeze reproduction.
