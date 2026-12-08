# Windows Client Assembly Reference Audit V1

Target: Barotrauma 1.15.34.1 Windows client.

Purpose: pin the exact local assemblies used for probe compilation and prevent stale publicized references from contaminating future client gates.

## Exact game root

The installed game-root assemblies identify the current target:

| Assembly | Assembly version | SHA-256 |
|---|---:|---|
| Barotrauma.dll | 1.15.34.1 | `0ECF82B217E3BA63AB83D4E603755DE0B199C925B2AC8A58466D9E714DF13025` |
| BarotraumaCore.dll | 1.0.0.0 | `10D211D41B371CEED9F4645FABD544A8458BD436E83983B7233CFD5EC8462AA0` |
| 0Harmony.dll | 2.16.0.0 | `F6447E8D528FDD946CCDF00D7BA758797160444D85AD66BB45FCBD2941A7C3B9` |
| MonoGame.Framework.Windows.NetStandard.dll | 3.7.0.0 | `CDDD482F60840129F83065EE44A20702590A41C74AF4605895A73109B8C44D20` |
| XNATypes.dll | 1.0.0.0 | `D9F8B5771371834A6A4BF6DA0279DC71B8FB8E1862526067A5CDCC09A7118A9D` |

Game product revision: `1db88e75e2b0a8a86d7234d05b1cf93a810b7aa1`.

## Stale local Publicized copy

The separate local folder `LocalMods/LuaCsForBarotrauma/Publicized` is **not current**:

- Barotrauma.dll assembly/file version: 1.13.5.0;
- SHA-256: `212AB663229905B6172043F48CE726F85ACF29FDC0047CACEA4C3715027EFA7C`;
- BarotraumaCore.dll SHA-256: `57EEDCC260133A4E46DD6E2B441832C7A957EB66E88DCECEDDD2FC6FC923424E`.

The staged copies under `__V10_STAGE__` and `__V11_STAGE__` were byte-identical to this 1.13.5.0 publicized pair.

Do not use those files for a 1.15.34.1 compile gate. They can create false duplicate-interface/type-resolution errors and can silently validate the wrong API surface.

## LuaCs interface identity

The exact installed Windows client LuaCs assembly is:

- `LuaCsForBarotraumaPluginClient.dll`;
- assembly version 1.0.0.0;
- SHA-256: `99832759EA04164A990CB6320FF47DFA510C55DA7FF0259448204D2846C4C17D`.

Mono.Cecil inspection identifies `Barotrauma.LuaCs.IAssemblyPlugin` in this assembly. The current game-root Barotrauma.dll does not contain that interface.

For current 1.15.34.1 probe compilation, reference:
- game-root Barotrauma.dll and BarotraumaCore.dll;
- exact LuaCs Windows client plugin assembly;
- game-root Harmony, MonoGame and XNATypes assemblies.

Do not combine the stale 1.13.5.0 Publicized Barotrauma.dll with the current LuaCs interface assembly.

## Probe V2 result

`shadow_client_probe_v2/COMPILE_GATE_V2.json` records a successful Release compile against the exact 1.15.34.1 root assembly and exact installed LuaCs client interface:

- 0 compile errors;
- 2 known dependency-version warnings (System.Collections.Immutable and System.Reflection.Metadata 8/9);
- output assembly SHA-256: `B9BDFAA842E9A6C7B279A98830501DC6473D089F29F5ED900CA860F0DA3FCAA3`.

This is compile/API evidence only. The diagnostic package has not been installed or run in Barotrauma.
