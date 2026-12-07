# DDA / VCE runtime blocker diagnostic V1

## Reproduction

Fresh Windows GitHub Actions runner, current Barotrauma Dedicated Server 1.15.34.1, current Workshop payloads:
- LuaCsForBarotrauma 2559634234
- Vanilla_Components_Expanded 3606054332
- GunsmithFramework 3827696145
- Deep Diving Armory 3159849099
- DDA Supporter Pack 3847821021

The normal DDA isolated profile fails when VCE loads because its current Windows server assembly references `System.Collections.Immutable, Version=9.0.0.0`, which is not supplied/resolved by the fresh server environment.

## Controlled diagnostic

A dedicated test workflow injected the official NuGet `System.Collections.Immutable 9.0.0` net8 assembly into both the server root and next to `VanillaComponentsExpandedServer.dll`.

Result:
- the original missing-`System.Collections.Immutable` error disappears;
- the server reaches `Server started`;
- VCE then throws a second material exception:
  `Field not found: 'Barotrauma.ItemPrefab.tags'.`

This proves the missing assembly was real but **not the only blocker**. The current VCE 2.1.0 binary is also compiled against a Barotrauma API shape that does not match the current 1.15.34.1 server.

## Decision

DDA remains `HOLD_RUNTIME_BLOCKED` for the 1.15.34.1 collection.

Do not ship the diagnostic DLL injection as a user fix. Even with that injection, the VCE plugin still fails. A proper promotion path requires a VCE build targeting the current Barotrauma API (or an upstream-compatible replacement), followed by DDA isolated runtime, EA+DDA runtime, and explicit resolution of the seven shared EA/DDA Job Override targets plus DDA's broader location/outpost/job overrides.
