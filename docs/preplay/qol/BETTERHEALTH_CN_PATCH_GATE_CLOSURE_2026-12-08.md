# BetterHealthUI CN Patch version/client gate closure — 2026-12-08

Target: Workshop **3638836658 — BetterHealthUI (Rework) CN Patch**.

This closes a stale registry gate by importing already-existing acceptance evidence; no live client, Steam collection or configuration is changed.

## Existing acceptance evidence

QOL authority `agent/qol-ui-campaign-2026-12-08` records BetterHealthUI V4 as inherited **Windows CLIENT PASS**:

- Barotrauma 1.15.34.1 Windows client;
- 17/17 packages present;
- medical UI passed;
- settings UI passed;
- Simplified Chinese passed;
- campaign save reload passed;
- full restart passed;
- 0 material errors.

`QOL_DECISIONS_V1.csv` explicitly marks both the root 3231293294 and CN Patch 3638836658 as `INHERITED_CLIENT_PASS`, with the patch paired with the root plus the existing QYZ delta in the accepted V4.

The current B0 server evidence also contains both public Workshop IDs and the required local `QYZ BetterHealthUI CN Delta 2.3.0.2`, with G0/G1/G2 already imported.

## Decision

The CN patch's old declared manifest header remains recorded as `VersionState=LEGACY_HEADER_RUNTIME_GATE`, but it is no longer a compatibility blocker on Barotrauma 1.15.34.1.

For 3638836658:

- `LocalizationCompatibilityGate` -> `CLOSED_RUNTIME_PROVEN`
- `ClientGate` -> `PASS_PROFILE`

This does not alter the root package's separate lifecycle/G6 bookkeeping and does not claim future Workshop revisions are automatically accepted. Drift remains monitored.


## Private QYZ delta

The same accepted V4 pairing also included `QYZ BetterHealthUI CN Delta 2.3.0.2`. The QOL decision record explicitly says Workshop 3638836658 is paired with root 3231293294 **plus QYZ delta in accepted V4**.

Therefore the private support package's graphical-client visibility is not merely server-profile proven:

- `support:QYZ BetterHealthUI CN Delta 2.3.0.2 / ClientGate` -> `PASS_PROFILE`
- keep `G8=PASS_PROFILE`
- keep drift monitoring for any future root/support revision.

This is limited to the accepted V4/B0 package pairing; it is not a blanket assertion for future versions.
