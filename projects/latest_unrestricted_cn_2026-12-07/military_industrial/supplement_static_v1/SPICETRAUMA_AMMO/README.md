# Spicetrauma - Immersive Ammunition source audit

- Source: Steam Workshop current payload 3410901374
- Workshop: 3410901374
- Package modversion: 1.2.0
- Package gameversion: 1.12.6.2
- Registered files: 10; XML: 10; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 21; unique identifiers: 21; duplicates: 0
- Weapon-like: 19; ammo-like: 21; armor/suit-like: 0
- Fabricate recipe edges: 60; deconstruct edges: 54; store rows: 113 across 6 named stores
- Items with fabrication: 21; deconstruction: 20; repairable: 0; upgrades: 1
- Override blocks: 2; direct override target rows: 16
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 2; languages: {'English': 1, 'Latinamerican Spanish': 1}
- English direct current-item coverage: names 0/21, descriptions 0/21, both 0/21
- Latinamerican Spanish direct current-item coverage: names 0/21, descriptions 0/21, both 0/21

## Category counts
- Weapon: 19

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
