# Rebound Parallel Physics Safety Audit V1

Target: Rebound Guard 0.4.17 behavior on Barotrauma 1.15.34.1.

This audit focuses on the two currently installed parallel-physics paths that are most relevant to complete-freeze/deadlock concerns.

## 1. Native constraint preparation

Source path: `ParallelConstraintPreparation.cs`.

Observed structure:
- replaces `ContactSolver.InitializeVelocityConstraints` only when the exact audited solver code/fingerprint matches;
- clones the native method into an explicit range runner rather than reimplementing its arithmetic;
- the range transformer accepts only a simple void/no-argument/no-exception-handler loop shape and rejects unexpected IL;
- it records the full transitive set of Farseer/XNA callees reached by that native loop;
- once per simulation step it checks every protected method for foreign Harmony patches;
- any foreign patch causes a serial/original fallback for that step;
- work uses synchronous `Parallel.For` with `TaskScheduler.Default`;
- maximum parallelism is bounded by the configured worker cap and half the logical CPU count;
- the source comment states the preparation reads shared velocities while each worker writes only its own contact constraint/point objects;
- no body integration, callback dispatch, or solver iteration is moved off the main thread.

Deadlock/hang assessment:
- no fire-and-forget Task, custom scheduler, semaphore, monitor, lock, Wait/WaitAll, or cross-worker barrier was found in this path;
- `Parallel.For` joins before the patched method returns, so workers cannot intentionally outlive the simulation call;
- an exception in a worker would propagate through the synchronous call rather than leave a detached task running;
- the principal residual risk is an unrecognized shared mutable dependency inside audited native/vector helpers, which is mitigated by closure fingerprints and foreign-patch fallback but still requires runtime stress.

## 2. Ordered parallel velocity solver

Source paths:
- `ConstraintSolverResearch.cs`
- `OrderedConstraintSchedule.cs`

Observed structure:
- installs only when the exact solver/range fingerprints match;
- before each use it refuses parallel execution if `SolveVelocityConstraints`, its range overload, or `Reset` has a foreign patch;
- maintains one schedule per solver through `ConditionalWeakTable`;
- rebuilds the schedule when constraint/body indices change;
- rejects invalid body indices;
- assigns each constraint to a dependency level based on the last level that touched either body;
- therefore constraints placed in the same level have disjoint body indices;
- levels execute sequentially in original dependency order;
- only constraints inside one dependency-disjoint level are parallelized;
- contiguous original-index segments are passed to the original range solver;
- each level uses a synchronous `Parallel.For` with `TaskScheduler.Default`;
- islands below configured count/width thresholds or on small-CPU systems use the original serial solver.

Deadlock/hang assessment:
- no explicit locks, waits, semaphores, custom task schedulers, background loops, or persistent worker tasks are present;
- each parallel batch is synchronously joined before the next dependency level begins;
- worker actions call only the original audited range solver on disjoint-body constraints;
- exceptions are not swallowed into a background task.

## 3. What this means for the previous complete freeze

These source properties reduce the plausibility of a classic self-created lock-cycle or orphaned-task deadlock in these two Rebound paths.

They do **not** prove Rebound cannot stall:
- the CLR thread pool could still suffer extreme starvation under an interacting workload;
- a foreign mod could alter behavior after the safety snapshot or through an unprotected side channel;
- a bug in the audited native arithmetic's hidden shared state could still surface only under specific physics graphs;
- driver/OS/render stalls are outside these server physics paths.

Therefore the previous full freeze remains F0 / UNATTRIBUTED.

If a future freeze occurs while Rebound is active, the highest-value capture for these paths is:
1. main-thread stack showing whether it is blocked inside `Parallel.For` / Farseer;
2. worker stacks and CPU usage;
3. Rebound report counters for parallel vs serial/fallback calls and last conflict;
4. A/B/A reproduction with the two parallel physics toggles disabled while keeping other Rebound features unchanged.

## 4. Current disposition

- keep both paths enabled in the MAIN candidate because exact 1.15.34.1 report evidence says they installed and the implementation is bounded/fail-closed;
- do not classify them as a known freeze cause;
- retain a dedicated diagnostic toggle profile that can disable only these two paths if a future hang needs isolation;
- FULL-stack runtime status remains more important than further static speculation because T.S.M and other final-stack mods can change foreign-patch decisions.
