# Global compat feedback — FLEET visible-text re-audit V2

Global source branch: `compat/global-adversarial-2026-12-08`
Evidence: `global_compat/sub_text/SUB_VISIBLE_TEXT_V1.json`

This supersedes the earlier broad string-only interpretation. The global audit now resolves `ItemLabel.Text`
through the current Simplified-Chinese key set before counting a blocker. Current Barotrauma client behavior is
`TextManager.Get(value).Fallback(value)` unless `IgnoreLocalization=true`; therefore the counts below are
strings that still fall back to raw English after current-key resolution.

## MAIN-package blockers

| Workshop | Package | unresolved ItemLabel.Text | Notes |
|---|---|---:|---|
| 3113876886 | Typhoon class 台风级战略核潜艇 | 520 | Examples: Electrical, Navigation, Medical, Guns, Fabrication, Welcome aboard |
| 2888671244 | Humpback Großreinigung | 84 | 17 explicitly IgnoreLocalization; examples include Welcome, Railgun loader, Lights control, Total session |
| 3055500324 | DA-Maelstrom (Remade) | 11 | Docked, ATTACK DRONE, Diable Avoincs Maelstrom |
| 3850064789 | 君王不朽号 | 3 | research station / medical fabricator, AMMUNITION RACK, RAILGUN AMMO |

Special runtime tags `[CurrentLocationName]`, `[CurrentSubName]`, `[CurrentBiomeName]` are excluded from
the blocker count.

## Clean on this high-confidence surface

- 2975238970 — 逐灵: 0 unresolved ItemLabel.Text fallbacks.
- 3678905054 — 迅猛龙: 0 unresolved ItemLabel.Text fallbacks.
- 3849615256 — Yamato: 0 unresolved ItemLabel.Text fallbacks, but its downloaded filelist currently declares
  `steamworkshopid=3849015397`, which does not match the Workshop folder ID 3849615256. Treat this as an
  identity/dependency warning until explained or corrected.

## Required route action

Do not retain `PASS_CN_EVIDENCE` for the four blocker packages above solely from title/description/native-CN
evidence. Either provide a maintained text/sub patch, choose a cleaner vessel candidate, or explicitly downgrade
them from Chinese-first MAIN. Runtime compatibility is a separate gate and is not invalidated by this report.
