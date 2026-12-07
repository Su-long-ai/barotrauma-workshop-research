# PolyCorp Content Expansion source audit

- Source: Steam Workshop current payload 3480198793
- Workshop: 3480198793
- Package modversion: 0.2.69
- Package gameversion: 1.15.34.1
- Registered files: 9; XML: 9; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 61; unique identifiers: 61; duplicates: 0
- Weapon-like: 52; ammo-like: 35; armor/suit-like: 0
- Fabricate recipe edges: 111; deconstruct edges: 98; store rows: 123 across 6 named stores
- Items with fabrication: 24; deconstruction: 26; repairable: 0; upgrades: 16
- Override blocks: 0; direct override target rows: 0
- C# source files: 0; Lua files: 1; DLL files: 0
- Localization files: 4; languages: {'Russian': 1, 'Castilian Spanish': 1, 'Latinamerican Spanish': 1, 'Simplified Chinese': 1}
- Russian direct current-item coverage: names 29/61, descriptions 21/61, both 21/61
- Castilian Spanish direct current-item coverage: names 29/61, descriptions 21/61, both 21/61
- Latinamerican Spanish direct current-item coverage: names 29/61, descriptions 21/61, both 21/61
- Simplified Chinese direct current-item coverage: names 29/61, descriptions 21/61, both 21/61

## Category counts
- Weapon: 52
- Misc: 5
- Equipment: 3
- Diving: 2

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
