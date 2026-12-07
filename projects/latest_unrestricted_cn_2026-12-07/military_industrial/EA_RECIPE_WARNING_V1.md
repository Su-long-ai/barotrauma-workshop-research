# EA depleted-fuel SMG magazine recipe warning V1

Current EA package: 1.45 / Barotrauma 1.15.34.1.

The composed MAIN runtime passes, but Barotrauma emits two warnings for the variant `smgmagazinedepletedfuel` in `Weapons/overrides.xml`.

## Exact source shape

Base `smgmagazine` has explicit amounts on its fabrication ingredients, including `steel amount="2"`.

The depleted-fuel variant uses `variantof="smgmagazine"`, clears/redefines fabrication recipes, and in **both** Fabricate blocks omits `amount` on:
- `munition_propulsion`
- `depletedfuel`
- `munition_jacket`

The game warns that variant-required-item replacement can inherit a base required amount unexpectedly and explicitly recommends specifying the amount in the variant.

## Minimal semantic-preserving proposal

Add `amount="1"` to those six RequiredItem elements (three in each Fabricate block). This does not change the apparent intended recipe because the omitted/default amount is one; it only makes the variant quantity explicit and removes inheritance ambiguity.

The proposal is **not enabled** in MAIN V1. A local Override for a third-party item variant has a larger maintenance surface than the warning itself. Promotion to an active patch requires either:
1. a client fabrication check showing an actual wrong quantity, or
2. upstream EA accepting/confirming the explicit-amount fix.

Runtime status today: warning only; server starts; no material error.
