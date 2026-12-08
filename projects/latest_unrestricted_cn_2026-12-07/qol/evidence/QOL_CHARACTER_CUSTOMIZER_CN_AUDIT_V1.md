# In Game Character Customizer 1.4.1 — QOL and CN audit V1

Workshop: **3726361404 — In Game Character Customizer**.

## Actual package and version

- package version: **1.4.1**
- declared game version: **1.15.34.1**
- 10 files
- no XML content definitions or Override wrappers
- `ModConfig.xml` loads shipped LuaCs C# scripts on both Client and Server
- client and server source are present in the Workshop payload

This is a current-version, source-available major cosmetic feature, not a small UI-only QOL patch.

## Client behavior

The client plugin:
- patches `TabMenu.CreateCrewListFrame` to add a per-crew `Customize` button;
- patches `GameScreen.AddToGUIUpdateList` to update the customization window while it is open;
- exposes character name, personality trait, head preset/tags, hair, beard, moustache, face attachment, skin/hair/facial-hair colors;
- includes a custom color picker with RGB/hex input and local color slots.

The two original Harmony targets are distinct from the four methods targeted by the CN companion. The CN patch does not replace the original crew-list or GUI update patches.

## Server permissions and validation

The server plugin uses two LuaCs network messages for apply/sync and permission requests. Permission behavior is explicit:
- default mode is **CurrentCrew** (a player may customize only their own current character);
- **AnyCrew** allows other living crew characters but must be explicitly granted;
- **None** disables customization;
- permission-management commands require the server owner or `ClientPermissions.ManagePermissions`.

The server validates before applying:
- sender and target must be alive and have head data;
- target must be in the current session crew for AnyCrew, or equal the sender's current character for CurrentCrew;
- names pass `Client.SanitizeName` and `GameMain.Server.IsNameValid`;
- requested head tags must match a valid preset;
- personality trait identifiers must resolve to a known trait;
- attachment indices are clamped to the valid count;
- campaign CharacterInfo records are synchronized and the multiplayer campaign update flag is incremented.

The permission store persists server-side to `Data/InGameCharacterCustomizerPermissions.xml`, keyed by account ID and/or address. This is an expected persistent server setting, not a save-file content override.

## Simplified-Chinese UI companion

Added `local_support/QYZ_InGameCharacterCustomizer_CN_Compat`, client-only and ordered after the Workshop root.

The companion translates **17 hard-coded UI literals** across four methods:
- `AddCustomizeButtonToRow`: Customize / Customize character
- `OpenCustomizationWindow`: Customize Character / Name / Trait / Save / Revert
- `EnsureCustomColorButtons`: Custom / Open color picker
- `SimpleColorPicker..ctor`: Current / New / RGB / Hex / format hint / color-slot hint / mouse instructions / Apply / Cancel

Each method uses a fail-closed transpiler: if any expected literal in that method changes upstream, that method remains untouched rather than being partially translated.

The support package is client-only. It does not alter the server's permission model, network payloads, campaign persistence, appearance validation, or the original Harmony patches.

## Build and patch harness

- Direct source scan of the shipped client C# files found the exact **17/17** expected UI literals.
- Local .NET 8 Release build against Barotrauma 1.15.34.1, current 0Harmony and LuaCs client API: **0 errors** (2 dependency-version warnings).
- Harmony harness using target-compatible fixture types and exact source literals: **PASS**.
  - plugin init: `installed`;
  - all four literal maps: **4/4 matched**;
  - transpiler registrations: **1,1,1,1**;
  - after Dispose: **0,0,0,0**.

The fixture harness validates the transpiler code and exact literal maps; it is not a live in-game UI test. The actual Workshop package is current-version LuaCs C# source and its target methods/literals were inspected directly.

## Profile and disposition

Isolated profile: `QYZ_TEST_QOL_STAGING_CHARACTER_CUSTOMIZER_V1.xml` (recommended QOL staging + Character Customizer + CN companion).

Disposition: **OPTIONAL_MAJOR_COSMETIC_PROFILE_CN_PATCH_HARNESS_PASS_CLIENT_GATE**.

Reasons it is not MAIN:
- requires C# mod loading on both sides;
- adds a major character appearance/permission workflow rather than essential campaign QOL;
- actual in-game client UI acceptance and multiplayer permission interaction still need verification.

The Dedicated Server profile gate is being run separately to verify the original server plugin and local companion package materialization.
