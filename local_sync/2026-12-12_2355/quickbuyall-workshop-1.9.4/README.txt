QYZ Quick Buy All 1.9.4

Smart station logistics for Barotrauma 1.15.38.1.

1.9.4 hot-reload architecture
- The package now has a small permanent Loader plus a separately unloadable Runtime.
- The Loader uses Barotrauma's own PluginLoader/AssemblyLoadContext lifecycle.
- Runtime unload calls Dispose, unregisters the F8 hook and every Runtime console command, then the game's plugin data/load context is released.
- A staged update named bin/QuickBuyAll_Runtime.next.dll can be activated with buyhotreload (alias buyreload).
- The Loader also watches hotreload.request in its own package directory, so development updates can be triggered without switching the game to the foreground.
- Failed replacement loads automatically restore bin/QuickBuyAll_Runtime.previous.dll and reload the known-good Runtime.
- buyhotstatus reports active/staged versions and Runtime load state.
- The Loader checks Barotrauma's unloaded-plugin state after GC and reports whether the old Runtime context was collected.
- Loader changes themselves still require a normal plugin/game reload. Once 1.9.4 is loaded, future Runtime-only changes can hot-reload.

1.9.3+ logistics behavior retained
- Equipment/capability-family demand instead of independent large targets for every SKU.
- Ammo demand follows actual compatible current turret/loaders and carried ranged weapons using the game's CanBeContained rules.
- Ammo for uninstalled weapon families is not auto-stockpiled.
- Medical variants share family targets for blood loss, bleeding, stabilization, infection, husk treatment and analgesia.
- Reactor fuel variants share one reactor-fuel family.
- Materials/utility/misc items have no unconditional per-SKU stockpile; observed consumption grows demand.
- Manual targets override automatic family caps.
- Real submarine entity count remains the performance guard while portable inventory alone counts as logistics stock.
- Protected HOLD remains for blueprints, story items, poisons, recreational and decorative items.
- Exact-native-prefix safe auto-sell remains enabled.
- Craft, deconstruct and compress remain recommendation-only. No automatic crafting.

Upgrade note
A one-time normal reload is needed to move from 1.9.3 or earlier to the 1.9.4 Loader+Runtime layout. After that, Runtime-only logic updates can use the hot-reload path.