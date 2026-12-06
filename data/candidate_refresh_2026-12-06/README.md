# Candidate Refresh — 2026-12-06

Authoritative latest-version analysis of the fixed 1,488-item dual-leaderboard candidate universe.

## Corrected global staging

- 1,488/1,488 IDs returned Steam metadata.
- Content/QOL/mechanics: 1,023.
- Primarily submarines: 308.
- Explicit obsolete/outdated/unmaintained: 83.
- Patch/support: 45.
- Translation/localization: 25.
- Framework/library: 4.

Stage:
- REVIEW_NOW 499.
- HOLD_SECONDARY 832.
- SUPPORT_SEPARATE 74.
- DROP_OBVIOUS 83.

The obsolete classifier was corrected so ordinary content phrases such as “废弃哨站” and active product names such as “Combat Overhaul Legacy” are not mistaken for abandonment.

## Current authoritative files

- STEAM_DETAILS_1488.json — live metadata snapshot.
- STAGED_1488_V3.csv — corrected 1,488 staging.
- STAGED_1488_V3_PRE_OBSOLETE_FIX.csv — pre-fix provenance snapshot.
- MANUAL_DECISION_LEDGER_V1.csv — merged manual decisions, latest pass wins.
- FIRST_TEST_CONFIG_V1.csv / .md — 20-item phased baseline.
- SECOND_STAGE_TESTS_V1.csv — AI/QOL/performance/construction tests after baseline.
- MANUAL_DECISIONS_01..07.csv/.md — decision evidence.

Older REVIEW_NOW_GATES_V2 / practical V4 files are intermediate workload-control artifacts from before the final obsolete-classifier correction. They are useful for provenance, but the first-test configuration and manual ledger are now the operational outputs.

## Current boundary

The next step is in-game testing, not more Workshop expansion.
