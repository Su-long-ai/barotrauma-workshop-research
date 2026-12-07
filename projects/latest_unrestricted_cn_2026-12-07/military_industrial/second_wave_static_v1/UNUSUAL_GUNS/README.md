# Unusual guns source audit

- Source: Steam Workshop current payload 3702761515
- Workshop: 3702761515
- Package modversion: 1.32
- Package gameversion: 1.15.34.1
- Registered files: 16; XML: 13; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 9; unique identifiers: 9; duplicates: 0
- Weapon-like: 0; ammo-like: 1; armor/suit-like: 0
- Fabricate recipe edges: 15; deconstruct edges: 3; store rows: 15 across 5 named stores
- Items with fabrication: 4; deconstruction: 4; repairable: 0; upgrades: 0
- Override blocks: 10; direct override target rows: 774
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 3; languages: {'English': 1, 'Russian': 1, 'Simplified Chinese': 1}
- English direct current-item coverage: names 0/9, descriptions 0/9, both 0/9
- Russian direct current-item coverage: names 0/9, descriptions 0/9, both 0/9
- Simplified Chinese direct current-item coverage: names 0/9, descriptions 0/9, both 0/9

## Category counts
- Machine: 5
- structure: 2
- misc: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
