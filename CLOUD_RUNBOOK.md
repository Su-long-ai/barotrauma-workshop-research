# Cloud Runbook

The repository is the durable research workspace. The Windows PC is not required for repository-based analysis or research based on public Steam Workshop web/API data.

## Cloud-side research

Use the GitHub repository as the source of truth. At the start of a cloud-only research session, read README.md and RESEARCH_STATE.md, inspect the latest snapshot, and continue with the next unresolved task. Commit durable findings, structured datasets and an updated research state.

The portable scripts under scripts/ can be run in a cloud environment with Python 3.11+ and outbound HTTPS. They collect Workshop browse pages, resolve collection children and rebuild the overview. The scripts write to data/latest/ and do not require local Windows paths or Steam credentials.

## Work that still requires the Windows PC

- Launching Barotrauma and validating actual in-game behavior.
- Reading the local Steam Workshop cache or installed mod directories.
- Testing load order, dependencies and runtime performance in the installed 1.13.5 game.
- Changing the user's local subscription list or game configuration.

## Continuity

Update RESEARCH_STATE.md whenever a major research milestone or unresolved blocker changes. Keep the dated source snapshot immutable; write later refreshes under a new dated directory or data/latest/ and preserve provenance.
