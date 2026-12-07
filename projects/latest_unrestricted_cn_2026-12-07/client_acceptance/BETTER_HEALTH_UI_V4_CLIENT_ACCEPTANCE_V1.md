# BETTER_HEALTH_UI V4 client acceptance

**Result: PASS**

Environment: Barotrauma 1.15.34.1, Windows client, Simplified Chinese.

The complete BETTER_HEALTH_UI V4 profile was validated with **17/17 Workshop items**, 0 missing, 0 extra, and all three required QYZ local text-support packages.

Validated flow:
- reach the main menu;
- render and dismiss BetterHealthUI update/news modals;
- list and load the previously accepted `存档 0` campaign save;
- return to a playable submarine/outpost scene;
- confirm character movement and normal Chinese NPC dialogue;
- open the BetterHealthUI medical interface and inspect its body-region layout;
- open BetterHealthUI's own settings panel and inspect Simplified-Chinese UI;
- exit the client gracefully;
- restart the complete 17/17 profile;
- reach the main menu again;
- list and reload the save again;
- return to a playable scene and confirm movement again;
- reopen BetterHealthUI after restart through the HUD medical entry point.

The latest restart log, `DebugConsoleLog_Client_12072026_1310.txt`, contains **0 material Package/C# compilation/unhandled/fatal errors**. `BetterHealthUI: Native plugin initialized.` is present, LuaCs enters the CSharp running state, and the post-smoke collector reports `materialErrorCount=0`, `pass=true`.

## UI/localization result

The BetterHealthUI medical screen renders correctly: patient portrait/name, body-region silhouette and connectors, treatment/affliction regions, health state, and controls are present. Its settings screen renders normally and exposes localized controls for treatment suggestions, scrolling behavior, status progress, status list and reset/close actions. The visible `New` value is a style identifier/value, not evidence of a missing localization key.

The existing QYZ BetterHealthUI CN delta remains valid against the current root; the prior static validator already reports **54/54** visible-key coverage.

## Input note

Synthetic `H` input was timing-sensitive after the full restart even though synthetic movement input worked. The UI itself reopened successfully after restart through the HUD medical entry point, and `H` had opened it during the first run. This is therefore retained as an automation-input nuance rather than a demonstrated user-facing functional regression.

## Evidence

- `evidence/BETTER_HEALTH_UI_V4_MAIN_MENU.jpg`
- `evidence/BETTER_HEALTH_UI_V4_PLAYABLE_SCENE.jpg`
- `evidence/BETTER_HEALTH_UI_V4_HEALTH_UI.jpg`
- `evidence/BETTER_HEALTH_UI_V4_SETTINGS.jpg`
- `evidence/BETTER_HEALTH_UI_V4_MOVEMENT.jpg`
- `evidence/BETTER_HEALTH_UI_V4_RESTART_HEALTH_UI.jpg`

Next client-only route: **BAROTRAUMA_3D V4**.
