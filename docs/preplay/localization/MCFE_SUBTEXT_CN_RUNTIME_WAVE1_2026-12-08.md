# MCFE subtext CN controlled runtime — wave 1

Workflow run **48115470955** tested `QYZ MCFE Subtext CN Runtime 1.0` with the current Workshop roots **3696204435** (MCFE) and **2559634234** (LuaCsForBarotrauma) on Barotrauma **1.15.34.1 Windows Dedicated Server**.

## Proven G1/G2 profile

Controlled submarine `R-30_Mongolian`:

- real round started: **1**
- MCFE loaded: **true**
- LuaCs loaded: **true**
- support autorun marker: **true**
- cumulative exact ItemLabel patches: **8**
- final target residual: **0**
- severe errors: **0**
- selected submarine command accepted
- result: **PASS**

Artifact:
- ID **16193766022**
- SHA-256 `aceac7926b0bdf4c90bfb4072fc94f759af7a15a637bef6ca2a7d6462756af52`

This is sufficient for support-package G1/G2 = `PASS_PROFILE`. It does not close breadth/lifecycle/G8/client visibility.

## Hardening findings from the same matrix

`Black_Jackson_Revenge`:
- root/LuaCs loaded and one real round started;
- selected submarine accepted;
- no severe errors;
- support autorun marker did **not** appear in that single runner;
- artifact ID **16192891828**, SHA-256 `5f8093ade65733ac76541cf97e5782e5af1fb15c04cd7d8f70e86d2c47386661`.

This is tracked as a repeatability/G7 question, not evidence that the exact mapping is wrong.

`Coalition_LargeMongolian`:
- support autorun loaded and one real round started;
- no severe errors;
- server remained on `Azimuth` after the requested sub command, so zero patches are **not** a valid translation failure;
- artifact ID **16193167491**, SHA-256 `e1a782ce175c62f83a5e8b6b61528f671caf152e9d24f8187c0394ea6cd48daf`.

The next controlled matrix replaces that invalid selection with `Large_Mongolian` and explicitly requires the final selected submarine to match the requested name.

## Gate interpretation

- G0: PASS_EXACT
- G1: PASS_PROFILE
- G2: PASS_PROFILE
- G7: PENDING (repeatability/breadth)
- G8: PENDING
- graphical visibility/translation quality: LOCAL_GATE / PENDING
- CircuitBox + submarine selection metadata: still separate SUB_TEXT_REVIEW surfaces
