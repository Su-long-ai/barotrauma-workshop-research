# DDA + VCE ABI Hardening V2

Status: 2026-12-08

## Current runtime failure

Current DDA 0.5.205 depends on VCE 2.1.0. On Barotrauma 1.15.34.1 Windows Dedicated Server the raw VCE package first requests:

`System.Collections.Immutable, Version=9.0.0.0`

The game runtime ships/references Immutable 8.0.0.0.

Injecting official Immutable9 lets VCE advance, after which it throws:

`Field not found: 'Barotrauma.ItemPrefab.tags'.`

## Exact metadata diagnosis

Current game:
- `Barotrauma.ItemPrefab` is in `DedicatedServer.dll` 1.15.34.1.
- private field `tags` still exists.
- field FullName type is `ImmutableHashSet<Identifier>`.
- field type scope is `System.Collections.Immutable, Version=8.0.0.0`.
- public read property `Tags` returns the same logical type.

Workshop VCE server binary:
- exactly seven old direct `ItemPrefab.tags` field operands;
- six `ldfld`, one `stfld`;
- operand field type scope is Immutable 9.0.0.0;
- declaring-type scope is DedicatedServer 1.15.24.0.

A CI-only test made the current exact field public. VCE still raised the same MissingField, proving that private/public visibility alone is not the root cause.

A field-rebind diagnostic rewrites the seven old field operands to the current field identity. Older rebind results are not evidence because the first implementation accidentally rewrote the Linux VCE server DLL while testing Windows. The workflow now selects the Windows server DLL explicitly.

No modified game DLL is a shipping solution.

## Upstream source discovery

Public upstream exists:

`NotAlwaysTrue/Vanilla-Components-Expanded`

Pinned source commit under audit:

`cb4a0fa1fbbb2f5f05ca02627489ca11bd3b030a`

The source contains the exact failing logic:
- `VirtualizedTags.AddToPrefab` reads `itemPrefab.tags`;
- `VirtualizedTags.ApplyPrefabTags` assigns `itemPrefab.tags = ...`;
- the project deliberately builds against publicized Barotrauma reference assemblies;
- assembly attributes include `IgnoresAccessChecksTo`, so private-field access is intentional;
- `References.props` explicitly pins `System.Collections.Immutable 9.0.0`.

Current Barotrauma source comments that prefab tags are immutable after construction, so a compatibility rebuild must be treated as an API migration, not only a visibility patch.

## Preferred successor

1. Rebuild upstream VCE from pinned source with Immutable8 matching the 1.15.34.1 runtime.
2. Record the exact resolved Barotrauma reference-assembly versions.
3. Replace only the ephemeral VCE server binary in CI and rerun DDA isolated.
4. If that passes, build client/server pair and validate the real DDA profile.
5. If the source rebuild still requires semantic tag mutation changes, adapt `VirtualizedTags` in source rather than patching the user's game DLL.

This is now preferred over binary surgery because the upstream source is available.

Evidence:
- `vce_api_probe_v1/RESULT.json`
- `.github/workflows/military_industrial_dda_vce_field_rebind_diag.yml`
- `.github/workflows/military_vce_source_rebuild_v1.yml`
