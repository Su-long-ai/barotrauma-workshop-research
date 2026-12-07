# Primary QOL deep audit V1

GitHub Actions: **47891778018 — PASS**.

The workflow downloaded the live Workshop payloads for 3847124130 and 3715230190, installed ILSpy 11.2.0, decompiled platform DLLs where present, and inspected source/config/text surfaces.

## 3847124130 — ConditionBarsForInteractionLabels (Fixed)

Current manifest:
- modversion: 1.1
- declared gameversion: 1.15.33.2
- 7 files
- no DLLs
- actual client source is shipped as C#: `CSharp/Client/condition_bars_for_interaction_labels.cs`

Package files:
- CSharp/Client/condition_bars_for_interaction_labels.cs
- CSharp/RunConfig.xml
- Config/SettingsClient.xml
- ModConfig.xml
- filelist.xml
- text.xml
- thumb.jpg

Static behavior:
- no Barotrauma XML content definitions or Overrides;
- no Lua;
- one Harmony-like patching surface found by the integration package scanner;
- source references `DrawLabelForItem`;
- no independent keyboard/hotkey handler was found: the advertised Alt behavior is the game's interaction-label input, not a new global hotkey;
- settings are `ConditionBarOpacity` (0–255, default 40) and `ShowPlanterStats` (default true);
- draw surface is narrow (condition/interaction labels), not a broad MapEntity/Item update loop.

Localization:
- package declares English text only;
- config keys/settings are therefore a small, bounded CN-closure task;
- unlike Crew Health Display, this package ships editable source/XML, so a low-risk text/config support layer is feasible.

Decision:
- **OPTIONAL_TEST / CN_PATCH_REQUIRED**.
- Never co-enable original 3471496395.
- Promote only after isolated client smoke + fabricator regression + CN settings closure.

## 3715230190 — Crew Health Display / 船员血量显示

Current manifest:
- modversion: 3.1.0
- declared gameversion: 1.15.33.2
- 7 files
- 3 client DLLs (Windows/Linux/Mac)
- no Barotrauma XML definitions or Overrides

Decompiled patch/update surfaces:
- Harmony patch: `CharacterHUD.Draw`;
- reflection/patch access to `GameScreen.Update(double)`;
- `Character.Remove`;
- `GameSession.StartRound(...)`;
- Character Editor Draw/Update paths.

Input/UI:
- Alt+U toggle (key code 85);
- settings include display scale, opacity, normalized X/Y position;
- hide AI crew / dead crew / healthy crew;
- always-show-self and healthy threshold controls.

Localization finding:
- no TextManager localization calls were found in the decompiled client;
- user-visible strings are hard-coded in the DLL, including:
  - Crew Health Display / Crew Health Display Settings
  - Press Alt+U...
  - SIZE / POSITION
  - Hide AI crew / Hide dead crew / Hide crew above threshold
  - Always show self / Healthy threshold
  - DEAD / LOADING / DISTANT / DOWN
  - Unknown
- the bilingual Workshop description therefore does **not** imply an in-game Simplified-Chinese UI.

Performance/overlap implication:
- the panel participates in HUD draw and game update paths and maintains crew state;
- expected cost is client-side and crew-count dependent, so static cleanliness is not enough;
- it can visually overlap BetterHealthUI/other HUD mods even without XML collisions.

Decision:
- **OPTIONAL_TEST_CN_BLOCKED** for a Chinese-first default.
- Do not promote to MAIN until code-level localization/fork or an accepted-English decision plus client performance/overlap smoke.
