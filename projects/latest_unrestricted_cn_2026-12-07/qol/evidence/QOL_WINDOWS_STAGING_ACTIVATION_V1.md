# QOL Windows Recommended staging activation V1

Date: 2026-12-08.

Variant: `Recommended`.

This is the first guarded local activation of the recommended QOL staging profile. The accepted Neutral V4 index in the repository was not modified.

## Preconditions

Before mutation:
- Barotrauma and DedicatedServer processes: **none**
- guard: `SafeToMutate=true`
- repository local support: complete
- initially missing staging Workshop roots: 9 current roots plus the separate BetterHealthUI CN Workshop copy in the Installed cache view.

## Workshop sync

`Sync -Variant Recommended` requested the missing Workshop roots through the independent SteamCMD path.

The final guard result:
- `SteamCmdExit=0`
- `MissingAfter=[]`
- `ReadyForInstall=true`

SteamCMD printed `Locking Failed` for Medical Icons 3748775860 and Press R 3413495302 during the transaction, but the post-download filelist verification found both roots present. Therefore those lines are recorded as transient SteamCMD locking messages, not missing-package failures.

## Install and backup

`Install -Variant Recommended` created:
- ModList: `D:\steam\steamapps\common\Barotrauma\ModLists\QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml`
- original rollback root: `D:\steam\steamapps\common\Barotrauma\_QYZ_Backup\qol-staging-20261208-122628`

The original pre-staging `config_player.xml` in that rollback root has:
- package count: **27**
- SHA-256: `E6D52BBB6D1AD7A536629F693C4117952C398A3301FFCA4AA5845D743CAE56A0`

The backup also contains the pre-existing BT/EA/BetterHealthUI local-support directories needed for a faithful rollback.

## Activation state-write defect found and fixed

The first real Activate call successfully rewrote and verified the desired package list but then exited 1 while persisting state:

`ActivatedUtc` could not be assigned as a new property on a PowerShell PSCustomObject.

Because the failure happened **after config write and order verification**, it was treated as a partial activation, not as a no-op.

A second staging backup existed after the partial activation:
- `qol-staging-20261208-122704`
- package count: **30**
- SHA-256: `FF0CAE9D2BCB03FFF20B0106CF7A3DB2E095EC2183EC819403EFE4B2E020B480`

That second backup is **not** an acceptable rollback anchor because it already contains staging configuration.

Fix committed:
- use `Add-Member -Force` for `Activated`, `ActivatedUtc`, and `PackageCount`;
- refuse repeated Install when the variant state file already exists, returning `AlreadyInstalled=true` and `Mutated=false`.

The live state was repaired to point back to the genuine `122628` rollback root before retrying Activate.

## Final activation

After the fix, Activate succeeded and self-verified:
- `Activated=true`
- package count: **31**
- all profile paths resolved
- config order verification: PASS

The subsequent duplicate Install guard test returned:
- `AlreadyInstalled=true`
- `Mutated=false`
- `ExistingBackupRoot=...qol-staging-20261208-122628`

This proves a repeated Install can no longer silently replace the original rollback anchor.

## Current safety state

The Recommended staging profile is intentionally active for Windows client acceptance.

Rollback remains available through:
`scripts/qol_staging_windows.ps1 -Action Rollback -Variant Recommended`

and is anchored to the 27-package pre-staging config SHA above.

No subjective visual/UI acceptance is inferred from activation alone; client startup and behavioral checks are separate gates.
