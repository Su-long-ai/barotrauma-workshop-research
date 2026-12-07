# Vanilla Gun Modify (VGM) source audit

- Source: Steam Workshop current payload 3530165514
- Workshop: 3530165514
- Package modversion: beta.prod.7
- Package gameversion: 1.13.4.0
- Registered files: 10; XML: 10; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 38; unique identifiers: 38; duplicates: 0
- Weapon-like: 8; ammo-like: 8; armor/suit-like: 0
- Fabricate recipe edges: 86; deconstruct edges: 41; store rows: 35 across 6 named stores
- Items with fabrication: 36; deconstruction: 38; repairable: 1; upgrades: 6
- Override blocks: 2; direct override target rows: 14
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 4; languages: {'Simplified Chinese': 1, 'English': 1, 'Japanese': 1, 'Russian': 1}
- Simplified Chinese direct current-item coverage: names 37/38, descriptions 37/38, both 37/38
- English direct current-item coverage: names 37/38, descriptions 37/38, both 37/38
- Japanese direct current-item coverage: names 37/38, descriptions 37/38, both 37/38
- Russian direct current-item coverage: names 37/38, descriptions 37/38, both 37/38

## Category counts
- Equipment: 28
- Weapon: 7
- Machine: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
