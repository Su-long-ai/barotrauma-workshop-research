# QYZ TSM Guanwai CN Runtime 1.0

Target Workshop: 2852411866 — T.S.M MISSIONS-问君此去几时还

Target submarine: `【TSM】重型火力支援舰 '关外'`

Scope is intentionally narrow: this package changes only exact `ItemLabel.Text` literals on the named submarine at runtime. It does not modify submarine files, wiring, components, weapons, balance, AI, recipes, or save data.

Mappings:

- `[AMMUNITION]` → `【弹药】`
- `battery indicator` → `电池指示器`
- `Large Turrets` → `大型炮塔`

The Lua hook runs on `roundStart` and `item.created`, and logs the number of labels replaced on round start so the cloud runtime gate can prove that the patch actually executed.
