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
