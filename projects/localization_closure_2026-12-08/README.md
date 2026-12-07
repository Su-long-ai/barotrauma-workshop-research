# Barotrauma 1.15.34.1 localization / version / dependency closure

Branch: `localization/closure-2026-12-08`

This lane owns the cross-route closure gate for every candidate that survives into MAIN / OPTIONAL / EXPERIMENTAL.

The audit is intentionally stronger than Workshop-description language screening. It downloads the actual package and checks:

- Text XML language maps and key coverage
- missing visible English keys and placeholder drift
- likely player-visible literal XML attributes/nodes
- likely hard-coded Lua/C# UI strings
- filelist gameversion/modversion and override entries
- Steam Required Items edges and author load-order notes
- whether a gap is structurally pure-text patchable or needs code/runtime review

`scripts/audit_localization_closure.py` has two scopes:

- `priority`: current defaults, default-test modules, language support packages, watch items, and the high-value optional profile groups already under active route review
- `all`: every row in the current collection manifest plus anything listed in `EXTERNAL_TARGETS.csv`

Other route agents can be ingested without changing the scanner by appending their newly promoted Workshop IDs to `EXTERNAL_TARGETS.csv`.

Cloud results are written under `results/`. Pure-text patch candidates are separated from code-visible blockers so compatible support packages can be built without silently masking Lua/C# UI text.
