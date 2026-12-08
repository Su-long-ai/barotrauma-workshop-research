# Wave8 dedicated runtime evidence V1

GitHub Actions run **47978170337** tested commit `fe23779bd4122b9f32da12b76598a5ab907e0f4b` against Barotrauma 1.15.34.1 Dedicated Server with the current Workshop payload.

Profile:
- `QYZ_TEST_SIMPLE_SCANNABLE_PLANTS_QOL_V1.xml`

Result:
- server started: **PASS**
- true `Round started`: **PASS**
- compile/package errors: **0**
- start rejections: **0**
- probe error: none

Artifact:
- `qol-wave8-runtime`
- ID `16130723560`
- SHA-256 `7f09ee00b9acfaa454ef0bf196dcf392a3d16de06b56d28304b7284fcf0a781b`

This closes the current-package Dedicated Server/package/compile/round-start gate for Simple Scannable Plants. Remaining acceptance is behavioral: confirm wild plants actually appear in the mineral scanner and the `ore` tag is removed after detachment without affecting unintended plant items.
