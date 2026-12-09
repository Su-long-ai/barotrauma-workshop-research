# Product direction and delivery gates

B0 is the frozen rollback baseline. There is exactly one active next product: `B1-candidate`. Research profiles and route MAIN lists are evidence producers, not separate products or release candidates.

The product direction is **Chinese-first, latest-supported-version, comprehensive but curated**. Candidate discovery is unrestricted; shipping is not. The canonical B1 is replacement-first and low-churn: prefer a small number of mature, high-coverage roots over accumulating many narrow mods or support layers.

## Canonical product topology

- `PRODUCT_TARGET.json` is the only B1 batch/stage authority.
- `PRODUCT_TARGET.final_candidate` is the only final B1 composition. Its `included_batches` must contain every target batch exactly once.
- `PRODUCT_EXECUTION_PLAN.json` assigns every batch to exactly one of at most six workstreams and records the next action, downstream consumer and exit condition.
- The only maintained Steam delivery target is the existing Private collection `3852311895`. A second optional collection is forbidden.
- B0 remains unchanged until the final B1 candidate is READY and the owner readback receipt is available.

## Product stages

Batch stages:

`SELECTED -> COMPOSED -> RUNTIME_PASS -> CLIENT_PASS -> READY`

Final product stages:

`NOT_COMPOSED -> COMPOSED -> RUNTIME_PASS -> CLIENT_PASS -> READY`

When exact package membership changes, an affected batch or B1_FINAL may deliberately reset from a higher stage back to `COMPOSED` through a machine-checked `revalidation_reset`. This is evidence invalidation, not a test failure: the previous receipts remain historical, but hash-bound runtime/client/G8 credit cannot transfer to the new composition.

A batch READY is not the same as B1 READY. B1 READY requires:
- every included batch READY;
- one exact final composition containing the B0 baseline and all declared batch/support additions, with B0 relative order preserved;
- final-composition runtime, Windows client and explicit G8 evidence bound to the exact final composition SHA-256;
- all required G0-G8 and ClientGate conditions satisfied.

Steam delivery is a separate state. `SYNCED` requires B1 READY plus an owner readback receipt containing the exact final composition SHA-256 and collection ID. A GitHub merge or a generated XML does not prove Steam delivery.

## Curation and maintenance budget

Revision 14 defines the current **soft operating budget**: **5 product batches, 30 Workshop packages, 17 local supports and 47 non-Vanilla packages** in B1_FINAL. These numbers expose complexity growth; they are not quality ceilings.

- Candidate/research pools may grow without limit outside the canonical product target.
- The canonical B1 is replacement-first by default. Net Workshop growth is allowed only with a fresh machine-checked `HIGH_VALUE_LARGE_MOD` exception.
- Exceeding any soft budget is allowed only while an active exception documents system coverage, uniqueness, maintenance delta, consolidation/replacement plan, review trigger, and at least five quality dimensions.
- A stale exception cannot authorize another growth step. Each new net Workshop increase must revise the exception for that specific candidate/change.
- Prefer deleting/merging support layers when an upstream mod or better Chinese package makes them unnecessary, but never remove high-value content merely to hit a number.
- Unrelated Workshop drift invalidates only evidence whose identity/scope changed. Do not rerun the whole stack by default.
- Changing the soft budgets or exception contract is a product-policy change, not ordinary maintenance. See [high-value large-mod curation](LARGE_MOD_CURATION.md).

## What counts as product progress

A PR is a product delta when a canonical B1 batch or `B1_FINAL` advances, declared batch contents change (registry IDs, support additions, inheritance or composition), or `PRODUCT_TARGET.selection_policy_revision` changes. Selection-policy revisions are explicitly product-facing because they change what B1 is allowed to ship; they increment `product_revision` even when the exact composition hash stays unchanged.

These do not count as B1 progress:
- adding SELECTED-only ideas;
- importing historical evidence without advancing a product batch;
- rewording evidence or changing registry import status only;
- inventory, Actions history, governance or documentation-only work;
- adding validators/harnesses without removing a current product blocker;
- repeating an unchanged exact-profile test.

A real product delta increments `product_revision` exactly once. A composition-changing revalidation reset is also a real product delta. A B0 gate closure is tracked separately and cannot weaken the B0 contract.

## Required PR contract

Every PR body must include exactly one line for each field:

```text
Product-Impact: <comma-separated batch IDs | B1_FINAL | B0_GATE | NONE>
Workstream: <ID from PRODUCT_EXECUTION_PLAN.json>
Next-Consumer: <specific downstream batch, final composition, gate or advisory consumer>
Outcome: <concrete deliverable>
Merge-Intent: <MERGE | HOLD>
```

The machine compares Product-Impact with the actual target/registry transition. It rejects mismatches, missing fields, unknown workstreams, workstreams that do not own the changed batches, vague consumers and empty outcomes. `Merge-Intent: MERGE` requires a non-draft PR and consumes the maintenance budget when no product delta exists. `Merge-Intent: HOLD` requires a GitHub draft PR; it can continue research without consuming the merge budget, but it cannot be merged as submitted.

PR templates are provided. Editing a PR body triggers the gate. A non-draft PR must have both its event base SHA and synthetic merge parent equal to the current `origin/main`; stale mergeable branches fail until updated. Draft HOLD research branches may remain stale because they cannot merge and do not consume the maintenance budget.

## Same-PR evidence rule

Advancing a stage must update the corresponding artifact in that PR:
- COMPOSED: exact composition XML;
- RUNTIME_PASS: at least one runtime receipt bound to that composition SHA-256;
- CLIENT_PASS: at least one Windows graphical/client receipt bound to that composition SHA-256;
- B1_FINAL READY: explicit final G8 receipt bound to the final composition SHA-256.

A historical receipt can be reused when its exact scope and hash match, but the PR must update the canonical reference/target and the evidence path must already exist in the checked-out tree. A different profile's PASS never transfers.

## Maintenance and execution limits

- Maximum consecutive maintenance-only merges: **2**. A real product delta resets the streak.
- No net growth in `.github/workflows/`; extend or reuse existing workflows.
- At most six active workstreams; each product batch has exactly one owner.
- Candidate pool = unrestricted, shipped target = replacement-first / low-churn.
- 5 batches / 30 Workshop / 17 local support / 47 non-Vanilla are soft budgets. Exceeding them or net-growing Workshop roots requires a fresh high-value large-mod exception.
- Every workstream must state a concrete next action, downstream consumer and exit condition.
- Inventory and governance failures must not block a playable release unless they are directly part of the product's required evidence.
- Do not create parallel product targets, optional Steam collections or route-local release identities.

## Machine enforcement

The existing Product Progress workflow runs unit tests, canonical target/execution-plan validation, replacement-first soft-budget/exception validation, PR contract validation, stage-transition checks, same-PR artifact checks, maintenance-budget checks and workflow-growth checks:

```bash
python -m unittest scripts/tests/test_product_progress_gate.py scripts/tests/test_workflow_growth_gate.py -v
python scripts/validate_product_progress.py --canonical-only
python scripts/validate_product_progress.py --base-ref <base> --head-ref <head> --pr-body "$PR_BODY" --pr-draft <true|false>
python scripts/validate_workflow_growth.py --base-ref <base> --head-ref <head>
```

No stage, release or Steam delivery claim is accepted solely from a route summary, branch name, PR title, server PASS or commit count.
