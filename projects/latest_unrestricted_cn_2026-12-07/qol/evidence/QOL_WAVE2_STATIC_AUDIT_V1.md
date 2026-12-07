# QOL wave 2 current-package static audit V1

Evidence: GitHub Actions **47891958983 — PASS**. All 9 target Workshop payloads downloaded through SteamCMD; XML parser errors: 0.

| ID | Candidate | Mod / declared game | Package surface | Static disposition |
|---|---|---|---|---|
| 3647060108 | More Informative Descriptions | 0.0.89 / 1.15.33.2 | 32 files; 22 code files; 11 Lua hooks; 9 Lua patch targets; EN/RU | DEEP REVIEW; current but broad Lua UI/description patch surface and no CN |
| 3574799606 | More Orders | 1.2.2 / 1.15.33.2 | 20 files; 14 code files; one Harmony surface; EN | DEEP REVIEW; current, but must stay scoped away from Kubek AI |
| 3447054878 | toomanybaro | 3.µ6.1 Hotfix / 1.12.6.2 | 22 files; 6 DLLs; Simplified Chinese present | OPTIONAL legacy-compat review; useful recipe/usage UI, but declared API vintage is old |
| 2891181800 | Sort Container UI | 1.0.10 / 0.20.16.1 | 6 files; 4 Lua hooks; no definitions/overrides | OPTIONAL legacy-compat test; tiny package but very old declared game version |
| 3603749650 | QuickInventoryKeys | 1.69 / 1.13.4.0 | 4 files; 2 Lua hooks + 2 patch targets | OPTIONAL hotkey test; small surface, inspect exact bindings/targets |
| 3157899228 | Remove GUI Window Position Restrictions | 3.1.1 / 1.15.33.2 | 27 files; 6 DLLs; 6 Harmony surfaces; no definitions/overrides | HIGH-PRIORITY OPTIONAL; current plugin, promote if patches are GUI-only and text-free |
| 3461739344 | Item Finder Mod | 1.0.13 / 1.8.7.0 | 20 files; 16 code files; 6 Lua hooks + 2 patch targets | HOLD legacy-compat pending; high utility but much older and broader script surface |
| 3169182250 | All Jobs See Reports | 0.1.0.1 / 1.13.4.0 | 2 files; no code; no scanner definitions/overrides | HIGH-PRIORITY OPTIONAL; inspect the single payload XML semantic before promotion |
| 2767049553 | Wreck Locator | 1.0.3 / 1.6.101.0 | 6 files; 1 content definition; no code/override; Simplified Chinese present | OPTIONAL campaign convenience; old declared game version but small additive surface |

## Rules applied

- A stale `gameversion` is not treated as an automatic rejection; actual API/content surfaces decide.
- Current 1.15.33.2 declaration is not treated as automatic compatibility proof either.
- No candidate is promoted solely from XML cleanliness.
- More Orders is evaluated only for order/UI convenience; Kubek AI behavior remains outside this lane.
- QuickBuyAll is intentionally not re-audited because it is already an accepted existing convenience result.
