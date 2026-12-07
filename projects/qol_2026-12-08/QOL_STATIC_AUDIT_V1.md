# QOL static audit — 2026-12-08

Evidence: GitHub Actions run 47880156461 on Barotrauma Workshop current payloads.

All five audited packages downloaded successfully and parsed with **0 XML parse errors**. None exposes Barotrauma content-definition candidates or explicit definition overrides in this scanner, so their main risks are client/UI/plugin behavior rather than XML content collisions.

| Workshop | Version / declared game | Structure | Current integration disposition |
|---|---|---|---|
| BetterHealthUI Rework 3231293294 | 2.3.0.2 / 1.15.34.1 | 21 files, 3 DLLs, 0 content definitions/overrides | **MAIN QOL**; historical full client/UI acceptance already PASS |
| BetterHealthUI CN 3638836658 | 1.0.3 / 1.11.5.0 | 4 files, pure text, Simplified Chinese present | support only; current root coverage remains controlled by QYZ/current-key validation |
| ConditionBars Fixed 3847124130 | 1.1 / 1.15.33.2 | 7 files, 0 definitions/overrides, one Harmony textual surface, English text | **OPTIONAL client-gated**; keep translation/hotkey/UI validation before promotion |
| Crew Health Display 3715230190 | 3.1.0 / 1.15.33.2 | 7 files, 3 DLLs, 0 definitions/overrides | **OPTIONAL client-gated**; native client plugin, visual/performance acceptance required |
| BetterFabricatorUI 2811300302 | 1.4.6 / 1.15.33.2 | 16 files, 4 DLLs, 0 definitions/overrides; native Simplified Chinese present | **MAIN/retained baseline QOL**; low content-collision risk, client UI remains acceptance surface |

## Interpretation

- The QOL candidates are structurally orthogonal to the XML-heavy world/military/hostile routes: this pass found no content-definition or Override collision surface.
- BetterHealthUI is already stronger than a static candidate because an earlier Windows client acceptance proved save load, playable scene, medical UI rendering, restart and 0 material errors.
- ConditionBars and Crew Health Display should not be promoted merely because static parsing is clean: their value and failure modes are client-render/UI/plugin specific.
- BetterFabricatorUI already ships Simplified Chinese and has no content-definition collision surface in the current payload.
- This static pass deliberately does not claim client FPS, rendering, hotkey or HUD compatibility.

## Next QOL gates

1. Current-key Chinese closure for ConditionBars and any visible Crew Health Display strings.
2. Client-only combined profile: BetterHealthUI + ConditionBars + Crew Health Display + BetterFabricatorUI.
3. Verify HUD overlap, hotkeys, medical-screen entry, fabricator UI and restart/save-load behavior.
4. Keep Kubek automation responsibilities separate from QOL/UI responsibilities.
