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
| F0 observation | T.S.M Guanwai / 关外 | ON | yes | one persistent pure-black transition | not reached before termination | n/a | no new save at termination | REPRO_REQUIRED |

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

## Revised causal interpretation

The strict matrix materially weakens the earlier single-factor Shadow hypothesis:

1. Orca II + Shadow OFF: PASS.
2. Orca II + Shadow ON: PASS.
3. Guanwai + Shadow OFF: PASS.
4. Guanwai + Shadow ON: one black-screen observation, not yet repeated.

Therefore:
- Shadow alone is not sufficient.
- Guanwai alone is not sufficient.
- Guanwai is independently a much higher memory/load-pressure scenario.
- the remaining strongest hypothesis is a **Guanwai × Shadow / high-pressure render-transition interaction**, or a non-deterministic transition failure that happened under that combined pressure.
- the user's older complete-freeze incidents remain **UNATTRIBUTED**.

Promotion policy:
- Enhanced Loading and Rebound Guard retain their separate server/runtime evidence.
- Shadow Culling remains `HOLD / A-B_ONLY` for heavy-fleet/default-client promotion until a Guanwai+Shadow repeat (preferably A→B→A) determines reproducibility.

## Next client gates

1. AB4: repeat fresh Guanwai + Shadow ON.
2. If AB4 reproduces, capture repeated-transition evidence and keep Shadow out of heavy-fleet default.
3. If AB4 passes, classify F0 as non-deterministic and run another Guanwai+Shadow repetition before any promotion.
4. Then run the recommended QOL combined Windows-client profile, initially without Shadow so rendering risk does not contaminate UI/hotkey acceptance.
