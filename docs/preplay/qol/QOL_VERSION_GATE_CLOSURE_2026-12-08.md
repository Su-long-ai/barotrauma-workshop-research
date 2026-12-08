# QOL version-runtime gate closure — 2026-12-08

This batch closes two stale **localization/version compatibility** gates using already-existing current-package runtime evidence. It does not promote either gameplay candidate and does not infer untested behavior.

## Let Me Craft It — Workshop 3586526700

Static closure:
- root 1.3.1 declares Barotrauma 1.13.4.0;
- current Workshop CN patch covers 44/46 visible keys;
- `QYZ Let Me Craft It CN Delta 1.3.1` supplies the two Safety Harness keys;
- composed visible text is therefore 46/46.

Runtime reuse:
- GitHub Actions **47974418989** downloaded the current Workshop package/dependency closure;
- profile `QYZ_TEST_LET_ME_CRAFT_IT_QOL_V1` started Barotrauma 1.15.34.1 Dedicated Server;
- a real `Round started` was required and passed;
- compile/package errors = 0; start rejections = 0.

Decision: `LocalizationCompatibilityGate=VERSION_RUNTIME_GATE` is superseded by
`CLOSED_RUNTIME_PROVEN`. The old manifest version remains recorded as
`VersionState=LEGACY_HEADER_RUNTIME_GATE` because it is still an accurate static property.

Not closed: blueprint acquisition/use, five vanilla blueprint-override semantics, campaign save/reload, client rendering, repeated lifecycle, final composition.

## Simple Scannable Plants — Workshop 3701257910

Static closure:
- current route audit identifies version 1.1 with declared gameversion 1.12.7.0;
- exactly two files;
- no Lua, DLL or Override;
- no player-visible text;
- only additive RandomEvents that tag wild plants as ore and remove the tag after detachment.

Runtime reuse:
- GitHub Actions **47978170337** downloaded the current payload and passed the dedicated-server true-round gate on Barotrauma 1.15.34.1;
- the candidate also participates in the recommended QOL staging line, whose full current dependency closure, server startup and true `Round started` passed in **47978560576**.

Decision: the legacy manifest header no longer blocks version/localization compatibility.
Set `LocalizationCompatibilityGate=CLOSED_RUNTIME_PROVEN` and import G0/G1/G2.
Keep `VersionState=LEGACY_HEADER_RUNTIME_GATE` as historical/static metadata.

Not closed: actual scanner visibility, detach-tag cleanup, repeated lifecycle and exact final composition.

## Scope rule

`CLOSED_RUNTIME_PROVEN` here means only that the localization/version compatibility concern is closed for the current tested package on Barotrauma 1.15.34.1. It is not a substitute for G3/G4/G5/G7/G8.
