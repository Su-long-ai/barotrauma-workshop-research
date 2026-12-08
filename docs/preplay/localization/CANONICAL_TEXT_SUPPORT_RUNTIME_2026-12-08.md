# Canonical pure-Text support runtime — 2026-12-08

GitHub Actions run **48114357256** validates two canonical pure-Text support packages on Barotrauma 1.15.34.1 Windows Dedicated Server. The earlier run 48113582069 was a detector false-negative: it compared the support directory name to the content package display name. The detector was corrected in commit `ce0c20aa41c01e01b0638c5fb850235fc5b3ca81`.

## QYZ GunsmithFramework CN Delta 1.0.6

Root: Workshop **3827696145** GunsmithFramework.

Result:
- root loaded: true
- canonical support loaded: true
- real `Round started.`: 1
- severe content/Lua errors: 0
- result: **PASS**

Artifact:
- ID **16193086129**
- SHA-256 `06e5cf45628616de355b17462fcb3ccc443719bb79857ca66616cd7f1fb15217`

Gate interpretation:
- G0 PASS_EXACT (existing static canonical evidence)
- G1 PASS_PROFILE
- G2 PASS_PROFILE
- client rendering PENDING
- exact DDA/Gunsmith/final G8 composition PENDING

This does not replace the military route's DDA behavior/runtime gates.

## QYZ MCFE CN Delta 1.0

Root: Workshop **3696204435** More Content for Europa.

Result:
- root loaded: true
- canonical support loaded: true
- real `Round started.`: 1
- severe content/Lua errors: 0
- result: **PASS**

Artifact:
- ID **16193025676**
- SHA-256 `a8b260402c18239e6667b756a1bef1e39dbf6a7ddb858321c98dc59869e38e34`

Gate interpretation:
- G0 PASS_EXACT
- G1 PASS_PROFILE
- G2 PASS_PROFILE
- graphical client rendering PENDING
- direct MCFE .sub text remains outside this pure-Text package
- exact final G8 PENDING
