# Research State — 2026-12-06

## Goal

Map the Barotrauma Steam Workshop ecosystem broadly and neutrally before applying any user-specific filters or building the final mod candidate pool.

## Current evidence

- Steam ready-to-use browse result count: 85,606.
- Steam collections browse result count: 75,422.
- Expanded browse sample: 5,626 unique entries, comprising 5,243 mod/item entries and 383 collections.
- Query plan: 30 official tags × 3 sort modes × 5 pages, 31 keyword searches × 2 sort modes × 3 pages, and collection pages across 3 sort modes × 5 pages = 651 browse queries.
- Collection graph: 15,032 membership records, 3,646 unique child IDs, 3,514 resolved child records and 132 unresolved.
- No preference filters have been applied: not language, not 1.13.5 compatibility, not single-player, not performance, not difficulty, not aesthetics, and not content preference.

See data/2026-12-06/ECOSYSTEM_OVERVIEW.md for the report and structured CSV files for evidence.

## Important distinctions

1. Workshop result counts are not unique mod counts; tags and keyword results overlap.
2. Sampled pages are stratified by ranking and recency, not a random sample.
3. Lifetime subscriptions, ratings and update dates are descriptive signals, not quality verdicts.
4. A collection is not an independent mod; its children must be resolved and deduplicated.
5. Workshop metadata alone does not prove current compatibility, dependency correctness, localization completeness or in-game behavior.

## Next research sequence

1. Validate all captured counts and reconcile tag/query totals against raw browse records.
2. Expand saturated categories beyond the first five pages using pagination and alternate search terms.
3. Build a deduplicated cross-category catalog with item type, tags, update date, adoption, rating/votes, collection frequency and source URL.
4. Cluster related mods by actual function/content, identifying frameworks, dependencies, patches, translations, forks, superseded projects and bundles.
5. Study representative large and influential mods from every major category using descriptions, changelogs and dependency relationships; do not download everything.
6. Produce a neutral ecosystem map and a separate quality/maintenance map.
7. Only after the neutral survey is stable, apply the user's later filters: Barotrauma 1.13.5 compatibility (including available historical versions), language/translation rule, functional deduplication, performance and gameplay preferences.

## Offline continuity

The repository is the durable source of truth. Cloud-side research can continue from this state without the Windows PC. Any task requiring the installed game, Steam client, local Workshop cache or local configuration must be deferred until the PC is online.
