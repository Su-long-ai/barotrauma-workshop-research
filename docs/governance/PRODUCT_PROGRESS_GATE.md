# Product progress gate

B0 is now a **rollback baseline**, not the development finish line.

The project previously allowed long sequences of evidence migration, gate tooling, CI/inventory work and re-validation while the playable composition stayed unchanged. This gate makes that failure mode machine-visible and bounded.

## What counts as product progress

A PR is a product delta only when at least one canonical B1 candidate batch in `PRODUCT_TARGET.json` advances forward:

`SELECTED -> COMPOSED -> RUNTIME_PASS -> CLIENT_PASS -> READY`.

Adding another SELECTED idea does not count. Rewording evidence does not count. Closing an unchanged-B0 registry gate does not count.

Stage meaning:

- **SELECTED**: chosen for the next coherent product batch.
- **COMPOSED**: an exact candidate composition artifact exists and contains the intended batch.
- **RUNTIME_PASS**: that new composition has real runtime evidence, not just static review.
- **CLIENT_PASS**: required Windows graphical/client behavior for the new composition has passed.
- **READY**: the batch is ready to replace/extend the released composition under the normal G0-G8 rules.

## Maintenance budget

Pure maintenance is allowed because real blockers exist, but it is bounded.

- Maximum consecutive maintenance PRs: **2**.
- Each maintenance PR must decrement `maintenance_budget_remaining` by exactly one.
- A real product delta increments `product_revision` and resets the budget to 2.
- When the budget reaches zero, another maintenance-only PR fails CI until a product delta lands.

Examples that **do not** reset the budget:

- importing historical evidence;
- changing PENDING to PASS for the unchanged B0 without changing the next product;
- repository inventory / Actions history repair;
- governance/documentation-only cleanup;
- creating more validators or test harnesses without advancing a B1 batch.

This does not lower compatibility standards. Existing G0-G8 and ClientGate requirements still decide whether a new composition can become READY. The purpose of this gate is to stop compatibility work from replacing product work.

Machine check: `python scripts/validate_product_progress.py --base-ref <base> --head-ref <head>`.
