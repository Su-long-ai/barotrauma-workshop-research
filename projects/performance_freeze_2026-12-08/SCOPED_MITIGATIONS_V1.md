# Scoped Performance Mitigations V1

Target: Barotrauma 1.15.34.1.

Broad runtime rewrites are not the only way to gain performance. When a bottleneck is localized, a scoped mitigation can preserve more vanilla semantics and reduce conflict surface.

## Item IO Framework

Workshop candidate: 2950383008.
Exact downloaded package: 1.0.0, declares gameversion 1.15.33.2. It is therefore not runtime-cleared for 1.15.34.1 despite the current source migration.
Current source: shangjiaxuan/Barotrauma-Item-IO-Framework-Mod, default branch itemcomponent, latest inspected migration commit ba301de414f1f5ecb48a33998a0427e38eb3fc7f (2026-11-27).

### Mechanism

The current source has moved to the built-in plugin framework:
- IBarotraumaPlugin;
- IItemComponentRegistrar;
- IHarmonyProvider;
- ISimpleHookService;
- plugin-owned Harmony/hook lifetime.

Its ConditionStorage component represents many stored items as a server-authoritative virtual count while preserving only a bounded number of real inventory entities.

The current implementation:
- synchronizes count through the game's item-component network event path;
- caches the ItemContainer reference;
- removes excess real entities through Entity.Spawner and increments a virtual count;
- spawns back a bounded number when items are withdrawn;
- patches Inventory.PutItem / RemoveItem / TrySwapping rather than MapEntity.UpdateAll;
- explicitly checks Submarine.Unloading in the RemoveItem patch to avoid spawning replacement items while a submarine is being unloaded.

### Performance value

For submarines/modpacks whose dominant Item.Update / entity-event cost comes from thousands of physically represented stored items, reducing live entity count attacks the source of the workload instead of accelerating every global update loop.

This makes it a potentially high-value scoped alternative to:
- Item.Update throttlers;
- MapEntity.UpdateAll replacements;
- broad entity-disable-distance logic.

### Risk

The optimization changes storage/save/network semantics, so its primary risk is correctness rather than hotloop deadlock:
- count persistence across save/load;
- server-authoritative sync under latency/reconnect;
- moving full containers between inventories;
- submarine unload/reload;
- deconstruction/selling/dropping containers;
- content-package removal or migration;
- item quality/condition preservation.

It therefore needs a save-integrity profile, not just an FPS benchmark.

## IO Storage 2.1.2

Exact Workshop package is current for 1.15.34.1 and does not take over MapEntity.UpdateAll or Item.Update.

However, its exact package has a broad Harmony and network/storage/UI surface. Treat it as the same architectural class as Item IO Framework: entity-count/storage virtualization, not a generic performance patch.

The correct comparison is:
- S00 vanilla storage with a fixed large item population;
- S01 Item IO Framework;
- S02 IO Storage;
- same item types/counts/container topology;
- compare active entity count, Item.Update time, entity-event pressure, save size/load time and correctness.

Do not stack both storage-virtualization frameworks by default.

## DynamicEuropa Optimized 2

Workshop candidate: 3430063294.
Exact downloaded package: 1.0.7, declares gameversion 1.11.5.0. Keep HOLD unless the DynamicEuropa route proves runtime compatibility or a current successor is found.

This is a domain-specific mitigation for DynamicEuropa's outposts, reducing/capping human population rather than changing engine scheduling.

If DynamicEuropa is selected by the world-content route, compare:
- identical outpost seed/location;
- default DynamicEuropa population;
- optimized population cap;
- server update time;
- character AI/update cost;
- mission/NPC availability correctness.

It should never be promoted globally when DynamicEuropa is absent.

## Decision rule

Prefer the narrowest candidate that pays the measured cost:

- render bottleneck -> Shadow Culling;
- loading/generation bottleneck -> Enhanced Loading;
- network/event bottleneck -> Rebound Guard or a narrower network alternative;
- excessive stored-item/entity count -> one storage virtualization route;
- DynamicEuropa outpost NPC cost -> DynamicEuropa-specific cap;
- only if no scoped mechanism is sufficient should a fork-level/runtime scheduler route be considered.

This policy is performance-driven, not risk-avoidance for its own sake: scoped changes often preserve more compatibility while attacking the same dominant cost more directly.
