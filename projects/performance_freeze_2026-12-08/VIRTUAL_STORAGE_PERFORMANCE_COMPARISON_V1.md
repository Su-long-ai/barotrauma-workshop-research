# Virtual Storage Performance Route — IO Storage vs Item IO Framework V1

Target: Barotrauma 1.15.34.1 collection.

Goal: reduce physical item/entity pressure on very large submarines without turning to a whole-world `Item.Update` scheduler.

## Why this route exists

Large player vessels can accumulate:
- thousands of physical item entities;
- inventory component updates;
- network/entity events;
- fabrication/deconstruction inventory scans;
- save/load object state;
- UI/search overhead.

Virtual storage can attack that bottleneck at the **data-model level**: store many logical items as compact records/counts and materialize fewer physical entities.

This can be globally better than skipping arbitrary `Item.Update`, but only if storage semantics are correct.

## Candidate A — Item IO Framework 2950383008

Workshop package:
- v1.0.0;
- declares Barotrauma 1.15.33.2;
- current public source uses the 1.15 built-in plugin model.

### Architecture

Narrow core:
- custom `ConditionStorage` component;
- Inventory.PutItem Prefix/Postfix;
- Inventory.RemoveItem Prefix/Postfix;
- Inventory.TrySwapping Prefix;
- server-authoritative count sync.

No MapEntity.UpdateAll / Item.Update takeover.

### Strengths

- small Harmony surface;
- saved logical count;
- saved prefab identifier;
- saved shared quality;
- saved shared condition;
- server count authority;
- client drops out-of-order count events;
- one-shot component activation for count sync;
- explicitly suppresses replacement spawning during `Submarine.Unloading`.

### Semantic weakness

A whole virtual stack stores one representative:
- prefab;
- quality;
- condition.

It does not preserve arbitrary per-item state.

Therefore mixed same-prefab items with different:
- condition;
- quality;
- component state;
- contained items;
- unique/mission metadata;

are not transparently represented.

It is best understood as a **homogeneous bulk-resource container technology**, not a universal inventory virtualizer.

### Integration cost

Low-to-medium, because the patch surface is mostly Inventory + the custom storage component.

Main risks:
- declared game version trails target by one patch line;
- multiplayer not sufficiently proven;
- item loss/state normalization if used outside homogeneous resources.

## Candidate B — IO Storage 3646358075

Exact package:
- v2.1.2;
- declares Barotrauma 1.15.34.1;
- client + server managed assemblies;
- no MapEntity.UpdateAll or Item.Update takeover.

### Architecture

Much broader storage virtualization platform.

Exact decompiled package includes:
- Inventory draw/drag/remove/swap/put logic;
- ItemContainer stack size, merge and sort;
- Item.Drop;
- Fabricator.CanBeFabricated / StartFabricating / Fabricate / CancelFabricating / UI input overlay;
- Deconstructor.ProcessItem / linked-container output;
- CargoManager selling;
- CampaignMode.TransferItemsBetweenSubs;
- MineralMission start;
- UpgradeResourceCost checks/consumption;
- MiniMap item search/tooltip;
- virtual stack/terminal services;
- item spawn/flatten/sort/merge services;
- custom client/server `IGameNetwork` messages;
- contained-item serialization helper;
- instance-state detector;
- item variant matching;
- mission-item guards;
- condition helpers.

The exact scan contains:
- 83 concrete patch declarations;
- 119 Harmony-related hits;
- 19 network hits;
- many semantic `return false` branches inside helpers/patches;
- no generic MapEntity.UpdateAll / Item.Update takeover.

### Strengths

Compared with Item IO Framework, the design clearly attempts to preserve much more of Barotrauma's surrounding semantics:
- contained-item serialization;
- condition/state matching;
- item variants;
- mission-item protection;
- campaign submarine transfer;
- selling;
- upgrades/resource consumption;
- fabrication/deconstruction;
- client/server terminal synchronization;
- unload guards.

It is also exact-current for 1.15.34.1.

### Cost

The price of that semantic coverage is a very large integration surface.

It intersects functionality already important to this collection:
- BetterFabricatorUI / fabrication UI and behavior;
- Enhanced Armaments / EK / other large recipe ecosystems;
- deconstruction;
- inventory QoL;
- trading/selling convenience;
- campaign submarine switching;
- mission items;
- minimap/search UI;
- multiplayer inventory events.

A clean startup would be weak evidence because most dangerous interactions are behavioral.

## Direct comparison

| Dimension | Item IO Framework | IO Storage |
|---|---|---|
| Target version | 1.15.33.2 declared | **1.15.34.1 exact** |
| Global UpdateAll/Item.Update takeover | No | No |
| Harmony breadth | **Small** | Large |
| Storage semantics | simple homogeneous stack | richer virtual inventory model |
| Per-item state fidelity | limited | clearly attempts broader serialization/state matching |
| Multiplayer/network | simple count authority, under-proven | broader explicit client/server protocol |
| Fabricator/deconstructor integration | minimal | **deep** |
| Campaign/mission/trade integration | minimal | **deep** |
| Conflict surface with current QOL/content | lower | **much higher** |
| Best role | controlled bulk-resource boxes | full virtual-storage subsystem |
| Default performance stack | No | No |

## Current decision

Neither enters MAIN now.

### Preferred order if physical item count becomes a measured bottleneck

1. Measure the bottleneck first:
   - Item count;
   - Item/update time;
   - entity/network-event pressure;
   - save/load cost;
   - frame/tick p95 under the actual large submarine.

2. If only one or a few bulk-resource stores dominate:
   - prototype **Item IO Framework** on explicitly homogeneous resources;
   - use fixed allow-list containers/items;
   - do not expose mission/weapon/medical/unique items.

3. If broad virtual storage is desired as a gameplay system:
   - evaluate **IO Storage** as a subsystem, not a performance add-on;
   - run a full integration suite before comparing performance.

IO Storage is the stronger architecture for broad storage semantics, but its integration cost is high enough that it should not be added solely because it is current-version.

## IO Storage integration gate

Before promotion, require all of:

### Inventory integrity
- insert/remove/swap/sort/merge;
- mixed condition and quality;
- items with contained items;
- stateful equipment;
- stack-size variations;
- save -> reload -> compare logical and physical counts.

### Manufacturing
- BetterFabricatorUI enabled;
- Enhanced Armaments/EK recipe set;
- fabricate from virtual resources;
- cancel fabrication;
- deconstruct to linked virtual storage;
- no duplicate or lost resources.

### Campaign/economy
- sell virtualized items;
- upgrade resource consumption;
- switch/transfer submarine;
- save and reload campaign;
- mission item protection.

### Multiplayer
- host + client simultaneous inventory operations;
- delayed/out-of-order events;
- reconnect;
- round transition;
- no unconfirmed entity-event growth.

### Performance
- same submarine/save/item corpus;
- physical-entity count before/after;
- Item/update + server tick/frame p95;
- network/event rate;
- save/load time;
- memory.

Only promote if the measured gain is meaningful enough to justify the extra compatibility surface.

## Freeze relevance

Neither storage candidate is linked to the previous complete freeze.

If later enabled, storage integrity failures and client/server event storms are separate failure classes and must not be retroactively conflated with the old F0 freeze.
