# Recommended QOL staging profile V1

This profile is a **combined acceptance target**, not yet the user's live/default configuration.

Profile: `QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml`.

## Included

The staging stack deliberately selects candidates with the best current global value after Waves 1–8:

- BetterHealthUI + accepted Workshop/QYZ Chinese support — already Windows client PASS.
- ConditionBars Fixed + QYZ 4-key CN delta — narrow interaction-label patch; server/package gate passed.
- Remove GUI Window Position Restrictions — current narrow UI/lifecycle plugin; no content override.
- QuickInventoryKeys — high-value inventory controls; tested without toomanybaro to avoid the known shared `Inventory.UpdateSlot` collision.
- All Jobs See Reports (Lua) — one narrow `OrderPrefab.HasSpecifiedJob` patch; replaces the old five-order XML Override.
- Medical Icons 2.1.1 + QYZ 37/37 CN delta — current package, no content override.
- More Orders 1.2.2 + QYZ 32/32 CN delta — current command/UI layer; no historical AI-controller patch files in live payload.
- Press R to Reload — current/native-CN reload-only client patch; structurally matches 116 current EA `RangedWeapon + ItemContainer` weapon definitions.
- Simple Scannable Plants — two additive EventSets, no code/Override.

The accepted Neutral V4 baseline remains unchanged underneath them.

## Explicitly omitted from this first combined stack

- Crew Health Display: hard-coded English DLL UI and HUD/performance gate.
- Extra Info Repair Markers: strong candidate, but its default LeftAlt conflicts semantically with More Orders until a rebind is part of the acceptance setup.
- Fabricator Stock Display: exact shared `Fabricator.DrawInputOverLay` target with MAIN BetterFabricatorUI.
- toomanybaro: exact shared `Inventory.UpdateSlot` target with QuickInventoryKeys.
- AI Gear Up: high-value but bot gear/refill behavior and Kubek config ownership deserve a separate profile.
- AutoRecycleLoot, 63 Stack, Let Me Craft It, Level Catchup Crew, Wreck Locator, Display Ruin Map: useful but they change campaign/content/economy/progression semantics beyond the first low-interference QOL stack.
- Crew/medical major overhauls, broad inventory replacements and all current HOLD candidates.

## Expected input interactions

- ConditionBars uses base interaction-label/Alt state.
- QuickInventoryKeys uses that state contextually with inventory clicks and digit keys.
- More Orders uses LeftAlt only around crew-order issuing/reprioritization.
- Press R uses configurable R.
- the remaining included additions have no global gameplay hotkey.

This contextual Alt sharing is intentional and still needs Windows-client stress; there is no current exact patch-target collision among these included candidates.

## Acceptance order

1. Static profile/forbidden-combination validation.
2. Current Workshop dependency closure + Dedicated Server true round-start.
3. Windows client startup with 0 material C#/Lua/package errors.
4. UI smoke: health/settings, inventory shortcuts, order strip/broadcast, medical icons, draggable windows, Press R.
5. Fabricator regression with BetterFabricatorUI + ConditionBars present.
6. save/reload + full client restart.
7. one longer campaign round watching input cross-talk, UI duplication and frame hitches.

Promotion to a default QOL bundle requires steps 3–7; server round-start alone is insufficient.
