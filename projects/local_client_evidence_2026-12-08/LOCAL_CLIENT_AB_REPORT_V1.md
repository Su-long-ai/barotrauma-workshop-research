# Local client A/B evidence — 2026-12-08

Machine target: Barotrauma 1.15.34.1, Windows client, Simplified Chinese.
Scope: local client-only evidence after explicit authorization to test.

## Safety / provenance

- Pre-test config backup:
  - `config_player.before_LOCAL_FINAL_GATE_20261208_1030.xml`
  - SHA256 `4B1053E8999B69614CF24EE2474B4F24535D2309DB327D6077BA49824F166D0D`
- Test-only `__V10_PROBE_SKIPGATE__` is absent from the A/B profiles.
- No Steam collection upload/change was performed.
- Active Workshop LuaCs 2559634234 was initially `CsRunPolicy=Prompt`, `IsCsEnabledForSession=false`.
- LuaCs settings were backed up before enabling C# for this test session:
  - pre-change SHA256 `93613484DE7EA0C6A4DE7752FCD786C913153375E505202A941E2D4C771483D5`
  - enabled-session SHA256 `0310348F2A51E75E73C05B792C8B06EFD1820B88885947148E7832B4B50E5525`

## Controlled matrix

| Case | Vessel | Shadow Culling | Fresh campaign | Loading transition | GameScreen | Movement | Save | Result |
|---|---|---:|---:|---|---|---|---|---|
| AB1 | Orca II / 逆戟鲸级II型 | OFF | yes | normal multi-stage art | reached | PASS | PASS | PASS |
| AB2 | Orca II / 逆戟鲸级II型 | ON | yes | normal multi-stage art | reached | observed stable | PASS | PASS |
| AB3 | T.S.M Guanwai / 关外 | OFF | yes | normal multi-stage art | reached | PASS | PASS | PASS |
| F0 observation | T.S.M Guanwai / 关外 | ON | yes | one persistent pure-black transition | not reached before termination | n/a | no new save at termination | SINGLE_OBSERVATION |\n| AB4 repeat | T.S.M Guanwai / 关外 | ON | yes | normal multi-stage art | reached | PASS | PASS | PASS |

### AB1 — fresh Orca II, Shadow OFF
Profile:
- `config_player.AB1_NO_SHADOW_20261208.xml`
- SHA256 `96DB7BAE0406ADD6C601338F59D5B390F505AC47AD96EED8EF4AE8AE0A0FACCB`

Evidence:
- fresh campaign created;
- all observed loading screens rendered normally;
- reached actual submarine GameScreen;
- HUD / crew AI / chat updated;
- D-key movement continued scene updates;
- process responsive;
- save created.

Preserved save:
- `AB1_ORCA2_SAVE.save`
- size 87,432 bytes
- SHA256 `679B711A347DAE5AF6CEC2442337992C8D62E6E8949E5EB61FEC7FD3F2DA6691`

### AB2 — fresh Orca II, Shadow ON
Profile:
- `config_player.AB2_SHADOW_ON_20261208.xml`
- SHA256 `E6D52BBB6D1AD7A536629F693C4117952C398A3301FFCA4AA5845D743CAE56A0`

Exact vessel was selected as `逆戟鲸级II型`.

Evidence:
- fresh-campaign generation produced a transient `Responding=false` peak at roughly 4.8 GiB private memory, then recovered without intervention;
- first, second, third and later transition screens rendered normally;
- no persistent black screen;
- reached real Orca II GameScreen;
- process responsive after entry;
- observed post-entry sample about 3.7 GiB working set / 5.1 GiB private memory;
- save created.

Preserved save:
- `AB2_FRESH_ORCA2_SHADOW_ON.save`
- size 86,935 bytes
- SHA256 `510DFB3D253957F6524F5F19FF06909A11F847480C54A27257856D055D1ECBDB`

This proves Shadow Culling is **not an unconditional fresh-campaign black-screen trigger**.

### AB3 — fresh Guanwai, Shadow OFF
Profile:
- `config_player.AB3_GUANWAI_NO_SHADOW_20261208.xml`
- SHA256 `96DB7BAE0406ADD6C601338F59D5B390F505AC47AD96EED8EF4AE8AE0A0FACCB`

