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

Those reports do **not** record the exact 3.5.6 root hash/version, while the exact 3.5.6 release source retained by B0 stores only the validated Text support and not the current root code tree. Therefore the old counts are useful scope evidence, but they are not promoted to current-3.5.6 facts.

A code translation layer would currently touch a broad AI/settings UI surface, not a narrow compatibility seam. That fails this route's “极窄代码兼容” threshold and would create a maintenance fork of shared AI infrastructure.

## Decision

- Keep `ChineseState=COMPOSED_CODE_UI_REVIEW`.
- Keep `LocalizationCompatibilityGate=CODE_UI_BLOCKER`.
- Keep graphical/client acceptance pending.
- Treat `QYZ Kubek CN Full 3.5.6` as the exact current **Text-only** closure.
- Do not copy or patch old 3.5.2/3.5.x code UI into 3.5.6 merely to reduce English strings.
- Do not infer current hard-coded-literal counts from the 2026-12-06 audit.

A future code-UI closure requires one of:
1. exact current 3.5.6+ source capture with fingerprint and a demonstrably narrow delta;
2. upstream native localization support (for example a later upstream localization release);
3. a behavior-neutral overlay whose current-source diff proves it does not fork AI logic and whose client UI acceptance passes.

Until then the blocker is explicit rather than silently hidden by the 309/309 Text result.
