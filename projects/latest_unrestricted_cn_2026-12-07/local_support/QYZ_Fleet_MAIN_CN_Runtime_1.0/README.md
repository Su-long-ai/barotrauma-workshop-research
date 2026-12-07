# QYZ Fleet MAIN CN Runtime 1.0

Target: the current `final_complete` FLEET MAIN selection on Barotrauma 1.15.34.1.

This narrow LuaCs support layer translates the remaining high-confidence player-visible `ItemLabel.Text` literals found by the fresh all-field selected-vessel audit for exactly three current MAIN vessels:

- 双鱼座~Pisces: 4 literals.
- 【TSM】重型火力支援舰 '关外': 3 literals.
- Typhoon-Is-C -100th-: 15 literals.

Total mapped literals: 22.

The package does not alter weapons, hulls, wiring, reactor logic, AI, balance, items, recipes or submarine files. It patches exact label text only on the three exact selected submarine names, at item creation and round start.

This is deliberately narrower than translating every submarine variant in the corresponding Workshop packages. The global FLEET route only needs the selected MAIN vessels closed; other variants remain independently reviewable.
