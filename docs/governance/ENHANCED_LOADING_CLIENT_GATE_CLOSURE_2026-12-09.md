# Enhanced Loading ClientGate historical closure — 2026-12-09

No client session was repeated for this migration.

## Exact package identity

The accepted Windows snapshot `integration/cloud-continuation-2026-12-08:projects/latest_unrestricted_cn_2026-12-07/profiles/ACTIVE_WORKSHOP_SNAPSHOT_WINDOWS_V2.json` records Workshop `3623124595` Enhanced Loading:
- mod version: `2.2`
- game version: `1.15.34.1`
- filelist SHA-256: `583eb7410ca7637f5cd353dc4f9c0d48238fcab10053690f7b4ab755bc9424fa`
- code SHA-256: `0e84ca88c0549633fa281522dd48fa1e7edb4edf90a6566eb7017e773a04f813`

The current canonical B0 public payload lock records the same Enhanced Loading version and the same filelist SHA-256, and the current public-drift gate has independently returned MATCH for the locked public tree.

## Historical graphical-client acceptance

`NEUTRAL_V4_CLIENT_ACCEPTANCE_V1.json/.md` is Barotrauma 1.15.34.1 on Windows client with Enhanced Loading enabled. It proves:
- main menu and fresh campaign generation;
- playable GameScreen and movement;
- autosave;
- graceful exit;
- full-profile restart;
- save listing and save reload;
- playable GameScreen and movement again after reload;
- zero material runtime errors;
- smoke collector PASS.

The receipt explicitly records that Enhanced Loading 2.2 compiled/initialized and that its completed loading screen advanced normally once the synthetic mouse press matched Barotrauma's cross-frame input sampling.

Current exact-B0 performance evidence separately proves repeated lifecycle stability and no monotonic residue signal; this is supplementary and is not substituted for the graphical-client evidence above.

## Decision

Because the current B0 package is byte-identical at the recorded filelist level to the package present in the passing exact Windows client profile, migrate only `ClientGate=PASS_PROFILE` for Enhanced Loading. This does not close G6, does not infer behavior for other mods, and does not claim a new client run.
