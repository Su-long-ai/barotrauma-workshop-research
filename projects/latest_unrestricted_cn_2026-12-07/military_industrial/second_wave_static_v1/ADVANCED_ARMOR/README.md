# 先进装甲AdvancedArmor source audit

- Source: Steam Workshop current payload 2964069479
- Workshop: 2964069479
- Package modversion: 5.0.4ac
- Package gameversion: 1.15.34.1
- Registered files: 13; XML: 13; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 38; unique identifiers: 38; duplicates: 0
- Weapon-like: 0; ammo-like: 0; armor/suit-like: 38
- Fabricate recipe edges: 78; deconstruct edges: 13; store rows: 38 across 6 named stores
- Items with fabrication: 24; deconstruction: 5; repairable: 0; upgrades: 0
- Override blocks: 0; direct override target rows: 0
- C# source files: 0; Lua files: 0; DLL files: 3
- Localization files: 8; languages: {'Simplified Chinese': 1, 'English': 1, 'Traditional Chinese': 1, 'Russian': 1, 'German': 1, 'Japanese': 1, 'French': 1, 'Spanish': 1}
- Simplified Chinese direct current-item coverage: names 33/38, descriptions 33/38, both 33/38
- English direct current-item coverage: names 33/38, descriptions 33/38, both 33/38
- Traditional Chinese direct current-item coverage: names 33/38, descriptions 33/38, both 33/38
- Russian direct current-item coverage: names 31/38, descriptions 31/38, both 31/38
- German direct current-item coverage: names 31/38, descriptions 31/38, both 31/38
- Japanese direct current-item coverage: names 31/38, descriptions 31/38, both 31/38
- French direct current-item coverage: names 31/38, descriptions 31/38, both 31/38
- Spanish direct current-item coverage: names 31/38, descriptions 31/38, both 31/38

## Category counts
- Equipment: 28
- Misc: 5
- Material: 5

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
