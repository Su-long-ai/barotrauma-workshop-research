# QOL recommended staging + Kubek 3.5.4 runtime V1

GitHub Actions **47983029005 — PASS**.

Tested commit: `2773b0101aaf0657781321d08415b6aae84b03db`.

The registered staging runtime gate was expanded to test both:
- `QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml`
- `QYZ_TEST_QOL_STAGING_KUBEK_V1.xml`

The union contained 26 Workshop roots. Seven local support packages were materialized for the Kubek variant, including the current `QYZ Kubek CN Full 3.5.4`.

## Results

| Variant | Server started | True round start | Compile/package errors | Start rejections | Result |
|---|---:|---:|---:|---:|---|
| QOL_STAGING_RECOMMENDED_V1 | yes | yes | 0 | 0 | PASS |
| QOL_STAGING_KUBEK_V1 | yes | yes | 0 | 0 | PASS |

Both profiles emitted `Round started.`.

Artifact:
- name: `qol-staging-runtime`
- ID: **16133139919**
- SHA-256: `0c0acde72638a522c2ec7472d72d7e3661ed7e7bfedf6029e80f6d715fe791d9`

## Kubek support drift closure

The QOL route previously carried an old test-profile reference to `QYZ Kubek CN Full 3.5.2`. The current integration root is Kubek **3.5.4 / Barotrauma 1.15.34.1**.

The QOL branch now reuses the current 3.5.4 support package:
- dependency root: Workshop 3822006749;
- Simplified-Chinese closure: **309/309 unique keys**;
- no code in the support package.

`scripts/validate_qol_route_v1.py` now rejects old 3.5.2 support names in active QOL profiles and requires exactly one 3.5.4 support binding whenever Kubek is present.

Static validation with that rule passed in Actions **47983060806**.

## Interpretation

This closes current package/dependency/server-start/round-start compatibility between the **recommended QOL staging stack and Kubek 3.5.4**.

It does **not** prove client behavior:
- More Orders + Kubek command semantics still need live client/bot behavior;
- QuickInventoryKeys, Remove GUI, Medical Icons, Press R and BetterHealthUI remain client-facing;
- Kubek performance/AI behavior is not inferred from a server-start pass;
- no live Kubek configuration was modified while the user's game was running.

The next promotion gate remains Windows client combined acceptance after the running game exits and the staging guard permits mutation.
