# Shadow Culling Client Probe V2

This is a diagnostic-only local package. It is not part of MAIN/FULL and must not be installed into a live profile until the user explicitly chooses a test window.

## What it records

- actual per-frame Draw GameTime samples, summarized every five seconds as p50/p95/p99/max;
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
- `disable` — disables Shadow Culling in place and invokes its own `TryClearAll` cleanup
- `phase sc_b`
- `enable` — re-enables culling
- `phase sc_a2`
- `snapshot`
- `status`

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

This probe only instruments and toggles Shadow Culling. It does not edit config_player.xml or any saved campaign.
