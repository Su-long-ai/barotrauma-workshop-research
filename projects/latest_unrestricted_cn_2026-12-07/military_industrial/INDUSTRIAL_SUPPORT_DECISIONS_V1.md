# Industrial support decisions V1

## Manufacturing UI
**Preferred: BetterFabricatorUI (2811300302)**

- Pure UI/plugin package with no item or Override surface.
- Simplified Chinese included.
- Four DLLs (client platforms + Pinyin converter), so it belongs in the client/QOL support layer rather than the combat-definition layer.
- Better fit for the military ecosystem than stacking multiple fabricator UIs because large EA/EK/Ssparky recipe catalogs benefit from filtering/search more than another content pack.

**Fabricator Stock Display (3721049839): HOLD_REDUNDANT**
- Also clean and Simplified-Chinese, but overlaps the same fabricator-information surface.
- Keep as an alternative if its stock-count view proves materially better in client testing; do not stack by default merely because it is compatible.

## Repair layer
**Immersive Repairs (3114087512): OPTIONAL_GAMEPLAY**
- Current package 1.0.37 declares 1.13.4.0 but is pure XML with native Simplified Chinese.
- No exact collision with EA or EK Utilities.
- Three direct Overrides: `welderseyedrops`, mechanic TalentTree, and `turretincreasehitpoints` upgrade module.
- This is a deliberate global maintenance-pacing change, not a neutral military add-on. Keep optional even if runtime-compatible.

## Storage-to-fabricator workflow
**One-slot rule: choose one, not both.**
- Craft From Containers (3834071696): 2.1.0 / 1.15.33.2, client+server DLLs, English/Russian only.
- NG Linking Pin (3744612923): exact 1.15.34.1, 4 C# + 1 Lua, English/Russian only.
- Both are statically clean against EA/EK Utilities. The military route does not promote either until the QOL/performance route decides which implementation has the better runtime and UX profile.

## Deconstruction
**Better Deconstruction (3844031126): OPTIONAL_QOL**
- 2.0.0 / 1.15.33.2, Simplified Chinese, two Windows client/server DLLs.
- No static content collision with EA/EK Utilities.
- Useful for high-volume military loot/material processing, but not required for the armament ecosystem and should stay a QOL layer.

## Dedupe outcome
The military route therefore uses:
- BetterFabricatorUI as MAIN support;
- Immersive Repairs as OPTIONAL gameplay depth;
- one future storage-to-fabricator solution at most;
- Better Deconstruction as OPTIONAL QOL;
- Fabricator Stock Display as HOLD_REDUNDANT unless client testing shows a distinct advantage.
