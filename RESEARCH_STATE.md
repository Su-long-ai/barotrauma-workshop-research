# Research State — 2026-12-06

## Active candidate scope

Use only the merged dual-leaderboard universe:
- Top Rated All Time top 1000: 1000 unique IDs.
- Total Unique Subscribers top 1000: 1000 unique IDs.
- Board overlap: 512 IDs.
- Union: 1488 unique Workshop IDs.

Authoritative source: data/candidate_universe/DUAL_TOP1000_MERGED_1488.csv.

The archived 5,243-item ecosystem survey is background material only and must not introduce candidates.

## Project target

- Latest stable Barotrauma public release. The public branch moved to build 27058199 on 2026-12-02, with the Home & Harbor release and companion update era.
- Build and maintain our own curated collection.
- Keep the active research bounded to roughly one focused workday.

## Current completed work

A live Steam metadata refresh completed for all 1,488 candidate IDs.

Corrected rough classification:
- 1,012 content/QOL/mechanics candidates.
- 305 primarily submarine candidates.
- 98 explicit deprecated/outdated/unmaintained/legacy candidates: DROP_OBVIOUS.
- 73 support items total: 45 patches, 24 translations/localizations, 4 frameworks/libraries.

Workload staging:
- 494 REVIEW_NOW.
- 823 HOLD_SECONDARY.
- 73 SUPPORT_SEPARATE.
- 98 DROP_OBVIOUS.

Within REVIEW_NOW:
- 30 SHORTLIST_STRONG: strong current-version maintenance evidence plus Chinese/low-text evidence.
- 74 SHORTLIST_REVIEW: good evidence, one more compatibility/language check needed.
- 390 HOLD_NEEDS_EVIDENCE.

Current overlap analysis:
- 14 cautious overlap/family groups.
- 45 group memberships covering 39 unique shortlist items.
- Important groups include large world/content systems, Baroverhaul variants, EK Remastered suite, arsenal overlap, performance layer, visual/theme families, vessel families, and T.S.M/Tidebreaker related items.

Authoritative refreshed files are documented in data/candidate_refresh_2026-12-06/README.md.

## Important corrections already made

- Steam GetPublishedFileDetails returns the Workshop description in the field named description, not file_description. The current V3/V2 pipeline uses the correct field.
- A Language tag alone no longer causes a full content mod to be misclassified as a translation item.
- Chinese translation mapping now requires an explicit Chinese translation-style source title plus title-family matching; arbitrary Workshop references are not treated as Chinese patches.
- Steam item pages started returning HTTP 429 during bulk page access, so the current pass avoids brute-force page scraping. Page-level verification is reserved for the final small shortlist.

## Next tasks

1. Review the 30 SHORTLIST_STRONG items for obvious functional duplicates and incompatible large-overhaul combinations.
2. Review the 74 SHORTLIST_REVIEW items, prioritizing performance/QOL and major content systems.
3. For text-heavy candidates with no Chinese evidence, verify visible-text burden only when they otherwise look valuable.
4. For stale but high-value candidates, inspect current compatibility evidence individually instead of dropping by age alone.
5. Resolve only the overlap groups that actually require a choice; do not over-audit independent mods.
6. Produce the first practical main shortlist plus optional/alternate groups.

## Stop conditions

- Do not expand beyond the 1,488 IDs.
- Do not resume the 5,243-item ecosystem crawl.
- Do not download every mod.
- Do not build new scraping infrastructure unless required for the 1,488 IDs.
- Do not turn this into a multi-day or long-running project.

## Offline continuity

Cloud research can continue from GitHub and public Workshop metadata while the Windows PC is offline. Local installation, in-game compatibility and performance testing wait until the PC is online.
