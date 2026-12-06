# Cloud Runbook

This repository supports one focused workday of Barotrauma Workshop research. It is not a long-running automation project.

## Working rule

Read README.md and RESEARCH_STATE.md first.

### Root mods

Use only:
- data/candidate_universe/DUAL_TOP1000_MERGED_1488.csv

for independent/root gameplay candidates.

The archived 5,243-item ecosystem survey may be consulted only for background context. It must not introduce new root mods.

### Support closure

A selected root may bring pool-external:
- hard dependencies/frameworks;
- author-declared Required items;
- localization/Chinese patches;
- compatibility patches;
- current fixed forks/hotfixes;
- directly linked support modules required for the root.

Support items do not become independent candidates. Record their root relationship and current-version evidence.

See:
- data/candidate_universe/SUPPORT_CLOSURE_POLICY.md

## Do not

- Add independent/root mods outside the 1,488 universe.
- Resume the broad 5,243-item candidate crawl.
- Treat every Recommended/Related mod as support closure.
- Pull in whole collections just because they contain one selected root.
- Download large batches of unrelated mods.
- Build schedulers, bots, dashboards or unattended workflows.
- Turn this into a multi-agent or multi-week project.

## Work that can continue without the Windows PC

- Refresh public Workshop metadata for the 1,488 roots.
- Follow direct dependency/translation/compatibility/fix links from selected roots.
- Compare pool-external support packages.
- Classify superseded fixes and stale translations.
- Commit root/support closure, load-order and test-plan results to GitHub.

## Work that still requires the Windows PC

- Launching Barotrauma and validating in-game behavior.
- Reading the local Steam Workshop cache or installed mod directories.
- Testing load order, dependencies and runtime performance in the latest stable game.
- Changing the local subscription list or game configuration.

## Continuity

Keep the 1,488 root universe fixed unless the user explicitly changes it. Support closure may extend beyond 1,488 only when directly anchored to an in-pool root.
