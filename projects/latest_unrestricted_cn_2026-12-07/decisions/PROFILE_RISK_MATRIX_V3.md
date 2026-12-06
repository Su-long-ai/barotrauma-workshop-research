# Optional profile risk matrix V3

Target baseline: QYZ neutral V3, Barotrauma 1.15.34.1.

This matrix ranks **test order**, not mod quality. A high-overlap route can still be excellent; it simply needs a more isolated runtime test because it redefines more of the same vanilla/content identifiers as the neutral world stack.

| Tier | Route | Current root | Chinese state | New definition overlaps vs V3 | Test strategy |
|---|---|---|---|---:|---|
| A | Kubek Advanced AI | 3.5.0 / 1.15.34.1 | QYZ 3.5 delta closing current XML visible text; unified validation pending | 0 | Direct V3 delta test |
| A | Tactical Sonar | 2.0 / 1.15.33.2 metadata | current root keys closed by CN patch | 0 | Direct V3 delta test |
| A | BetterHealthUI | 2.3.0.2 / 1.15.34.1 | upstream 52/54 + QYZ 2-key delta = 100% visible | 0 | Direct V3 delta test; watch runtime/UI reports |
| A | Barotrauma 3D | 0.1.5 / 1.15.34.1 | 146/146 current keys | 0 | Direct client-only V3 delta test |
| B | Real Sonar Community | 2.4.0 / 1.15.34.1 | built-in Simplified Chinese 153/153 | 5 | V3 test with Tactical Sonar disabled |
| B | Neurotrauma CS | 2.0.18 / 1.15.34.1 | upstream 797/819 visible + QYZ 22-key delta; validation pending | 13 | First test with EA route removed; then V3 world stack |
| B | EK Definitive | 2.6.8 / 1.15.34.1 | Tiger source only ~86.9% visible; not cleanly closed | 20 | Deprioritize for Chinese-first runtime test |
| B | EK Remastered | current 1.15.34.1 trio | built-in + QYZ deltas = 100% visible for audited trio | 26 | Weapon-route replacement for EA; test with V3 world stack |
| C | Vanilla Weapons Overhaul | 1.0.421 / 1.15.34.1 | author/root Chinese evidence; filelist text mechanism not directly comparable | 85 | Isolated weapon test first; add Barotraumatic/T.S.M second |
| C | Baroverhaul | 1.4.28 / 1.15.34.1 | current root keys fully covered by selected CN patch | 86 | Isolated overhaul test first; then add Barotraumatic/T.S.M/EA selectively |
| C | Combat Overhaul Legacy | 1.2 / 1.15.34.1 | best patch 1280/1310 visible + QYZ 30-key delta; validation pending | 158 | Isolated combat test first; only then add world-content stack |

## What the overlap count means

The count is the number of **new shared active definition identifiers** introduced when the route is layered onto the neutral V3 Workshop stack. It is not itself proof of a crash or semantic incompatibility.

The largest pairwise sources are:

- VWO: T.S.M 42, Barotraumatic 40.
- Baroverhaul: Barotraumatic 39, T.S.M 28, Enhanced Armaments 12.
- COL: Barotraumatic 99, T.S.M 50.
- EK Remastered: mostly Barotraumatic / T.S.M / cross-EK utility identifiers.
- NTCS: only 13, mostly affliction/item names shared with Barotraumatic, T.S.M and Artifacts & Ruins.

Because authors may intentionally replace vanilla definitions, runtime/load-order behavior still decides whether a shared identifier is acceptable.

## Recommended local order

1. Neutral V3.
2. Tier A one at a time.
3. Real Sonar.
4. NTCS isolated from EA, then NTCS + neutral world.
5. EK Remastered as an EA replacement.
6. VWO isolated.
7. Baroverhaul isolated.
8. COL isolated.
9. Only after isolated success, try the high-overlap routes with Barotraumatic/T.S.M.
10. EK Definitive only after its Chinese path is worth the extra maintenance burden.

This order maximizes information gained per restart and minimizes ambiguous failures.
