# Medical Icons 2.1.1 Simplified-Chinese closure

Evidence:
- Wave4 package/deep audit: **47896121769 PASS**, **47897268857 PASS**
- exact live-text capture: **47899039505 PASS**
- live manifest: modversion **2.1.1**, gameversion **1.15.34.1**
- exact English key count: **37**
- duplicate keys: **0**

The support package `QYZ Medical Icons CN Delta 2.1.1` translates the exact live 2.1.1 key set and preserves placeholders:
- `[count]`
- `[value]`
- `[error]`

No Lua/C# logic is modified. The support package contains one Simplified-Chinese text file and a dependency binding to Workshop root 3748775860.

Promotion state remains **OPTIONAL_TEST_CLIENT_GATE** until Windows client verifies:
1. package/plugin startup with C# enabled;
2. pause-menu entry and settings UI;
3. all 37 visible strings resolve to Simplified Chinese;
4. item-created/item-removed icon updates;
5. texture/overlay apply/reset persistence;
6. save/restart/reload;
7. coexistence with BetterHealthUI and ConditionBars without medical-UI clutter or performance regression.
