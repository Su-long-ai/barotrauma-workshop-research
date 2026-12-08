# Client Lifecycle Probe V2

Diagnostic-only package for controlled Enhanced Loading / client lifecycle measurements. It is not part of MAIN/FULL and is not installed in any live profile.

## Data collected per phase

- Draw and Update frame-time p50/p95/p99/max;
- GameMain Draw/Update counters and FPS;
- GC latency mode, collection counts, total allocated bytes and managed heap;
- process working set, private bytes and thread count;
- ThreadPool thread count, pending work items, available workers and I/O threads;
- total and collectible AssemblyLoadContext counts;
- Enhanced Loading LoadOptimizer state, MemoryManager state and ParallelLoader cache counts when the package is present;
- exception hardening package presence;
- loading screen, level generation, client started and round-running state;
- exact Level.Generate duration, allocated bytes, pre-generation GC mode, final GC mode and exception type.

The probe adds no worker, task, lock or wait. It writes no periodic status file and does no periodic sorting. It also never stores Enhanced Loading Type/Assembly/MethodInfo references in static fields; optional state is resolved transiently at measurement boundaries so the probe does not itself root Enhanced Loading's collectible assembly context. Samples/events remain in memory until a phase boundary or explicit snapshot. The first Draw and Update sample after each flush is discarded to prevent file I/O from contaminating the next arm.

## Commands

Write lines to client_lifecycle_commands_v2.txt in the game working directory:

- phase control_a
- snapshot
- phase enhanced_a
- status

Use a distinct phase name on each clean client launch. Enhanced Loading and the exception-hardening package must be enabled/disabled by the selected research profile, not toggled by this probe. The probe itself is identical in every arm.

## Recommended A/B-B-A

1. Prepare a clean canonical client profile with this probe present in all arms.
2. Run CONTROL A with Enhanced Loading absent; load the same campaign/scene and capture a fixed window.
3. Restart into ENHANCED A with Enhanced Loading 2.2 plus verified exception cleanup hardening; repeat the same scenario.
4. Restart and repeat ENHANCED B.
5. Restart and repeat CONTROL B.
6. Compare only valid windows with identical game version, Workshop package set apart from the treatment packages, seed, submarine, camera path and player/crew population.
7. Confirm no active auto-campaign probe or other lifecycle contaminator is present.

The probe does not modify config_player.xml, Workshop settings, Enhanced Loading settings, Shadow Culling settings or campaign saves.
