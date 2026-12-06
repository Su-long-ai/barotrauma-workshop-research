# Candidate Refresh — 2026-12-06

This directory is the current authoritative analysis of the fixed 1,488-item dual-leaderboard candidate universe.

## Input

- Top Rated All Time top 1000.
- Total Unique Subscribers top 1000.
- 512 IDs overlap.
- 1,488 unique Workshop IDs after union.

All 1,488 IDs returned live Steam published-file metadata during this refresh.

## Authoritative pipeline

1. `STEAM_DETAILS_1488.json` — live Steam metadata snapshot, including descriptions.
2. `STAGED_1488_V3.csv` — corrected rough classification using the real Steam `description` field.
3. `REVIEW_NOW_GATES_V2.csv` — current 494-item high-evidence queue with separate Chinese-usability and latest-version evidence gates.
4. `SHORTLIST_STRONG_V2.csv` — 30 candidates with strong current-version evidence and Chinese/low-text evidence.
5. `SHORTLIST_REVIEW_V2.csv` — 74 candidates with good evidence but requiring one more compatibility/language check.
6. `HOLD_NEEDS_EVIDENCE_V2.csv` — 390 high-evidence candidates held for missing compatibility or language evidence.
7. `OVERLAP_GROUPS_104.csv` — 14 cautious family/overlap groups across the 104 current shortlist candidates.
8. `CANDIDATE_REFERENCE_GRAPH.csv` — Workshop-ID references extracted from candidate descriptions. These are references, not automatically dependencies.
9. `CHINESE_TRANSLATION_MAP.csv` — conservative title-matched Chinese translation relations.
10. `TITLE_FAMILIES_FOR_DEDUP.csv` — exact normalized-title families for quick replacement review.

## Current counts

Rough classification:
- 1,012 content/QOL/mechanics candidates.
- 305 primarily submarine candidates.
- 98 explicitly deprecated/outdated/unmaintained/legacy candidates: dropped.
- 45 patch/support items.
- 24 translation/localization items.
- 4 framework/library items.

Stage classification:
- 494 REVIEW_NOW.
- 823 HOLD_SECONDARY.
- 73 SUPPORT_SEPARATE.
- 98 DROP_OBVIOUS.

Within REVIEW_NOW:
- 30 SHORTLIST_STRONG.
- 74 SHORTLIST_REVIEW.
- 390 HOLD_NEEDS_EVIDENCE.

The 30/74 split is not the final install list. It is a workload-control layer for the one-day research pass.

## Evidence cautions

- An update after 2026-12-02 is strong evidence of current maintenance, but not proof of full compatibility.
- An older update is not proof of incompatibility.
- A Chinese Workshop description or linked Chinese patch is evidence for language usability, but final visible-text checks remain necessary for text-heavy mods.
- Submarine and visual/audio categories are treated as low-text-likely only provisionally.
- Workshop reference links can represent dependencies, compatibility notes, credits, or related mods; do not treat every link as a dependency.
