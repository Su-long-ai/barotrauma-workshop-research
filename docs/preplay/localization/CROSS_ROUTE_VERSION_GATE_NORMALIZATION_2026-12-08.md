# Cross-route localization version-gate normalization — 2026-12-08

This import uses only global G0-G8 evidence already accepted into `GLOBAL_MOD_REGISTRY.csv` and `HOSTILE_WORLD_EVIDENCE_IMPORT_2026-12-08.md`. No hostile/world behavior is re-tested here.

## AVP-Predators — 2542258497

Current global facts already establish:

- G0 package = PASS_EXACT;
- G1 load = PASS_PROFILE;
- G2 real round = PASS_EXACT;
- G3 authored Predator content = PASS_EXACT;
- two Predator hunt rounds plus `predpirate1` hostile-sub/pressure evidence;
- target game line = Barotrauma 1.15.34.1.

Therefore the old manifest header remains useful static metadata (`VersionState=LEGACY_HEADER_RUNTIME_GATE`) but is no longer a localization/version compatibility blocker. `LocalizationCompatibilityGate` becomes `CLOSED_RUNTIME_PROVEN`.

G4/G5/G6/G7/G8/client remain exactly as before.

## Anomalous Artefacts — 3169653196

Current global facts already establish:

- G0 package = PASS_EXACT;
- G1/G2 = PASS_PROFILE on current 1.15.34.1;
- G3 content = PASS_EXACT;
- G5 campaign persistence = PASS_PROFILE;
- current 1.15.34.1 campaign/round regression is green.

Thus its legacy header no longer blocks localization/version compatibility. Keep the static legacy header in `VersionState`, set `LocalizationCompatibilityGate=CLOSED_RUNTIME_PROVEN`, and leave G4/G6/G7/G8/client open.

## Evil Fish That Kills You — 3637873201

This candidate is different. Current evidence proves the **namespaced compatibility copy** can load and run, but the raw package has a material `fishscale` collision. A narrow namespace patch is required.

Therefore the old generic `VERSION_RUNTIME_GATE` is replaced with the more precise `PATCH_REQUIRED_RUNTIME_GATE`; it is **not** promoted to `CLOSED_RUNTIME_PROVEN`.

All gameplay/campaign/transition/lifecycle/final/client gates remain unchanged.
