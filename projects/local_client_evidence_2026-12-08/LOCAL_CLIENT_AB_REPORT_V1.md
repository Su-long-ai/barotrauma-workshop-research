# Local Windows client A/B evidence — 2026-12-08

This report records client-only evidence from the user's Windows Barotrauma 1.15.34.1 machine after explicit authorization to test locally. It is intentionally narrower than server/cloud evidence and should be read together with the performance, QOL and fleet route results.

## Reproducible local artifacts

- pre-test config backup SHA256: `4B1053E8999B69614CF24EE2474B4F24535D2309DB327D6077BA49824F166D0D`
- AB1 no-Shadow config SHA256: `96DB7BAE0406ADD6C601338F59D5B390F505AC47AD96EED8EF4AE8AE0A0FACCB`
- AB2 Shadow-on config SHA256: `E6D52BBB6D1AD7A536629F693C4117952C398A3301FFCA4AA5845D743CAE56A0`
- AB3 Guanwai/no-Shadow config SHA256: `96DB7BAE0406ADD6C601338F59D5B390F505AC47AD96EED8EF4AE8AE0A0FACCB`
- AB1 Orca II save SHA256: `679B711A347DAE5AF6CEC2442337992C8D62E6E8949E5EB61FEC7FD3F2DA6691`
- LuaCs pre-test SettingsShared backup SHA256: `93613484DE7EA0C6A4DE7752FCD786C913153375E505202A941E2D4C771483D5`
- LuaCs C#-enabled test settings SHA256: `0310348F2A51E75E73C05B792C8B06EFD1820B88885947148E7832B4B50E5525`

## LuaCs client gate correction

The active Workshop LuaCs package 2559634234 was found with `CsRunPolicy=Prompt` and `IsCsEnabledForSession=false`. This meant script-style C# client mods were not actually executing in the earlier local session. The file was backed up before explicitly enabling C# for the test session.

This matters for ConditionBars and any other script-style C# client acceptance claim: prior observations without the C# session enabled must not be treated as client proof.

## AB1 — Shadow Culling OFF

Shadow Culling 3621263586 was removed from the otherwise-current baseline.

Observed:
- new Orca II campaign created;
- multi-stage loading art rendered normally;
- reached real submarine GameScreen;
- HUD / crew AI / chat updated;
- keyboard movement updated the scene;
- process stayed responsive;
- save was written successfully.

This is a real Windows client new-campaign + GameScreen + movement + save PASS for the no-Shadow control.

## AB2 — Shadow Culling ON

Using the exact AB1 Orca II save:
- the save loaded successfully;
- GameScreen was reached;
- process remained responsive;
- scene rendering was visibly darker than the no-Shadow control, confirming Shadow Culling is active in the render path.

Loading an existing save did **not** reproduce the persistent black screen.

## Initial Shadow-ON fresh-campaign symptom

Fresh campaign with T.S.M Guanwai under the Shadow-on baseline:
- campaign creation had a transient `Responding=false` / roughly 5 GiB private-memory peak, then recovered without intervention;
- later, after a loading-screen continue transition, the client rendered persistent pure black for >2 minutes;
- process stayed `Responding=true` and continued CPU/GPU activity;
- minimize/restore, Escape and click input did not restore the image;
- no new save had been written at the point the test was terminated.

Interpretation:
- this is a client render/loading-transition failure symptom, not a proven process deadlock;
- it is **not** sufficient to attribute the user's older complete-freeze incidents to Shadow Culling;
- Shadow Culling is now a high-priority A/B suspect and should be `HOLD / A-B_ONLY` for default client promotion until the remaining causal tests close.

## AB3 — Guanwai + Shadow OFF

A dedicated Guanwai/no-Shadow profile is preserved. Its package set intentionally matches AB1; vessel/scenario selection is the differentiating variable.

Remaining strongest causal tests:
1. fresh Orca II with Shadow ON, following the same new-campaign transition as AB1;
2. Guanwai with Shadow OFF.

Until those close, Enhanced Loading and Rebound Guard retain their separate server/runtime evidence, while Shadow Culling's client promotion is held.
