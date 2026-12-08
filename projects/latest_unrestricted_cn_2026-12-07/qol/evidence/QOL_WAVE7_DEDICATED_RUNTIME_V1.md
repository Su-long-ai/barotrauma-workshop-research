# Wave7 dedicated runtime evidence V1

GitHub Actions run **47976237074** tested commit `ea966f7508a7fd1b22d75b33512abe5368106625` against the current Barotrauma 1.15.34.1 Dedicated Server and current Workshop payloads.

The workflow:
- downloaded the full current V4 Workshop union plus each Wave7 candidate;
- materialized current QYZ local support packages;
- started a campaign on Dugong;
- issued `start`;
- required a real `Round started` signal;
- rejected compile/package/start errors.

| Profile | Server started | Round started | Compile/package errors | Start rejections | Result |
|---|---:|---:|---:|---:|---|
| QYZ_TEST_PRESS_R_RELOAD_QOL_V1 | yes | yes | 0 | 0 | PASS |
| QYZ_TEST_AUTO_RECYCLE_LOOT_QOL_V1 | yes | yes | 0 | 0 | PASS |
| QYZ_TEST_DISPLAY_RUIN_MAP_QOL_V1 | yes | yes | 0 | 0 | PASS |

Artifact:
- name: `qol-wave7-runtime`
- ID: `16130002717`
- SHA-256: `531a3683dbe644159fd166b886b0d4cc1b5f9a1572ebd2c0c86c323a2d41fc6b`

## Interpretation

This closes the current-package **Dedicated Server / package / compile / true round-start** gate for all three Wave7 profiles.

It does not close:
- **Press R to Reload**: real Windows-client input, representative Enhanced Armaments reload behavior, partial-magazine merge, launcher/multi-slot and dual-wield behavior.
- **AutoRecycleLoot**: actual monster-loot transfer, campaign economy effect, Kubek coexistence under real deaths, and a live Barotraumatic FractalPylon regression.
- **Display Ruin Map**: real handheld status monitor behavior, ruin-map visibility and any later exact `handheldstatusmonitor` owner collision.

No MAIN promotion is made solely from this server evidence.
