# LuaCs policy + Let Me Craft dependency closure — 2026-12-08

The canonical-support machine gate exposed two dependency-governance gaps.

## QYZ LuaCs Policy Options CN 1.0.122

The canonical package already exists under
`docs/preplay/localization/support/QYZ_LuaCs_Policy_Options_CN_1.0.122`,
but no `PRIVATE_SUPPORT` row existed in `GLOBAL_MOD_REGISTRY.csv`.

Static package facts:

- gameversion 1.15.34.1;
- dependency: LuaCsForBarotrauma Workshop 2559634234, ordered below the support package;
- exactly three Simplified-Chinese policy-option labels: Disabled / Prompt / Enabled;
- pure Text package, no code or gameplay changes.

The package is therefore registered with G0 exact and static localization closure. G1/G2, graphical client visibility and G8 remain pending.

## Let Me Craft It! 中文补丁 — Workshop 3620327957

`QYZ Let Me Craft It CN Delta 1.3.1` declares this public Workshop patch as a required dependency, but the dependency node was absent from the global registry.

Existing localization closure identifies:

- title: Let Me Craft It! 中文补丁;
- activation: WITH_ROOT;
- modversion 1.0.0;
- declared gameversion 1.11.4.1;
- 44 non-empty Chinese keys;
- no missing visible keys;
- no placeholder mismatches;
- no direct hard dependency gaps.

QOL Wave6 current-composition evidence for Let Me Craft uses the public patch plus the two-key QYZ delta to reach 46/46 CN and a real Barotrauma 1.15.34.1 dedicated round. The public patch is therefore registered as a support Workshop node with G0 exact and G1/G2 profile-pass.

Its old manifest header remains `VersionState=LEGACY_HEADER_RUNTIME_GATE`, but the current-composition version concern is runtime-proven. Client rendering and exact final G8 remain pending.
