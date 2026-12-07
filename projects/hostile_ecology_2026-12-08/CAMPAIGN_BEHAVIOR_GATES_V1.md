# Hostile Ecology Campaign Behavior Gates V1

Target: Barotrauma 1.15.34.1

Startup gates are deliberately separated from campaign-state gates. The candidates below already proved that they can reach Windows server startup; their remaining risk is silent state corruption or reward/mission interaction.

## Fake Mission — 3844806077

Current Windows state: baseline + Kubek startup PASS.

The package has only five top-level content definitions but a much larger C# integration surface. Exact method targets include:

### Mission issuance / persistence
- `CampaignMode.AddExtraMissions`
- `Location.AddMission`
- `Location.LoadMissions`
- `Location.InstantiateLoadedMissions`
- `Location.Save`
- `MissionAction.Update`

### Mission lifecycle
- `Mission.Start`
- `Mission.Update`
- `Mission.End`
- `Mission.ApplyActionsOnComplete`
- `BeaconMission.DetermineCompleted`

### Reward / reputation
- `Mission.GetBaseReward`
- `Mission.GetFinalReward`
- `Mission.GetReputationRewardText`

### Round / server synchronization
- `GameMode.Start`
- `GameSession.Update`
- `GameSession.EndRound`
- `GameServer.SendStartMessage`
- `GameServer.SendRoundStartFinalize`
- `GameServer.WriteRoundStartFinalize`
- `GameServer.DisconnectClient`

### World / selection / IDs
- `Map.SelectLocation`
- `CampaignUI.SelectLocation`
- `Entity.DetermineID`
- `Submarine.DetermineID`

### Intrigue-specific cargo and UI hooks
- `CargoMission.InitItems`
- `Inventory.PutItem`
- `Deconstructor.ProcessItem`
- `Map.DrawConnection`
- `Sonar.DrawMarker`

Because this surface is broad, a good test is a short deterministic lifecycle, not a long generic soak:

1. Start a fresh campaign and record starting faction reputations.
2. Generate the mission board twice and verify intrigue offers do not duplicate across refresh/load.
3. Accept one normal vanilla mission plus one intrigue/fake contract.
4. Save, reload, and verify both mission identities and rewards persist exactly once.
5. Start the round and verify both clients/server receive one consistent start/finalize state.
6. Exercise the intrigue event branch (trap / rescue / faction fight as available).
7. End the round once successfully and once through a failure/abort path.
8. Compare final credits and faction reputation against the mission UI receipt.
9. Save/reload again; no second reward, missing mission, duplicate beacon, or stale NPC interaction may appear.

Until this lifecycle passes, Fake Mission remains OPTIONAL despite clean startup.

## Time of Sins — 3776732396

Current Windows state: dependency-complete isolated startup PASS.

This route is a faction-war alternative, not a default additive layer yet. Its next gate is:
- package-level collision matrix against current T.S.M / pirate / mission ecosystem;
- one isolated campaign with faction-war mission issuance and completion;
- save/reload across a faction-state change;
- only then compare against Fake Mission / Enhanced Pirates for functional duplication.

## Better Submarine Upgrades — 3786423733

Current Windows state: baseline + Kubek startup PASS.

This package should be tested as support for a harder enemy ecosystem, not as an independent content layer:
- verify player and enemy upgrade synchronization on the same campaign;
- verify enemy sight/scaling does not double-apply with Enhanced Pirates numeric scaling;
- compare one enemy sub before/after enabling the package;
- check round transition for repeated multipliers.

## Anomalous Artefacts — 3169653196

Current Windows state: baseline + Kubek startup PASS.

Pure-content risk is concentrated in content flow:
- wreck/ruin generation;
- anomaly spawner activation;
- mission/prefab lookup;
- loot and affliction cleanup on round end;
- localized presentation.

No code-patch conflict is currently indicated.
