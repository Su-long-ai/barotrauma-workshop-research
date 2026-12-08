# QOL staging Windows guard validation V1

The dedicated staging controller `scripts/qol_staging_windows.ps1` was tested on the live Windows machine while the user's Barotrauma client was intentionally left running.

Test worktree:
- detached QOL branch worktree at `f5e33f79833ad9375a4568a038bf6e22ee4e02b4`, then updated to `61c65b2f83832d90963d1b49a30315faa3b5b18e` for the read-only fix.

## Status test

Command:
`qol_staging_windows.ps1 -Action Status`

Observed:
- exit 0;
- detected running `Barotrauma` process;
- `SafeToMutate=false`;
- Workshop count: 25;
- local support count: 6;
- missing Steam Workshop IDs: exactly the ten new staging increments:
  - 3638836658
  - 3231293294
  - 3847124130
  - 3157899228
  - 3603749650
  - 3342076717
  - 3748775860
  - 3574799606
  - 3413495302
  - 3701257910
- missing repository local-support packages: none;
- `Mutated=false`.

## Mutation-guard test

Before test:
- `D:\steam\steamapps\common\Barotrauma\QYZ_QOL_STAGING_STATE.json`: absent.

Command:
`qol_staging_windows.ps1 -Action Sync -DryRun`

Observed:
- controller detected the running Barotrauma process;
- returned `Blocker=GAME_OR_SERVER_RUNNING`;
- `Mutated=false`;
- exited non-zero with `Refusing staging mutation while Barotrauma/DedicatedServer is running.`;
- staging state file remained absent after the attempted action.

## Conclusion

The staging path is separate from `ACTIVE_PROFILE_INDEX_V4` and cannot mutate Workshop/config state while either Barotrauma or DedicatedServer is running. The current live client was not foregrounded, closed, restarted or reconfigured.

Actual Sync/Install/Activate remains intentionally deferred until the game process exits.

## Variant-aware guard revalidation — 2026-12-08

The staging controller now supports explicit isolated variants without changing the default:

- `Recommended` → `QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml`
- `Kubek` → `QYZ_TEST_QOL_STAGING_KUBEK_V1.xml`
- `MissingNo` → `QYZ_TEST_MISSING_NO_QOL_V1.xml`
- `NoDebug` → `QYZ_TEST_NO_DEBUG_CONSOLE_QOL_V1.xml`

Live-machine read-only validation was performed from the clean staging worktree at commit `182b7f598e1ed344a80b9e0420efce153f02608a` while Barotrauma was running (observed PID 6156 during this check).

All four `Status` calls reported:
- `SafeToMutate=false`
- `Mutated=false`
- no missing repository local-support packages.

Profile-specific missing Workshop roots were reported correctly:
- Recommended: 10 staging additions missing.
- Kubek: same 10 staging additions missing; Kubek itself was already present.
- MissingNo: only 3716489248 missing.
- NoDebug: only 2807566753 missing.

A live `Sync -Variant NoDebug -DryRun` attempt was then made intentionally to exercise the safety boundary. It returned:
- `Blocker=GAME_OR_SERVER_RUNNING`
- `Mutated=false`
- exception: `Refusing staging mutation while Barotrauma/DedicatedServer is running.`

No game configuration, Workshop subscription, LocalMods directory, ModList, or foreground window was changed.

This confirms the variant-aware controller preserves the same fail-closed live-game mutation rule as the original Recommended-only controller.

