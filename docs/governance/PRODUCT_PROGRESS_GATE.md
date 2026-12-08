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

Pure maintenance is allowed because real blockers exist, but it is bounded without serializing parallel agents on one mutable counter.

- Maximum consecutive maintenance PRs: **2**.
- The gate computes the consecutive maintenance-merge streak from main first-parent history; maintenance PRs do **not** edit a shared counter file.
- A real product delta increments `product_revision`; that merge becomes the new history anchor automatically.
- After two consecutive maintenance merges, another maintenance-only PR fails CI until a product delta lands.

Examples that **do not** reset the budget:

- importing historical evidence;
- changing PENDING to PASS for the unchanged B0 without changing the next product;
- repository inventory / Actions history repair;
- governance/documentation-only cleanup;
- creating more validators or test harnesses without advancing a B1 batch.

This does not lower compatibility standards. Existing G0-G8 and ClientGate requirements still decide whether a new composition can become READY. The purpose of this gate is to stop compatibility work from replacing product work.

Machine check: `python scripts/validate_product_progress.py --base-ref <base> --head-ref <head>`.


## Acceleration guards

The product gate also protects development speed itself:

- **No workflow sprawl after bootstrap.** The repository already carries a very large historical Actions surface. After this gate is installed, a PR may not increase the net number of files under `.github/workflows/`; reuse or retire an existing driver instead.
- **Repository inventory is advisory metadata.** Pull requests only run collector unit tests when inventory code/workflows change. Full all-branch and Actions-history collection runs only on the scheduled/manual audit. Branch create/delete events do not trigger it.
- **Inventory is not a release-semantic gate.** An Actions-history API failure cannot turn a playable release into a failed release; public Workshop payload drift remains release-semantic.
- **Next-product compositions are minimal deltas.** A composed B1 batch must retain every B0 baseline member, preserve B0 relative load order, and contain only the declared batch plus explicit support additions.
- **Runtime/client evidence is exact-composition bound.** Advancing to RUNTIME_PASS or CLIENT_PASS requires checked-in evidence that contains the SHA-256 of the candidate composition XML. Historical evidence from another profile cannot advance the product stage.
