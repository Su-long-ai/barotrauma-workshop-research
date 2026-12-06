# Barotrauma Workshop Research

A bounded research workspace for building our own Barotrauma mod collection for the latest stable release.

## Root candidate universe

Independent/root gameplay mods come only from the union of two Steam Workshop leaderboards:

- Top Rated All Time — top 1000.
- Total Unique Subscribers — top 1000.
- Overlap: 512.
- Final root universe: **1,488 unique Workshop IDs**.

See `data/candidate_universe/DUAL_TOP1000_MERGED_1488.csv`.

The earlier 5,243-item ecosystem survey is background research only and cannot introduce new root mods.

## Support closure

The 1,488 limit applies to **mod bodies / root candidates**, not to support files.

An in-pool root may bring along pool-external:
- dependencies/frameworks;
- author-declared Required items;
- Chinese/localization packs;
- compatibility patches;
- current repair/fixed forks;
- directly linked support modules required for that root to work as intended.

These are support closure, not independent candidates.

See `data/candidate_universe/SUPPORT_CLOSURE_POLICY.md`.

## Scope

- Timebox: roughly one focused workday.
- Game target: latest stable Barotrauma, currently 1.15.34.1.
- No additional broad full-site candidate crawl.
- No mass download of the 1,488 root universe.
- No scheduler, dashboard or long-term automation project.

## Repository layout

- `data/candidate_universe/`: authoritative dual-board root set and support-closure policy.
- `data/candidate_refresh_2026-12-06/`: current latest-version screening, decisions and test configurations.
- `data/2026-12-06/`: archived broad ecosystem snapshot; background only.
- `RESEARCH_STATE.md`: current task and stop conditions.
- `CLOUD_RUNBOOK.md`: cloud/offline continuity notes.

This repository indexes public Workshop metadata and does not redistribute mod packages.
