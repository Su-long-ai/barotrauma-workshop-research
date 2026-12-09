# High-value large-mod curation

The collection is Chinese-first, aligned to the latest supported game version, comprehensive, and low-churn. Candidate discovery is unrestricted. Package counts are **soft budgets**, not quality ceilings.

## What qualifies as an excellent large mod

A large mod is not accepted merely because it has many files or items. It should score strongly across several of these dimensions:

- **COVERAGE**: replaces or covers a whole product domain rather than one narrow feature.
- **DEPTH**: provides a gameplay loop, progression, missions/economy/crafting/world behavior, or equivalent system depth.
- **MATURITY**: current-version maintenance, stable releases, and a usable history rather than an abandoned snapshot.
- **CN_READINESS**: native Chinese or a mature/bounded localization path.
- **DEPENDENCY_SIMPLICITY**: limited, stable dependencies and no sprawling framework chain.
- **COMPATIBILITY**: avoids broad destructive overrides or uncontrolled overlap with current core systems.
- **PERFORMANCE**: content value is not bought with material frame-time/server-simulation instability.
- **MAINTENANCE**: low recurring private-patch burden and no expectation of frequent manual repairs.
- **UNIQUENESS**: materially changes the collection and is not just another copy of existing content.

The gate does not pretend to prove subjective quality automatically. It prevents silent growth and requires an explicit, reviewable case.

## Soft budgets

Revision 14 establishes the current operating budget:

- 5 product batches
- 30 Workshop packages
- 17 local/support packages
- 47 non-Vanilla packages

Going above a budget is allowed. It requires an active `HIGH_VALUE_LARGE_MOD` curation exception in `PRODUCT_TARGET.final_candidate.curation_exception`.

Net Workshop growth also requires a **fresh or revised** exception for that specific change, even if the final profile remains under the soft budget. A stale exception cannot authorize repeated accumulation.

## Required exception content

An active exception must identify the candidate and provide at least five quality dimensions plus concrete statements for:

- coverage gain;
- uniqueness / why current roots do not already provide the same value;
- maintenance delta;
- consolidation or replacement plan;
- review trigger.

The intended outcome can be one-for-one replacement, net reduction after consolidation, or a deliberately stable larger product when the added system value clearly outweighs its maintenance cost.

## Decision rule

Optimize **whole-product value per long-term maintenance cost**, not package count.

A +1 package change can be good if one large mature mod adds a major new gameplay domain. A -3 package change can still be bad if it removes valuable systems just to satisfy a number. The budget exists to expose complexity growth, not to veto high-value content.
