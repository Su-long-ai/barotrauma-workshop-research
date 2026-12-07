# Performance Benchmark Validity Gate V1

Target: Barotrauma 1.15.34.1.

A benchmark is not accepted as performance evidence merely because it ran for a fixed wall-clock duration. The workload itself must remain equivalent and alive.

## Required validity checks

For every comparative runtime benchmark:

1. **Exact profile identity**
   - record Workshop IDs / local support packages;
   - record generated profile hash;
   - record game version / release revision.

2. **Feature-state identity**
   - distinguish package loaded from optimization actually installed;
   - capture guarded fallback/disabled states where the mod exposes them;
   - a fallback-heavy run is not compared as if all advertised features were active.

3. **Round/workload liveness**
   - prove the round starts;
   - fail if the round ends inside the measurement window;
   - periodically prove a Level remains loaded;
   - for destructive hostile pressure, protect the main submarine when sub destruction is not the measured variable.

4. **Pressure persistence**
   - actor/item/projectile counts must be matched at spawn;
   - if the workload can despawn/die naturally, either verify surviving pressure or choose a bounded window in which pressure is known stable;
   - samples after workload collapse are invalid, not “faster”.

5. **Console/driver validity**
   - Linux headless interactive tests use a real PTY;
   - answer ANSI cursor-position queries so the console input stream is not corrupted;
   - Windows redirected stdin is not accepted because Barotrauma explicitly ignores command input in redirected mode.

6. **Sampling**
   - separate warm-up from measurement;
   - store per-second raw samples, not only aggregates;
   - inspect time series for change points / idle collapse;
   - report mean plus a tail statistic (p95 or p99) and memory, not mean CPU alone.

7. **Repetition/order**
   - at least two runs per arm for promotion-quality comparisons;
   - interleave/reverse order where practical to reduce runner drift;
   - use the same seed, submarine, actor count and measurement duration.

8. **Failure semantics**
   - harness/control failure invalidates downstream mod conclusions;
   - CI must fail when the control is invalid;
   - a mod profile is blamed only after the control passes under the same harness.

## Invalidated provenance

The prior COMBAT vs Adaptive Europa 60-Crawler / 120-second result is retained for provenance but not accepted for promotion decisions.

Reason: raw samples show multiple runs collapsing from active CPU into near-idle values during the nominal measurement interval, while the harness did not verify round liveness or protect the main submarine. Aggregate ratios derived across active + idle intervals are confounded.

The corrected Adaptive / Adaptive+Rebound benchmark applies:
- real PTY;
- main-sub godmode;
- continuous console draining;
- Round-ended watchdog;
- periodic level-loaded watchdog;
- per-second raw samples;
- two repetitions per arm and symmetric ordering.

## Freeze attribution remains separate

Performance regression evidence and freeze causality are different questions.

A slow or high-p95 profile is not evidence that it caused the user's previous complete freeze. Freeze attribution still requires A/B/A reproduction or captured hang/deadlock/progress markers tied to a code path.
