# B1 final release pipeline state

## Scope

Single existing private Steam collection `3852311895`; target is **the latest Steam public Barotrauma build**, not a permanently pinned game version. The authoritative version policy is `docs/governance/GAME_VERSION_TARGET.json`.

## Current decision

**BLOCKED / COMPOSED_LATEST_REVALIDATION.** Steam public runtime observed in Actions has advanced from the previously validated `1.15.34.1` to `1.15.38.1` (`ReleaseLinux`, branch `release/dlc-hotfix-1`, revision `3e91b3ac4d`). Previous revision-14 runtime/SP1 receipts remain historical evidence but no longer grant release credit.

The current B1 composition remains SHA-256 `4e3fbbec4d7f9726e164896a6cea026bcc38f87da30deb0764522d38b8383bfe`: 48 nodes including Vanilla, 30 active public Workshop entries and 17 active owner-support entries.

## Latest-version findings

- The latest Linux dedicated-server run loaded `1.15.38.1`, proving the moving Steam public runtime is newer than the prior product evidence.
- On that latest runtime, `Enhanced Loading` currently throws API-compatibility failures including `MissingMethodException` for removed/changed Barotrauma methods. This is now treated as a real latest-version compatibility regression, not as test-environment drift.
- The old exact runtime, SP1, G6/G8 and client evidence must be reclosed against the latest target before READY.
- Historical evidence is preserved and should be reused where byte/game-version semantics remain valid; it is not deleted or re-run blindly.

## Version authority

- Policy: `FOLLOW_STEAM_PUBLIC_LATEST`.
- Current observed runtime: `1.15.38.1`.
- Prior exact evidence version: `1.15.34.1` -> `STALE_GAME_VERSION`.
- Any newer Steam public runtime observed by release workflows automatically invalidates older runtime/client/G8 release credit until revalidation.

## Remaining blockers

1. Reclose exact Windows runtime on the latest Steam public build and identify/fix/isolate all regressions, starting with Enhanced Loading.
2. Reclose DTV-N SP1, canonical G6, semantic G4/G8 and latest-version support-package behavior.
3. Reclose owner Windows graphical acceptance on the exact latest-version final payload.
4. Only after the same latest-version identity passes all gates may the existing private collection be advanced.

No graphical CLIENT_PASS is claimed by automation.
