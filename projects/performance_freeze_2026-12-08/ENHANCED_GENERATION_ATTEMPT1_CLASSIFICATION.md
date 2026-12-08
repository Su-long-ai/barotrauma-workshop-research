# Enhanced Loading Generation Equivalence Attempt 1 Classification

Run: GitHub Actions 47971811370.

Disposition: **HARNESS-NONDETERMINISTIC / NOT A MOD FAILURE**.

All four A-B-B-A arms were valid:
- server started;
- round started;
- generation fingerprint was produced;
- no hard compile/package/runtime error was recorded.

Stable generation evidence was identical across all four runs:
- all native `Level.EqualityCheckValues` markers;
- `EntityCountBeforeGenerate` and `EntityCountAfterGenerate`;
- level seed/type/difficulty/mirror state;
- cave/ruin/wreck/tunnel/extra-wall/POI counts;
- level-cell count and level-cell structural SHA256;
- structure/hull/gap/waypoint counts;
- submarine count and submarine structural SHA256.

The failed repeatability gate came from live post-round-start entity observations:
- CONTROL #1 and #2 had different `item_count` / `mapentity_count`;
- ENHANCED #1 and #2 also differed;
- `mapentities_sha256` therefore differed in both arms;
- the native generation endpoint count stayed identical.

Because the CONTROL arm itself is not repeatable for those live entity snapshots, they cannot be used as generation-semantic equality gates in the current FULL content stack. Runtime mods can add ordinary items after `RoundStarted`.

The corrected gate retains those live entity snapshots as observations but compares only stable generation invariants. A second A-B-B-A run is the authority for promotion.

This document deliberately does not claim Enhanced Loading semantic equivalence yet; it only classifies why attempt 1 is not evidence against it.
