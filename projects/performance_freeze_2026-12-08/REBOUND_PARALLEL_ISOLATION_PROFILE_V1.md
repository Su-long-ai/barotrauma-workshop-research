# Rebound Parallel Physics Isolation Profile V1

Purpose: if a future complete freeze/hang is reproducible, isolate only Rebound Guard's two parallel Farseer paths without disabling its unrelated network/event/index/cache optimizations.

Settings file:
`profiles/ReboundGuardSettings_PARALLEL_PHYSICS_OFF.txt`

Contents:
- `profile=optimized`
- `ParallelConstraintPreparation=false`
- `ParallelConstraintSolver=false`

Rebound Guard's settings loader accepts public static Settings fields as key=value overrides after applying the named profile, so these two overrides preserve the optimized profile and disable only the two targeted paths.

## A/B/A protocol

A — optimized defaults:
- no override file, or `profile=optimized`;
- record ReboundGuardReports and metrics CSV;
- reproduce the same save/submarine/seed/actor load.

B — parallel physics off:
- use the supplied two-line overrides above;
- verify the status report says both parallel settings are disabled;
- require all other expected Rebound installed/fallback states to match A;
- repeat the same reproduction attempt.

A2 — optimized defaults restored:
- restore the original settings;
- verify the two paths are enabled/installed again;
- repeat once more.

Causal promotion requires the symptom to follow A -> B -> A2 consistently or a captured stack to point directly at one of these paths.

## Why this is better than disabling Rebound entirely

Turning all of Rebound off simultaneously changes:
- entity-event indexing;
- position queue/index behavior;
- nearby item indexing;
- network serialization/cache paths;
- item/container fast paths;
- several physics fixes and caches.

That would create too many variables and could make a freeze disappear for reasons unrelated to the two parallel physics paths.

## Evidence to capture

During every arm:
- exact ReboundGuardSettings.txt;
- Rebound diagnostic log;
- metrics CSV;
- main-thread and worker stacks if a hang occurs;
- CPU usage during the hang;
- whether the server/client command or network loop still advances.

The previous complete freeze remains UNATTRIBUTED; this profile is a future diagnostic instrument, not an implied culprit assignment.
