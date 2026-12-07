# Enhanced Pirates 1.15.34.1 local compatibility layer

Status: **server-runtime PASS**, client/campaign behavior still gated.

This repository does **not** redistribute Workshop 3790825866. The compatibility recipe copies the
user's currently subscribed payload and applies a fail-closed source patch locally.

## Accepted upstream payload

The patch intentionally accepts only the audited payload:

- Workshop: `3790825866`
- modversion: `1.0.1.38`
- declared gameversion: `1.13.4.0`
- six patched source files must match the SHA256 fingerprints embedded in
  `scripts/patch_enhanced_pirates_11534.py`

Any upstream source drift aborts before the destination is created/modified.

## Create a local patched copy

From the repository root:

```text
python scripts/patch_enhanced_pirates_11534.py <Workshop-3790825866-dir> <LocalMods-destination-dir> --report enhanced-pirates-patch-audit.json
```

Example destination naming:

```text
LocalMods/QYZ Enhanced Pirates 1.15.34.1 Compat
```

The tool copies the subscribed payload first and patches only the local copy.

## Activation rule

Do not enable both copies.

1. Keep Workshop 3790825866 subscribed so Steam remains the source of the author's files.
2. Disable the original Workshop content package in the active Barotrauma profile.
3. Enable the generated local copy in the same load-order position.
4. Keep Better Submarine Upgrades 3786423733 in the hostile route while its Steam requirement-cycle
   relationship is still under review.
5. Re-run the patch command after any Workshop update. If fingerprints changed, the command must fail;
   do not bypass the fingerprint gate.

## Current compatibility changes

- removed `SubmarineInfo.IsEnemySubmarine` -> current `SubmarineInfo.Type` / `SubmarineType.AIControlled`
- removed `Turret.ActiveUser` -> current `Turret.User`
- active `Barotrauma.PirateMission` CLR references -> `Barotrauma.SubmarineEncounterMission`
- CrewInject pre-crew hook -> `StartMissionSpecific` BEFORE
- removed obsolete RandomAppearance `InitPirates` hook
- BlockadeMap GUIStyle registration/style patch is client-only

## Evidence

- `PATCH_AUDIT.json`: exact replacements and before/after file hashes
- `RUNTIME_RESULT.json`: strict Dedicated Server + real round-start proof
- strict runtime rejects C# compilation failure, package failure, invalid CLR class names and Lua hook
  registration failures

The current server gate is not a claim that the client map icon swap, pirate crew composition, SaveRyan,
blockade mission behavior or campaign persistence has been visually/gameplay accepted. Those remain promotion gates.
