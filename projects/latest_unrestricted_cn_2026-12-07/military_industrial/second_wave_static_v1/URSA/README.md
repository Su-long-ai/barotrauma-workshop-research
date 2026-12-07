# Ursa Industry source audit

- Source: Steam Workshop current payload 3747653439
- Workshop: 3747653439
- Package modversion: 0.1.3
- Package gameversion: 1.13.4.0
- Registered files: 19; XML: 19; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 90; unique identifiers: 90; duplicates: 0
- Weapon-like: 55; ammo-like: 31; armor/suit-like: 4
- Fabricate recipe edges: 161; deconstruct edges: 31; store rows: 10 across 3 named stores
- Items with fabrication: 68; deconstruction: 19; repairable: 2; upgrades: 2
- Override blocks: 0; direct override target rows: 0
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 4; languages: {'English': 1, 'Simplified Chinese': 1, 'Russian': 1, 'Japanese': 1}
- English direct current-item coverage: names 32/90, descriptions 32/90, both 32/90
- Simplified Chinese direct current-item coverage: names 32/90, descriptions 32/90, both 32/90
- Russian direct current-item coverage: names 32/90, descriptions 32/90, both 32/90
- Japanese direct current-item coverage: names 32/90, descriptions 32/90, both 32/90

## Category counts
- Weapon: 55
- Equipment: 19
- Misc: 14
- Diving: 11
- Machine: 2

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
