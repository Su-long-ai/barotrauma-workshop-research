# File-level validated optional profile updates

## BetterHealthUI V2
Use `profiles/QYZ_TEST_BETTERHEALTHUI_V2.xml`.

Adds to neutral V3:
- BetterHealthUI root 2.3.0.2
- upstream CN patch
- QYZ two-key current delta

Visible text coverage: **54/54 = 100%**.

This does not promote BetterHealthUI to the neutral default yet; runtime/C# UI behavior still needs local smoke testing.

## EK Remastered V2
Use `profiles/QYZ_TEST_EK_REMASTERED_V2.xml`.

Replaces the Enhanced Armaments route with:
- EK Armory Remastered 1.0.83
- EK Gunnery Remastered 1.0.39
- EK Utilities Remastered 1.0.50
- three QYZ current-text deltas

Current visible Simplified-Chinese coverage after deltas:
- Armory: **610/610**
- Gunnery: **405/405**
- Utilities: **563/563**

The profile intentionally keeps EK modules visually above Barotraumatic, preserving the existing author/load-order guidance used in this project.

Enhanced Armaments and its CN layers are absent from this profile, so this is a clean weapon-route comparison rather than a stacked combat soup.

## Already closed without QYZ delta
- Baroverhaul + 3272104490: 1939/1939 current English keys covered.
- Tactical Sonar + 3816533832: 102/102.
- Real Sonar Community Update: built-in 123/123.
- Barotrauma 3D + 3850639038: 146/146.
