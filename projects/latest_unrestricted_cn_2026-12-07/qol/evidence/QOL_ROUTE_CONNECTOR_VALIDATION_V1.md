# QOL route connector validation — current head

Validated branch head: `86d76548d1e30e7dfdf2419cbd72e2781a44fe2a`.

Because GitHub Actions produced startup-layer failures with **zero jobs created** after the prior successful runs, the current branch was re-read directly through the GitHub connector and validated structurally against the same route invariants.

Result: **PASS, 0 errors**.

Checked:
- 12 QOL test profiles;
- every profile preserves the accepted V4 baseline roots, except the intentional Fabricator Stock **alternative** profile which removes BetterFabricatorUI by design;
- LuaCs appears exactly once;
- original ConditionBars 3471496395 is absent from every active profile;
- fixed ConditionBars and its local CN support pair correctly;
- More Orders and its local CN support pair correctly;
- Medical Icons and its local CN support pair correctly;
- all current HOLD/default-major-profile IDs are excluded from active default profiles;
- first-pass progression profiles do not stack multiple XP/catch-up candidates;
- FSD alternative profile does not accidentally retain BetterFabricatorUI.

Localization closure re-read from the current branch:
- ConditionBars CN: **4/4** unique keys;
- More Orders CN: **32/32** unique keys;
- Medical Icons CN: **37/37** exact live keys, including the self-closing `medicalicons.ui.empty` key;
- Medical Icons placeholders `[count]`, `[value]`, `[error]` are present.

The recent Actions `startup_failure` runs are therefore recorded as CI-platform startup failures, not test failures. Earlier content-level QOL workflows remain successful, including package/decompile Waves 2–5 and the Medical Icons live-key capture.
