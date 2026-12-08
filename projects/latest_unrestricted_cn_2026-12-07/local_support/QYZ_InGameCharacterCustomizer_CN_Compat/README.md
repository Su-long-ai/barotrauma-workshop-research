# QYZ In Game Character Customizer CN Compat

Client-only Simplified-Chinese UI companion for Workshop **3726361404 — In Game Character Customizer 1.4.1** (Barotrauma 1.15.34.1).

It localizes 17 hard-coded UI literals across four exact methods:
- `InGameCharacterCustomizerClient.AddCustomizeButtonToRow`
- `InGameCharacterCustomizerClient.OpenCustomizationWindow`
- `InGameCharacterCustomizerClient.EnsureCustomColorButtons`
- `SimpleColorPicker..ctor`

The support plugin uses four fail-closed Harmony transpilers. Each method is translated only if all of its expected literals are present; an upstream change leaves that method unchanged rather than partially translating it.

The companion is client-only and does not change the original mod's server permissions, network payload, campaign persistence, appearance validation, or the original `TabMenu.CreateCrewListFrame` / `GameScreen.AddToGUIUpdateList` patches. It adds no content definitions or XML Overrides.

The isolated profile is `QYZ_TEST_QOL_STAGING_CHARACTER_CUSTOMIZER_V1.xml`. This is an optional major cosmetic profile, not default staging. It still needs actual in-game UI acceptance.
