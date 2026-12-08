# Shadow Culling Client Probe V2

This is a diagnostic-only local package. It is not part of MAIN/FULL and must not be installed into a live profile until the user explicitly chooses a test window.

## What it records

- actual per-frame Draw GameTime samples over each arm, summarized at phase boundaries/snapshots as p50/p95/p99/max;
- direct elapsed time around Shadow Culling's public static `PerformEntityCulling`;
- per-window culling call count and culling p50/p95/p99/max;
- game's Draw and Draw:ShadowCulling average counters;
- current culling-enabled state;
- surviving shadow, hull-candidate and entity-candidate counts where public/reflection-visible;
- screen and round state.

The culling method is timed with a lightweight Stopwatch timestamp pair. The probe does not add a worker, task, lock, wait, or background thread.

## Control commands

Write one or more lines to `shadowprobe_commands.txt` in the game working directory:

- `phase sc_a`
- wait at least 60 seconds for the enabled arm
- write both lines together: `disable` then `phase sc_b`
- wait at least 60 seconds for the disabled arm
- write both lines together: `enable` then `phase sc_a2`
- wait at least 60 seconds for the re-enabled arm
- `snapshot` or `status`

The probe flushes statistics only at phase changes/snapshots, not on a timer. This avoids periodic sort/file-write work inside the measured render loop. The first frame delta after each flush is discarded so the boundary file-write/toggle cannot contaminate the next arm. The `disable` command temporarily overrides Shadow Culling's `IsCullingAllowed` Harmony gate and invokes its own `TryClearAll` cleanup; `enable` removes only the probe override. The probe never writes Shadow Culling's persistent `CullingEnabled` BooleanSetting and restores the gate on Dispose.

The package stays loaded for all arms. Do not remove/re-add the Workshop package between A/B arms.

## Recommended test

1. Use a clean canonical client profile with no test automation probes.
2. Load a reproducible scene and keep camera/LOS/submarine/population unchanged.
3. Run SC-A for at least 60 seconds.
4. Disable culling in place; run SC-B for at least 60 seconds.
5. Re-enable; run SC-A2 for at least 60 seconds.
6. Repeat once on the largest intended player submarine / high-visible-entity scene.
7. Keep debug drawing/logging disabled during measurement.
8. Verify visible entities, characters and shadows at viewport edges after every arm.

This probe only instruments and toggles Shadow Culling. It does not edit `config_player.xml`, Shadow Culling's `ModConfig.xml`, or any saved campaign.
