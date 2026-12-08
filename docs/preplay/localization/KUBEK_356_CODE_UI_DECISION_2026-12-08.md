# Kubek 3.5.6 code-UI closure decision — 2026-12-08

## Exact current facts

Current B0 root: Workshop **3822006749**, Advanced AI / Kubek.

The exact B0 support `QYZ Kubek CN Full 3.5.6` validates the Text XML surface against the 3.5.6 root:

- root modversion: 3.5.6
- root gameversion: 1.15.34.1
- expected root hash: `D511E8F2EEE01241D226458CC0FD4C6F`
- root Text keys: 309
- carried Text keys: 309
- missing: 0
- retired: 0
- placeholder errors: 0
- support contains no code
- Text was reusable unchanged from 3.5.5

This closes **Text XML drift only**.

## Why the code-UI blocker remains

The repository also contains older source-level UI audits:

- `KUBEK_HARDCODED_UI_AUDIT_V1.json`, generated 2026-12-06, reports 113 likely visible hard-coded lines.
- `KUBEK_CURRENT_OVERLAY_BUILD_V1.json`, generated 2026-12-06, found 261 portable translations but still 103 remaining visible candidates.
- The stored UI context shows broad client configuration/menu ownership in `Lua/SBAI/Client/configGui.lua`, including page titles, long tips, section titles and dynamic hints.

Those older reports were initially only scope evidence. On 2026-12-09 the current Workshop 3822006749 root was re-downloaded and fingerprinted exactly without storing raw third-party source strings:

- current root modversion: **3.5.6**
- current root gameversion: **1.15.34.1**
- current filelist SHA-256: `b0572ae9f0641f5582d6d24243aa98faa97c72769524b50132d1e01fc9271473`
- current code files: **171**
- current `Lua/SBAI/Client/configGui.lua`: 129067 bytes, SHA-256 `635c6973425473cfbfb66fd8c7265a052e82a12b327842286e2ca0c8df5b3bc6`
- heuristic likely hard-coded UI lines: **213**
- unique literal fingerprints: **221**
- scope split: **87 client / 96 shared / 30 server**
- largest current concentrations: `configGui.lua` 50 lines, `guide.lua` 26, `KAIOOreRun.cs` 21, `ProsthFit.lua` 19
- exact evidence: `docs/preplay/localization/KUBEK_356_CODE_UI_FINGERPRINT_2026-12-09.json`, Actions **48138857766**, artifact **16202258867**

The exact current result confirms the code-UI surface is still broad and crosses client Lua, shared C# and server-side modules. It is therefore **not** analogous to the narrow Crew Health literal seam. A generic string-replacement shim would be incomplete and brittle; a broad source overlay would become a maintenance fork of AI infrastructure.

## Decision

- Keep `ChineseState=COMPOSED_CODE_UI_REVIEW`.
- Keep `LocalizationCompatibilityGate=CODE_UI_BLOCKER`.
- Keep graphical/client acceptance pending.
- Treat `QYZ Kubek CN Full 3.5.6` as the exact current **Text-only** closure.
- Do not copy or patch old 3.5.2/3.5.x code UI into 3.5.6 merely to reduce English strings.
- The current 3.5.6 code-UI fingerprint is now exact; retain `CODE_UI_BLOCKER` because the measured current surface is broad, not because the old audit was assumed current.

A future code-UI closure requires one of:
1. a future current 3.5.6+ or successor source where the exact fingerprint demonstrates a materially narrower localization seam;
2. upstream native localization support (for example a later upstream localization release);
3. a behavior-neutral overlay whose current-source diff proves it does not fork AI logic and whose client UI acceptance passes.

Until then the blocker is explicit rather than silently hidden by the 309/309 Text result.
