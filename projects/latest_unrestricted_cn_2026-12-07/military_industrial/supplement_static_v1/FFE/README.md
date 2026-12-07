# Enhanced Armaments Fuel for the Fire Expansion source audit

- Source: Steam Workshop current payload 2976013863
- Workshop: 2976013863
- Package modversion: 1.6.12
- Package gameversion: 1.15.34.1
- Registered files: 24; XML: 23; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 112; unique identifiers: 112; duplicates: 0
- Weapon-like: 61; ammo-like: 20; armor/suit-like: 7
- Fabricate recipe edges: 205; deconstruct edges: 189; store rows: 428 across 9 named stores
- Items with fabrication: 64; deconstruction: 90; repairable: 0; upgrades: 10
- Override blocks: 3; direct override target rows: 6
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 4; languages: {'English': 2, 'Simplified Chinese': 1, 'Traditional Chinese': 1}
- English direct current-item coverage: names 104/112, descriptions 103/112, both 103/112
- Simplified Chinese direct current-item coverage: names 38/112, descriptions 38/112, both 38/112
- Traditional Chinese direct current-item coverage: names 38/112, descriptions 38/112, both 38/112

## Category counts
- Weapon: 55
- Equipment: 42
- Misc: 7
- Fuel: 1
- Diving: 1
- Medical: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