Exact vessel was selected by Unicode filter `关外`, yielding the single T.S.M heavy fire support vessel.

Evidence:
- fresh-campaign generation was substantially heavier than Orca II even without Shadow;
- early sample: `Responding=false`, working set about 5.75 GiB, private memory about 6.85 GiB, 112 threads, 1657 handles;
- it recovered without intervention;
- the transition that had previously rendered pure black with Guanwai+Shadow instead rendered normal loading art;
- subsequent loading screens also rendered normally;
- reached real Guanwai GameScreen;
- D-key movement left process responsive and scene/AI continued updating;
- post-movement sample: working set about 4.24 GiB, private memory about 5.37 GiB, 79 threads, 1284 handles;
- save created.

Preserved save:
- `AB3_FRESH_GUANWAI_NO_SHADOW.save`
- size 180,734 bytes
- SHA256 `0819541606DD2DC1FB380180CE4F1CD354C3EEFFE459834D111750662C8E0899`

This proves the large generation peak / temporary Not Responding is **not caused by Shadow Culling**. Guanwai itself is a materially heavier client-load scenario.

### F0 — earlier fresh Guanwai, Shadow ON observation
Observed once:
- campaign generation had a transient high-memory / non-responsive phase and recovered;
- after a loading-screen continue transition, rendering became persistent pure black for >2 minutes;
- Barotrauma remained `Responding=true` and CPU/GPU-active;
- minimize/restore, Escape and click did not recover rendering;
- no new save had been written when that run was terminated.

This was a render/loading-transition symptom, not a proven process deadlock.

### AB4 — repeated fresh Guanwai, Shadow ON
Profile:
- same Shadow-ON package set as AB2
- config SHA256 `E6D52BBB6D1AD7A536629F693C4117952C398A3301FFCA4AA5845D743CAE56A0`

Evidence:
- exact Guanwai selected again by Unicode filter;
- fresh campaign generated successfully;
- every observed loading transition rendered normally;
- the prior persistent pure-black transition did **not** reproduce;
- reached real Guanwai GameScreen;
- D-key movement left the process responsive and scene/AI continued updating;
- post-entry sample: working set about 3.72 GiB, private memory about 5.76 GiB;
- save created.

Preserved save:
- `AB4_REPEAT_GUANWAI_SHADOW_ON.save`
- size 182,127 bytes
- SHA256 `D6203ADDC47DCDFCA90644FD428561745376869E45B2C9DA1A7B6809EB5EC288`

This repeat materially lowers confidence in a deterministic Guanwai × Shadow failure.

## Revised causal interpretation

The strict matrix materially weakens the earlier single-factor Shadow hypothesis:

1. Orca II + Shadow OFF: PASS.
2. Orca II + Shadow ON: PASS.
3. Guanwai + Shadow OFF: PASS.
4. Guanwai + Shadow ON repeat: PASS.
5. A separate earlier Guanwai + Shadow run produced one persistent pure-black transition that has not reproduced.

Therefore:
- Shadow alone is not sufficient.
- Guanwai alone is not sufficient.
- Guanwai × Shadow is **not deterministically failing** under the current reproduction protocol.
- Guanwai is independently a much higher memory/load-pressure scenario.
- the most defensible classification of F0 is now **single non-reproduced client render/loading-transition failure under high pressure**.
- the user's older complete-freeze incidents remain **UNATTRIBUTED**.

Promotion policy:
- Enhanced Loading and Rebound Guard retain their separate server/runtime evidence.
- Shadow Culling is no longer treated as a proven incompatibility. It remains `CLIENT_CAUTION / A-B_MONITOR` until additional heavy-fleet repetitions and frame-time/disposal measurements are available.

## Next client gates

1. Run the recommended QOL combined Windows-client profile, initially without Shadow so UI/hotkey acceptance is isolated from render variance.
2. Keep one additional heavy-fleet Shadow repetition in the later performance/FPS phase rather than blocking QOL.
3. Measure client frame-time/load-time and repeated load/unload disposal before final Shadow default promotion.
