# QOL integration-runtime sync V1

Current integration evidence was re-read from `integration/cloud-continuation-2026-12-08` and `compat/global-adversarial-2026-12-08`, newer than the V4 authority baseline.

## Dedicated-server / true round-start evidence

The integration candidate runtime matrix has clean 1.15.34.1 server/round-start results for all three primary QOL experimental profiles:

| Variant | Evidence | Server | Round | Compile/package errors | Start rejections |
|---|---|---:|---:|---:|---:|
| QOL_CONDITIONBARS | integration current run, tested commit d059fc5549269790eb62651b7bd6408877b81283 | PASS | PASS | 0 | 0 |
| QOL_CREW_HEALTH | integration current run, tested commit d059fc5549269790eb62651b7bd6408877b81283 | PASS | PASS | 0 | 0 |
| QOL_COMBINED | integration current run, tested commit d059fc5549269790eb62651b7bd6408877b81283 | PASS | PASS | 0 | 0 |

An earlier compatibility matrix run at commit 36da1dcd1de1076d9ef24aa0cf41e985fd1fe82b independently reached the same result for all three variants.

## Interpretation

This closes the **server/package/round-start** gate for ConditionBars Fixed, Crew Health Display and the combined stress profile.

It does **not** close their remaining client-only gates:
- ConditionBars: interaction-label rendering, planter/fabricator regression, actual CN settings rendering.
- Crew Health: hard-coded-English DLL UI, HUD overlap, Alt+U behavior, frame/update cost.
- Combined: real client HUD overlap and performance.

Therefore no client-only candidate is promoted to MAIN from this evidence alone.

## Actions startup incident

After the previously successful Waves 2–5, several later QOL Actions runs ended as `startup_failure` with **zero jobs created**. The current branch was structurally revalidated through the GitHub connector with 0 route errors. Those zero-job incidents are treated as CI startup/platform failures, not content/test failures.

Wave6 successor work is being continued through the live Windows machine / existing SteamCMD path so route progress is not blocked by the Actions startup layer.
