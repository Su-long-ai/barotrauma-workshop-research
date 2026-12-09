# B1 final release pipeline state

## Scope

Single existing private Steam collection `3852311895`; release preparation for the exact `B1_FINAL` candidate only. Baseline is main commit `42fbd617b9bca5f04fc031025d37dc69556813dd`, Barotrauma `1.15.34.1`. This route does not create another collection, change visibility, mutate the live game configuration, or expose private support Workshop IDs.

## Current decision

**BLOCKED / PREPARED_COMPOSED.** The exact final composition is now structurally bound: SHA-256 `467437a65ae4d273f546e47115a7527f94b2e18d60c7e3ff5511b656ff77bcfa`, 49 nodes including Vanilla, 31 active public Workshop entries and 17 active local-support entries. Steam write authorization remains false.

## Completed this round

Created a fail-closed public release plan and validator for the single collection. The validator recomputes the B1 composition hash, exact public/support order and counts, checks the B0 profile as an ordered subsequence, binds the public B0 rollback receipts/hashes, checks the product target/binding, and refuses a READY/Steam-write claim until all exact final gates close.

## Evidence

- Composition: `projects/product_candidate/B1_FINAL_V1.xml`
- Binding: `projects/product_candidate/B1_FINAL_V1_BINDING.json`
- Public release plan: `release/b1-final/PUBLIC_RELEASE_PLAN.json`
- B0 rollback receipt: `docs/preplay/collection/B0-final-owner.json`
- B0 payload lock: `docs/preplay/collection/B0-public-payload-lock.json`
- Preflight: `python scripts/validate_b1_release_plan.py`
- Focused tests: `python -m unittest scripts.tests.test_validate_b1_release_plan`

## Blockers

1. Subscription-only Required Items closure for the exact B1 set is not yet owner/readback-bound.
2. All 17 local-support slots need owner/private Workshop bindings before one-click subscription can exactly realize the active profile; private IDs stay outside public artifacts.
3. `B1_FINAL` has no exact-final runtime evidence yet.
4. `B1_FINAL` has no exact-final Windows graphical client evidence yet.
5. `B1_FINAL` has no exact-final G8 receipt yet.
6. Owner collection double-readback is intentionally pending until the candidate is READY and the original collection is updated.

## Next actions

Follow the exact B1 hash. Fill dependency/support binding evidence without changing collection membership; ingest exact runtime/client/G8 receipts as they land. Only when the product target reaches READY and every release gate is exact may the original private collection be updated. Immediately after that mutation, capture two independent owner readbacks and keep B0 hashes as the rollback anchor.

## Changed files

This branch only adds the release plan, release state, validator and focused tests. No Steam or game mutation is performed.
