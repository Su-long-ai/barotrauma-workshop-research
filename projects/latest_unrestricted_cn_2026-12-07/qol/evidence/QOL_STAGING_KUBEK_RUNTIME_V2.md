# QOL recommended staging + Kubek 3.5.5 runtime / patch graph V2

GitHub Actions **47986240136 — PASS**.

Tested commit: `f68d6583065d2e2d664ce668e0a2bfc25217ab3c`.

Artifact:
- name: `qol-staging-runtime`
- ID: **16134812298**
- SHA-256: `94dca7881525f573d6858cc1c9fd931d6dc88cf16235cb9a62c2f7002bd18d62`

This is the current replacement for the historical Kubek 3.5.4 runtime evidence.

## Current Kubek root

Workshop 3822006749 is **Kubek 3.5.5 / game 1.15.34.1**.

QOL uses `QYZ Kubek CN Full 3.5.5`:
- root text keys: 309
- support keys: 309/309
- missing: 0
- retired: 0
- placeholder errors: 0
- support package code: none

## Runtime results

| Variant | Server started | True round start | Compile/package errors | Start rejections | Result |
|---|---:|---:|---:|---:|---|
| QOL_STAGING_RECOMMENDED_V1 | yes | yes | 0 | 0 | PASS |
| QOL_STAGING_KUBEK_V1 | yes | yes | 0 | 0 | PASS |
| MISSING_NO_QOL_V1 | yes | yes | 0 | 0 | PASS |

All three emitted a real `Round started.` signal on Barotrauma 1.15.34.1.

This closes current package/dependency/server-start/round-start compatibility for recommended QOL, recommended QOL + Kubek **3.5.5**, and Missing No.

It does not replace Windows-client semantic acceptance for More Orders × Kubek, HUD/input behavior or Missing No fail-soft reproduction.

## Exact patch-target graph

The same run downloaded the current root union, decompiled supported DLLs with ILSpy, parsed shipped C#/Lua and built an exact target graph for 16 high-value client/performance/AI roots.

Summary:
- scanned roots: **16**
- unique parsed method targets: **209**
- shared exact method targets across different Workshop roots: **3**
- shared Lua `Hook.Add` events across different roots: **3**

### Shared exact method targets

1. **GameMain::Update**
   - 3623124595 Enhanced Loading
   - 3848036735 Barotrauma Performance & Anti-Rubberband

2. **GameScreen::Draw**
   - 3621263586 Shadow Culling
   - 3848036735 Barotrauma Performance & Anti-Rubberband

3. **GameSession::EndRound**
   - 3157899228 Remove GUI Window Position Restrictions
   - 3848036735 Barotrauma Performance & Anti-Rubberband

The third overlap is especially relevant to freeze/end-round hardening: Remove GUI is a near-MAIN QOL candidate but shares an exact lifecycle target with the performance baseline. It stays client-gated and must be included in end-round/restart stress rather than being promoted from static cleanliness alone.

### Shared Lua events

- **item.removed**
  - 3748775860 QoL - Medical Icons
  - 3822006749 Kubek 3.5.5

- **stop**
  - 3748775860 QoL - Medical Icons
  - 3822006749 Kubek 3.5.5

- **think**
  - 3413495302 Press-R-to-Reload
  - 3822006749 Kubek 3.5.5

These are event-coexistence points, not exact patch-target conflicts. They remain behavioral/performance stress items in the Kubek client profile.

## Lifecycle / hot-path highlights

Relevant parsed current targets include:
- BetterHealthUI: `CharacterHealth::Update`
- ConditionBars fixed: `InteractionLabelManager::DrawLabelForItem`
- QuickInventoryKeys: `Update`, `UpdateSlot`
- Press R: `ControlLocalPlayer`
- Missing No: `ClientEntityEventManager::Read`, `GameClient::ReportError`, `GameServer::HandleClientError`
- Kubek: `HumanAIController::Update`, `SinglePlayerCampaign::Start` and broad AI objective methods
- Remove GUI: `GameSession::EndRound`, `GameSession::LoadPreviousSave`, `Sonar::CreateGUI`, `Steering::CreateGUI`
- Performance & Anti-Rubberband: `GameMain::Update/Draw`, `GameScreen::Update/Draw`, `GameServer::Update`, `GameSession::EndRound`, `ItemContainer::Update`, `PhysicsBody::Update`, `LightComponent::Update` and other hot paths
- Enhanced Loading: `GameMain::Update` and `GameServer::Update`
- Shadow Culling: `GameScreen::Draw` / character-structure draw surfaces

## Route implications

- Kubek 3.5.5 is the only current Kubek binding; 3.5.4 evidence remains historical.
- Recommended staging remains structurally/server-compatible with Kubek 3.5.5.
- Remove GUI cannot be called MAIN until Windows client end-round/load/restart stress closes the exact `GameSession::EndRound` overlap.
- Medical Icons and Press R remain eligible, but Kubek combined acceptance must include their shared event/update cadence.
- No new shared exact target was found between More Orders and Kubek; their remaining risk is semantic order/AI interaction, not a parsed exact Harmony/Lua method collision.

This graph is a source/decompile map, not proof of patch order correctness. Runtime/client behavior still controls promotion.
