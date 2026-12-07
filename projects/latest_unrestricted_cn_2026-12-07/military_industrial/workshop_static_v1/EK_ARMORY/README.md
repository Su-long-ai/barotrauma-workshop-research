# EK Armory Remastered source audit

- Source: Steam Workshop / local package
- Workshop: 2995424153
- Package modversion: 1.0.83
- Package gameversion: 1.15.34.1
- Registered files: 32; XML: 32; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 8; unique identifiers: 8; duplicates: 0
- Weapon-like: 8; ammo-like: 8; armor/suit-like: 8
- Fabricate recipe edges: 27; deconstruct edges: 26; store rows: 48 across 6 named stores
- Items with fabrication: 7; deconstruction: 8; repairable: 0; upgrades: 0
- Override blocks: 13; direct override target rows: 367
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 3; languages: {'English': 1, 'Traditional Chinese': 1, 'Simplified Chinese': 1}
- English direct current-item coverage: names 8/8, descriptions 8/8, both 8/8
- Traditional Chinese direct current-item coverage: names 8/8, descriptions 8/8, both 8/8
- Simplified Chinese direct current-item coverage: names 8/8, descriptions 8/8, both 8/8

## Category counts
- Weapon: 8

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
