using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Items.Components;
using Barotrauma.Networking;
using Barotrauma.Plugins;

[assembly: AssemblyTitle("QYZ IO Storage AI Cache Dedicated Probe")]
[assembly: AssemblyVersion("0.1.0")]
[assembly: AssemblyFileVersion("0.1.0")]
[assembly: AssemblyCompany("OpenAI")]
[assembly: AssemblyMetadata("Authors", "OpenAI")]
[assembly: AssemblyMetadata("GameVersion", "1.15.38.1")]

namespace QYZ.QuickBuyAll.AICacheProbe
{
    public sealed class IOStorageAICacheProbePlugin : IBarotraumaPlugin
    {
        private enum Phase
        {
            WaitingLobby,
            WaitingRound,
            WaitingBots,
            SpawningBoxes,
            WaitingVirtualization,
            IssuingDemands,
            WaitingBotsTake,
            IssuingTagDemand,
            WaitingTagDemand,
            IssuingMultiDemand,
            WaitingMultiDemand,
            IssuingFilterReject,
            WaitingFilterReject,
            IssuingConditionReject,
            WaitingConditionReject,
            IssuingUnsupportedDemand,
            WaitingUnsupportedDemand,
            WaitingLeaseRestore,
            Passed,
            Failed
        }

        private const int TargetBotCount = 4;
        private const int BoxCount = 50;
        private const int UnitsPerBox = 1000;
        private const long ExpectedLogicalUnits = (long)BoxCount * UnitsPerBox;
        private const string ResultPath = "LocalMods/QYZ_QBA_AICacheProbe/result.json";
        private const string BridgeMetricsPath = "LocalMods/QYZ_QBA_AICache/cache_metrics.json";

        private ISimpleHookService hooks;
        private Phase phase = Phase.WaitingLobby;
        private float phaseSeconds;
        private bool roundSeen;
        private int baseItemCount;
        private int spawnCallbacks;
        private int seededBoxes;
        private readonly List<Item> boxes = new List<Item>();
        private readonly List<ProbeManagerRef> managers = new List<ProbeManagerRef>();
        private readonly ProbeIOStorageApi io = new ProbeIOStorageApi();
        private readonly List<Character> testBots = new List<Character>();
        private readonly Dictionary<ushort, int> botSteelBefore = new Dictionary<ushort, int>();
        private readonly ProbeResult result = new ProbeResult();
        private ItemPrefab boxPrefab;
        private ItemPrefab steelPrefab;
        private string failure = "";

        private int tagSteelBefore;
        private int multiSteelBefore;
        private int filterSteelBefore;
        private int conditionSteelBefore;
        private long scenarioPrefetchBase;
        private long scenarioConsumeBase;
        private long scenarioRestoreBase;
        private long scenarioRollbackBase;
        private long scenarioBlockedBase;
        private long scenarioConditionRejectBase;
        private long scenarioUnsupportedBase;

        public void Init()
        {
            hooks = PluginServiceProvider.GetService<ISimpleHookService>();
            hooks.RegisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate);
            WriteResult("RUNNING");
        }

        public void OnContentLoaded()
        {
            try
            {
                io.TryInitialize();
                result.IoStorageAssemblyLoaded = io.Available;
                TryResolveRequiredPrefabs();
            }
            catch (Exception ex)
            {
                result.LastPrefabResolveError = ex.GetBaseException().Message;
            }
        }

        private bool TryResolveRequiredPrefabs()
        {
            if (boxPrefab == null)
            {
                boxPrefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
                    string.Equals(p.Identifier.ToString(), "itemstoragebox", StringComparison.OrdinalIgnoreCase));
            }
            if (steelPrefab == null)
            {
                steelPrefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
                    string.Equals(p.Identifier.ToString(), "steel", StringComparison.OrdinalIgnoreCase));
            }

            result.BoxPrefabFound = boxPrefab != null;
            result.SteelPrefabFound = steelPrefab != null;
            return boxPrefab != null && steelPrefab != null;
        }

        private void OnPreUpdate(float deltaTime)
        {
            if (phase == Phase.Passed || phase == Phase.Failed) { return; }

            phaseSeconds += Math.Max(0f, deltaTime);
            try
            {
                switch (phase)
                {
                    case Phase.WaitingLobby:
                        TickLobby();
                        break;
                    case Phase.WaitingRound:
                        TickWaitingRound();
                        break;
                    case Phase.WaitingBots:
                        TickWaitingBots();
                        break;
                    case Phase.SpawningBoxes:
                        TickSpawningBoxes();
                        break;
                    case Phase.WaitingVirtualization:
                        TickWaitingVirtualization();
                        break;
                    case Phase.IssuingDemands:
                        IssueDemands();
                        break;
                    case Phase.WaitingBotsTake:
                        TickWaitingBotsTake();
                        break;
                    case Phase.IssuingTagDemand:
                        IssueTagDemand();
                        break;
                    case Phase.WaitingTagDemand:
                        TickWaitingTagDemand();
                        break;
                    case Phase.IssuingMultiDemand:
                        IssueMultiDemand();
                        break;
                    case Phase.WaitingMultiDemand:
                        TickWaitingMultiDemand();
                        break;
                    case Phase.IssuingFilterReject:
                        IssueFilterReject();
                        break;
                    case Phase.WaitingFilterReject:
                        TickWaitingFilterReject();
                        break;
                    case Phase.IssuingConditionReject:
                        IssueConditionReject();
                        break;
                    case Phase.WaitingConditionReject:
                        TickWaitingConditionReject();
                        break;
                    case Phase.IssuingUnsupportedDemand:
                        IssueUnsupportedDemand();
                        break;
                    case Phase.WaitingUnsupportedDemand:
                        TickWaitingUnsupportedDemand();
                        break;
                    case Phase.WaitingLeaseRestore:
                        TickWaitingLeaseRestore();
                        break;
                }
            }
            catch (Exception ex)
            {
                Fail(phase + ":" + ex.GetBaseException().GetType().Name + ":" +
                     ex.GetBaseException().Message);
            }
        }

        private void TickLobby()
        {
            if (!TryResolveRequiredPrefabs())
            {
                if (phaseSeconds > 30f)
                {
                    Fail("required prefab missing after content settle: ItemStorageBox=" +
                         (boxPrefab != null) + ", steel=" + (steelPrefab != null));
                }
                return;
            }

            if (GameMain.Server == null || Screen.Selected != GameMain.NetLobbyScreen)
            {
                if (phaseSeconds > 90f) { Fail("lobby-not-reached"); }
                return;
            }
            if (phaseSeconds < 2f) { return; }

            GameMain.NetLobbyScreen.SetBotSpawnMode(BotSpawnMode.Normal);
            GameMain.NetLobbyScreen.SetBotCount(TargetBotCount);

            SubmarineInfo selected = SubmarineInfo.SavedSubmarines.FirstOrDefault(info =>
                info != null && string.Equals(info.Name, "Barsuk", StringComparison.OrdinalIgnoreCase))
                ?? SubmarineInfo.SavedSubmarines.FirstOrDefault(info => info != null);
            if (selected == null)
            {
                Fail("no-selectable-submarine");
                return;
            }

            GameMain.NetLobbyScreen.SelectedSub = selected;
            result.SelectedSubmarine = selected.Name;
            GameMain.Server.TryStartGame();
            SetPhase(Phase.WaitingRound);
        }

        private void TickWaitingRound()
        {
            bool inRound = false;
            try { inRound = Screen.Selected == GameMain.GameScreen && Submarine.MainSub != null; }
            catch { }

            if (!inRound)
            {
                if (phaseSeconds > 150f) { Fail("round-not-started"); }
                return;
            }

            roundSeen = true;
            baseItemCount = Item.ItemList.Count;
            result.BaseRealItemCount = baseItemCount;
            SetPhase(Phase.WaitingBots);
        }

        private void TickWaitingBots()
        {
            testBots.Clear();
            testBots.AddRange(Character.CharacterList.Where(c =>
                c != null && !c.IsDead && c.IsBot &&
                c.TeamID == CharacterTeamType.Team1 &&
                c.AIController is HumanAIController).Take(TargetBotCount));

            result.BotsObserved = testBots.Count;
            if (testBots.Count < TargetBotCount)
            {
                if (phaseSeconds > 40f)
                {
                    Fail("not-enough-bots:" + testBots.Count);
                }
                return;
            }

            foreach (Character bot in testBots)
            {
                botSteelBefore[bot.ID] = CountSteel(bot);
            }
            SetPhase(Phase.SpawningBoxes);
            SpawnStressBoxes();
        }

        private void SpawnStressBoxes()
        {
            if (Entity.Spawner == null || Submarine.MainSub == null)
            {
                Fail("entity-spawner-or-main-sub-missing");
                return;
            }

            Character anchor = testBots[0];
            for (int i = 0; i < BoxCount; i++)
            {
                int boxIndex = i;
                var position = anchor.WorldPosition;
                position.X += (boxIndex % 10) * 25f;
                position.Y += (boxIndex / 10) * 20f;

                Entity.Spawner.AddItemToSpawnQueue(
                    boxPrefab,
                    position,
                    Submarine.MainSub,
                    onSpawned: item =>
                    {
                        spawnCallbacks++;
                        if (item == null || item.Removed) { return; }
                        boxes.Add(item);

                        io.TryInitialize();
                        result.IoStorageAssemblyLoaded = io.Available;
                        object manager = io.FindManager(item);
                        if (manager == null) { return; }
                        managers.Add(new ProbeManagerRef { Box = item, Manager = manager });

                        bool ok = io.TryRestoreVirtualCount(
                            manager,
                            0,
                            UnitsPerBox,
                            steelPrefab.Identifier,
                            100f,
                            0,
                            "QYZCacheProbeSeed",
                            "QYZIOStorageAICacheProbe.cs");
                        if (ok) { seededBoxes++; }
                    });
            }
        }

        private void TickSpawningBoxes()
        {
            result.SpawnCallbacks = spawnCallbacks;
            result.SeededBoxes = seededBoxes;

            if (spawnCallbacks >= BoxCount)
            {
                if (seededBoxes != BoxCount || managers.Count != BoxCount)
                {
                    Fail("box-seed-incomplete callbacks=" + spawnCallbacks +
                         " seeded=" + seededBoxes + " managers=" + managers.Count);
                    return;
                }
                SetPhase(Phase.WaitingVirtualization);
                return;
            }

            if (phaseSeconds > 30f)
            {
                Fail("box-spawn-timeout callbacks=" + spawnCallbacks);
            }
        }

        private void TickWaitingVirtualization()
        {
            InventorySnapshot snapshot = CaptureInventorySnapshot();
            result.LogicalUnitsBeforeDemand = snapshot.TotalUnits;
            result.VirtualUnitsBeforeDemand = snapshot.VirtualUnits;
            result.PhysicalSteelBeforeDemand = snapshot.PhysicalUnits;
            result.RealItemCountAfterStress = Item.ItemList.Count;
            result.RealItemGrowthForStress = Item.ItemList.Count - baseItemCount;
            result.MaxPhysicalSteelObserved = Math.Max(
                result.MaxPhysicalSteelObserved, snapshot.PhysicalUnits);

            // Give IO Storage enough frames to turn each virtual slot into a bounded
            // physical working set. Requiring virtual > 49k proves we did not
            // accidentally instantiate a large fraction of the 50k logical stock.
            if (snapshot.TotalUnits == ExpectedLogicalUnits &&
                snapshot.VirtualUnits >= 49_750 &&
                snapshot.PhysicalUnits <= 250 &&
                phaseSeconds >= 2.0f)
            {
                result.StressEntityBoundPassed =
                    result.RealItemGrowthForStress < 400 && snapshot.PhysicalUnits <= 250;
                if (!result.StressEntityBoundPassed)
                {
                    Fail("real-entity-bound-exceeded growth=" + result.RealItemGrowthForStress +
                         " physical=" + snapshot.PhysicalUnits);
                    return;
                }
                SetPhase(Phase.IssuingDemands);
                return;
            }

            if (phaseSeconds > 20f)
            {
                Fail("virtualization-not-stable total=" + snapshot.TotalUnits +
                     " virtual=" + snapshot.VirtualUnits +
                     " physical=" + snapshot.PhysicalUnits);
            }
        }

        private void IssueDemands()
        {
            int issued = 0;
            foreach (Character bot in testBots)
            {
                if (bot == null || bot.IsDead || !(bot.AIController is HumanAIController ai))
                {
                    continue;
                }

                AIObjectiveManager om = ai.ObjectiveManager;
                var objective = new AIObjectiveGetItem(
                    bot,
                    steelPrefab.Identifier,
                    om,
                    equip: false,
                    checkInventory: true,
                    priorityModifier: 1f,
                    spawnItemIfNotFound: false)
                {
                    BasePriority = AIObjectiveManager.MaxObjectivePriority
                };
                om.AddObjective(objective);
                om.WaitTimer = 0f;
                om.SortObjectives();
                issued++;
            }

            result.DemandsIssued = issued;
            if (issued != TargetBotCount)
            {
                Fail("failed-to-issue-all-demands:" + issued);
                return;
            }

            SetPhase(Phase.WaitingBotsTake);
        }

        private void TickWaitingBotsTake()
        {
            int satisfied = 0;
            foreach (Character bot in testBots)
            {
                int before = botSteelBefore.TryGetValue(bot.ID, out int value) ? value : 0;
                if (CountSteel(bot) > before) { satisfied++; }
            }
            result.BotsSatisfied = satisfied;

            InventorySnapshot snapshot = CaptureInventorySnapshot();
            result.MaxPhysicalSteelObserved = Math.Max(
                result.MaxPhysicalSteelObserved, snapshot.PhysicalUnits);
            result.PeakRealItemCount = Math.Max(result.PeakRealItemCount, Item.ItemList.Count);

            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);

            if (satisfied >= TargetBotCount &&
                bridge.GetItemObjectives > 0 &&
                bridge.VirtualDemandMatches > 0 &&
                bridge.PrefetchSucceeded >= TargetBotCount &&
                bridge.PrefetchVirtualConsumed >= TargetBotCount &&
                bridge.PrefetchRestoreFailures == 0)
            {
                result.AiDemandBridgePassed = true;
                result.LogicalUnitsAfterBots = snapshot.TotalUnits + CountBotHeldStressSteel();
                if (result.LogicalUnitsAfterBots != ExpectedLogicalUnits)
                {
                    Fail("conservation-after-bots expected=" + ExpectedLogicalUnits +
                         " got=" + result.LogicalUnitsAfterBots);
                    return;
                }
                SetPhase(Phase.IssuingTagDemand);
                return;
            }

            if (phaseSeconds > 25f)
            {
                Fail("ai-demand-timeout satisfied=" + satisfied +
                     " bridgeGet=" + bridge.GetItemObjectives +
                     " bridgeMatch=" + bridge.VirtualDemandMatches +
                     " prefetched=" + bridge.PrefetchSucceeded +
                     " consumed=" + bridge.PrefetchVirtualConsumed);
            }
        }


        private void SnapshotScenarioMetrics()
        {
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);
            scenarioPrefetchBase = bridge.PrefetchSucceeded;
            scenarioConsumeBase = bridge.PrefetchVirtualConsumed;
            scenarioRestoreBase = bridge.PrefetchVirtualRestored;
            scenarioRollbackBase = bridge.PrefetchValidationRollbacks;
            scenarioBlockedBase = bridge.PrefetchObjectiveBlockedAfterValidation;
            scenarioConditionRejectBase = bridge.PrefetchConditionRejected;
            scenarioUnsupportedBase = bridge.PrefetchUnsupportedObjective;
        }

        private AIObjectiveManager GetObjectiveManager(Character bot)
            => (bot?.AIController as HumanAIController)?.ObjectiveManager;

        private void AddHighPriorityObjective(
            Character bot,
            AIObjectiveGetItem objective)
        {
            AIObjectiveManager om = GetObjectiveManager(bot);
            if (om == null || objective == null)
            {
                throw new InvalidOperationException("missing objective manager");
            }
            objective.BasePriority = AIObjectiveManager.MaxObjectivePriority;
            om.AddObjective(objective);
            om.WaitTimer = 0f;
            om.SortObjectives();
        }

        private void IssueTagDemand()
        {
            Character bot = testBots[0];
            tagSteelBefore = CountSteel(bot);
            SnapshotScenarioMetrics();

            AIObjectiveManager om = GetObjectiveManager(bot);
            var objective = new AIObjectiveGetItem(
                bot,
                "alloymaterial".ToIdentifier(),
                om,
                equip: false,
                checkInventory: true,
                priorityModifier: 1f,
                spawnItemIfNotFound: false)
            {
                ItemCount = tagSteelBefore + 1,
                ItemFilter = item =>
                    item != null &&
                    item.Prefab.Identifier == steelPrefab.Identifier
            };
            AddHighPriorityObjective(bot, objective);
            result.TagDemandIssued = true;
            SetPhase(Phase.WaitingTagDemand);
        }

        private void TickWaitingTagDemand()
        {
            Character bot = testBots[0];
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);

            if (CountSteel(bot) >= tagSteelBefore + 1 &&
                bridge.PrefetchSucceeded >= scenarioPrefetchBase + 1 &&
                bridge.PrefetchVirtualConsumed >= scenarioConsumeBase + 1)
            {
                result.TagDemandPassed = true;
                if (!CheckConservation("tag")) { return; }
                SetPhase(Phase.IssuingMultiDemand);
                return;
            }

            if (phaseSeconds > 15f)
            {
                Fail("tag-demand-timeout steel=" + CountSteel(bot) +
                     " before=" + tagSteelBefore +
                     " prefetchedDelta=" +
                     (bridge.PrefetchSucceeded - scenarioPrefetchBase));
            }
        }

        private void IssueMultiDemand()
        {
            Character bot = testBots[1];
            multiSteelBefore = CountSteel(bot);
            SnapshotScenarioMetrics();

            AIObjectiveManager om = GetObjectiveManager(bot);
            var objective = new AIObjectiveGetItem(
                bot,
                steelPrefab.Identifier,
                om,
                equip: false,
                checkInventory: true,
                priorityModifier: 1f,
                spawnItemIfNotFound: false)
            {
                ItemCount = multiSteelBefore + 3
            };
            AddHighPriorityObjective(bot, objective);
            result.MultiDemandIssued = true;
            SetPhase(Phase.WaitingMultiDemand);
        }

        private void TickWaitingMultiDemand()
        {
            Character bot = testBots[1];
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);

            if (CountSteel(bot) >= multiSteelBefore + 3 &&
                bridge.PrefetchSucceeded >= scenarioPrefetchBase + 3 &&
                bridge.PrefetchVirtualConsumed >= scenarioConsumeBase + 3)
            {
                result.MultiDemandPassed = true;
                if (!CheckConservation("multi")) { return; }
                SetPhase(Phase.IssuingFilterReject);
                return;
            }

            if (phaseSeconds > 20f)
            {
                Fail("multi-demand-timeout steel=" + CountSteel(bot) +
                     " before=" + multiSteelBefore +
                     " prefetchedDelta=" +
                     (bridge.PrefetchSucceeded - scenarioPrefetchBase));
            }
        }

        private void IssueFilterReject()
        {
            Character bot = testBots[2];
            filterSteelBefore = CountSteel(bot);
            SnapshotScenarioMetrics();

            AIObjectiveManager om = GetObjectiveManager(bot);
            var objective = new AIObjectiveGetItem(
                bot,
                steelPrefab.Identifier,
                om,
                equip: false,
                checkInventory: true,
                priorityModifier: 1f,
                spawnItemIfNotFound: false)
            {
                ItemFilter = _ => false
            };
            AddHighPriorityObjective(bot, objective);
            result.FilterRejectIssued = true;
            SetPhase(Phase.WaitingFilterReject);
        }

        private void TickWaitingFilterReject()
        {
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);

            long consumedDelta =
                bridge.PrefetchVirtualConsumed - scenarioConsumeBase;
            long restoredDelta =
                bridge.PrefetchVirtualRestored - scenarioRestoreBase;
            long rollbackDelta =
                bridge.PrefetchValidationRollbacks - scenarioRollbackBase;
            long blockedDelta =
                bridge.PrefetchObjectiveBlockedAfterValidation -
                scenarioBlockedBase;

            if (phaseSeconds >= 2.0f &&
                consumedDelta == 1 &&
                restoredDelta == 1 &&
                rollbackDelta >= 1 &&
                blockedDelta >= 1 &&
                CountSteel(testBots[2]) == filterSteelBefore)
            {
                result.FilterRejectRollbackPassed = true;
                result.FilterRejectConsumeDelta = consumedDelta;
                result.FilterRejectRestoreDelta = restoredDelta;
                if (!CheckConservation("filter-reject")) { return; }
                SetPhase(Phase.IssuingConditionReject);
                return;
            }

            if (phaseSeconds > 12f)
            {
                Fail("filter-reject-timeout consumeDelta=" + consumedDelta +
                     " restoreDelta=" + restoredDelta +
                     " rollbackDelta=" + rollbackDelta +
                     " blockedDelta=" + blockedDelta +
                     " steelDelta=" +
                     (CountSteel(testBots[2]) - filterSteelBefore));
            }
        }

        private void IssueConditionReject()
        {
            Character bot = testBots[3];
            conditionSteelBefore = CountSteel(bot);
            SnapshotScenarioMetrics();

            AIObjectiveManager om = GetObjectiveManager(bot);
            var objective = new AIObjectiveGetItem(
                bot,
                steelPrefab.Identifier,
                om,
                equip: false,
                checkInventory: true,
                priorityModifier: 1f,
                spawnItemIfNotFound: false)
            {
                TargetCondition = 1000f
            };
            AddHighPriorityObjective(bot, objective);
            result.ConditionRejectIssued = true;
            SetPhase(Phase.WaitingConditionReject);
        }

        private void TickWaitingConditionReject()
        {
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);

            long conditionDelta =
                bridge.PrefetchConditionRejected -
                scenarioConditionRejectBase;
            long consumedDelta =
                bridge.PrefetchVirtualConsumed - scenarioConsumeBase;

            if (phaseSeconds >= 1.0f &&
                conditionDelta >= 1 &&
                consumedDelta == 0 &&
                CountSteel(testBots[3]) == conditionSteelBefore)
            {
                result.ConditionRejectPassed = true;
                if (!CheckConservation("condition-reject")) { return; }
                SetPhase(Phase.IssuingUnsupportedDemand);
                return;
            }

            if (phaseSeconds > 10f)
            {
                Fail("condition-reject-timeout conditionDelta=" +
                     conditionDelta + " consumedDelta=" + consumedDelta);
            }
        }

        private void IssueUnsupportedDemand()
        {
            Character bot = testBots[0];
            SnapshotScenarioMetrics();

            AIObjectiveManager om = GetObjectiveManager(bot);
            var objective = new AIObjectiveGetItem(
                bot,
                steelPrefab.Identifier,
                om,
                equip: false,
                checkInventory: false,
                priorityModifier: 1f,
                spawnItemIfNotFound: false);
            AddHighPriorityObjective(bot, objective);
            result.UnsupportedDemandIssued = true;
            SetPhase(Phase.WaitingUnsupportedDemand);
        }

        private void TickWaitingUnsupportedDemand()
        {
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);

            long unsupportedDelta =
                bridge.PrefetchUnsupportedObjective -
                scenarioUnsupportedBase;
            long consumedDelta =
                bridge.PrefetchVirtualConsumed - scenarioConsumeBase;

            if (phaseSeconds >= 1.0f &&
                unsupportedDelta >= 1 &&
                consumedDelta == 0)
            {
                result.UnsupportedDemandPassed = true;
                if (!CheckConservation("unsupported")) { return; }
                SetPhase(Phase.WaitingLeaseRestore);
                return;
            }

            if (phaseSeconds > 10f)
            {
                Fail("unsupported-demand-timeout unsupportedDelta=" +
                     unsupportedDelta + " consumedDelta=" + consumedDelta);
            }
        }

        private bool CheckConservation(string stage)
        {
            InventorySnapshot snapshot = CaptureInventorySnapshot();
            long total = snapshot.TotalUnits + CountBotHeldStressSteel();
            result.LastConservationStage = stage;
            result.LastConservationTotal = total;
            if (total != ExpectedLogicalUnits)
            {
                Fail("conservation-" + stage + " expected=" +
                     ExpectedLogicalUnits + " got=" + total);
                return false;
            }
            return true;
        }

        private void TickWaitingLeaseRestore()
        {
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);

            InventorySnapshot snapshot = CaptureInventorySnapshot();
            result.FinalVirtualUnits = snapshot.VirtualUnits;
            result.FinalPhysicalSteel = snapshot.PhysicalUnits;
            result.LogicalUnitsFinal = snapshot.TotalUnits + CountBotHeldStressSteel();

            if (phaseSeconds >= 3.0f)
            {
                result.LeaseRestorePassed = bridge.ActiveLeases == 0;
                result.ConservationPassed =
                    result.LogicalUnitsFinal == ExpectedLogicalUnits &&
                    result.NegativeVirtualSlots == 0;
                result.PerformancePassed =
                    bridge.PollAverageMs < 20.0 &&
                    bridge.MaxPollMs < 100.0 &&
                    bridge.MaxIndexMs < 100.0;

                bool bridgeClean =
                    result.TagDemandPassed &&
                    result.MultiDemandPassed &&
                    result.FilterRejectRollbackPassed &&
                    result.ConditionRejectPassed &&
                    result.UnsupportedDemandPassed &&
                    bridge.ReflectionFailures == 0 &&
                    bridge.PrefetchRestoreFailures == 0 &&
                    bridge.PrefetchQueueFailures == 0 &&
                    bridge.PrefetchCallbackFailures == 0 &&
                    bridge.PrefetchSucceeded >= TargetBotCount;

                if (!result.ConservationPassed)
                {
                    Fail("final-conservation expected=" + ExpectedLogicalUnits +
                         " got=" + result.LogicalUnitsFinal);
                    return;
                }
                if (!result.PerformancePassed)
                {
                    Fail("bridge-performance avg=" + bridge.PollAverageMs +
                         " maxPoll=" + bridge.MaxPollMs +
                         " maxIndex=" + bridge.MaxIndexMs);
                    return;
                }
                if (!bridgeClean)
                {
                    Fail("bridge-not-clean prefetched=" + bridge.PrefetchSucceeded +
                         " reflection=" + bridge.ReflectionFailures +
                         " restoreFail=" + bridge.PrefetchRestoreFailures +
                         " queueFail=" + bridge.PrefetchQueueFailures +
                         " callbackFail=" + bridge.PrefetchCallbackFailures);
                    return;
                }

                Pass();
                return;
            }

            if (phaseSeconds > 15f)
            {
                Fail("settle-timeout");
            }
        }

        private InventorySnapshot CaptureInventorySnapshot()
        {
            long virtualUnits = 0;
            int physicalUnits = 0;
            int negativeVirtual = 0;

            foreach (ProbeManagerRef managerRef in managers)
            {
                if (managerRef == null || managerRef.Manager == null ||
                    managerRef.Box == null || managerRef.Box.Removed)
                {
                    continue;
                }

                int virtualCount = io.GetVirtualCount(managerRef.Manager, 0);
                if (virtualCount < 0) { negativeVirtual++; }
                virtualUnits += Math.Max(0, virtualCount);

                ItemContainer container = managerRef.Box.GetComponent<ItemContainer>();
                if (container?.Inventory != null)
                {
                    physicalUnits += container.Inventory.AllItems.Count(item =>
                        item != null && !item.Removed &&
                        item.Prefab.Identifier == steelPrefab.Identifier);
                }
            }

            result.NegativeVirtualSlots = negativeVirtual;
            return new InventorySnapshot
            {
                VirtualUnits = virtualUnits,
                PhysicalUnits = physicalUnits,
                TotalUnits = virtualUnits + physicalUnits
            };
        }

        private int CountSteel(Character bot)
        {
            if (bot?.Inventory == null || steelPrefab == null) { return 0; }
            return bot.Inventory.AllItems.Count(item =>
                item != null && !item.Removed &&
                item.Prefab.Identifier == steelPrefab.Identifier);
        }

        private int CountBotHeldStressSteel()
        {
            int total = 0;
            foreach (Character bot in testBots)
            {
                int before = botSteelBefore.TryGetValue(bot.ID, out int value) ? value : 0;
                total += Math.Max(0, CountSteel(bot) - before);
            }
            return total;
        }

        private BridgeMetricsSnapshot ReadBridgeMetrics()
        {
            try
            {
                if (!File.Exists(BridgeMetricsPath)) { return new BridgeMetricsSnapshot(); }
                string json = File.ReadAllText(BridgeMetricsPath);
                return JsonSerializer.Deserialize<BridgeMetricsSnapshot>(json,
                    new JsonSerializerOptions { PropertyNameCaseInsensitive = true })
                    ?? new BridgeMetricsSnapshot();
            }
            catch (Exception ex)
            {
                result.LastBridgeMetricsReadError = ex.GetBaseException().Message;
                return new BridgeMetricsSnapshot();
            }
        }

        private void ApplyBridgeMetrics(BridgeMetricsSnapshot m)
        {
            if (m == null) { return; }
            result.BridgeIoStorageDetected = m.IoStorageDetected;
            result.BridgeGetItemObjectives = m.GetItemObjectives;
            result.BridgeUnresolvedGetItemObjectives = m.UnresolvedGetItemObjectives;
            result.BridgeVirtualDemandMatches = m.VirtualDemandMatches;
            result.BridgeManagerBumps = m.ManagerBumps;
            result.BridgeImmediateRefillCalls = m.ImmediateRefillCalls;
            result.BridgeImmediateRefillQueued = m.ImmediateRefillQueued;
            result.BridgeManagerRestores = m.ManagerRestores;
            result.BridgePrefetchQueued = m.PrefetchQueued;
            result.BridgePrefetchSucceeded = m.PrefetchSucceeded;
            result.BridgePrefetchVirtualConsumed = m.PrefetchVirtualConsumed;
            result.BridgePrefetchVirtualRestored = m.PrefetchVirtualRestored;
            result.BridgePrefetchValidationRollbacks = m.PrefetchValidationRollbacks;
            result.BridgePrefetchRestoreFailures = m.PrefetchRestoreFailures;
            result.BridgePrefetchQueueFailures = m.PrefetchQueueFailures;
            result.BridgePrefetchCallbackFailures = m.PrefetchCallbackFailures;
            result.BridgePrefetchSingleFlightHits = m.PrefetchSingleFlightHits;
            result.BridgePrefetchConditionRejected = m.PrefetchConditionRejected;
            result.BridgePrefetchInventoryRejected = m.PrefetchInventoryRejected;
            result.BridgePrefetchCooldownHits = m.PrefetchCooldownHits;
            result.BridgePrefetchBlockedObjectiveHits = m.PrefetchBlockedObjectiveHits;
            result.BridgePrefetchObjectiveBlockedAfterValidation =
                m.PrefetchObjectiveBlockedAfterValidation;
            result.BridgePrefetchUnsupportedObjective =
                m.PrefetchUnsupportedObjective;
            result.BridgeFallbackManagerScans = m.FallbackManagerScans;
            result.BridgeFallbackManagerCacheHits = m.FallbackManagerCacheHits;
            result.BridgeReflectionFailures = m.ReflectionFailures;
            result.BridgePollAverageMs = m.PollAverageMs;
            result.BridgeMaxPollMs = m.MaxPollMs;
            result.BridgeMaxIndexMs = m.MaxIndexMs;
            result.BridgeVirtualUnitsObserved = m.VirtualUnitsObserved;
            result.BridgeActiveLeases = m.ActiveLeases;
            result.BridgeLastError = m.LastError ?? "";
        }

        private void SetPhase(Phase next)
        {
            phase = next;
            phaseSeconds = 0f;
            result.Phase = next.ToString();
            WriteResult("RUNNING");
        }

        private void Pass()
        {
            phase = Phase.Passed;
            result.Phase = phase.ToString();
            result.Status = "PASS";
            result.Failure = "";
            result.RoundSeen = roundSeen;
            result.TimestampUtc = DateTime.UtcNow.ToString("O");
            WriteResult("PASS");

            try
            {
                if (GameMain.Server != null && Screen.Selected == GameMain.GameScreen)
                {
                    GameMain.Server.EndGame(wasSaved: false);
                }
            }
            catch { }
        }

        private void Fail(string reason)
        {
            if (phase == Phase.Passed || phase == Phase.Failed) { return; }
            failure = reason ?? "unknown";
            phase = Phase.Failed;
            result.Phase = phase.ToString();
            result.Status = "FAIL";
            result.Failure = failure;
            result.RoundSeen = roundSeen;
            result.TimestampUtc = DateTime.UtcNow.ToString("O");
            WriteResult("FAIL");
        }

        private void WriteResult(string status)
        {
            try
            {
                result.Status = status;
                result.Phase = phase.ToString();
                result.Failure = failure;
                result.RoundSeen = roundSeen;
                result.TimestampUtc = DateTime.UtcNow.ToString("O");
                string dir = Path.GetDirectoryName(ResultPath);
                if (!string.IsNullOrWhiteSpace(dir)) { Directory.CreateDirectory(dir); }
                File.WriteAllText(ResultPath, JsonSerializer.Serialize(result,
                    new JsonSerializerOptions { WriteIndented = true }));
            }
            catch { }
        }

        public void Dispose()
        {
            try { hooks?.DeregisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate); } catch { }
            WriteResult(phase == Phase.Passed ? "PASS" : phase == Phase.Failed ? "FAIL" : "DISPOSED");
        }


        private sealed class ProbeManagerRef
        {
            public Item Box;
            public object Manager;
        }

        private sealed class ProbeIOStorageApi
        {
            private Type managerType;
            private PropertyInfo preserveMinProperty;
            private MethodInfo getVirtualCount;
            private MethodInfo tryRestoreVirtualCount;

            public bool Available { get; private set; }

            public bool TryInitialize()
            {
                if (Available) { return true; }
                try
                {
                    Assembly assembly = AppDomain.CurrentDomain.GetAssemblies()
                        .FirstOrDefault(a => a.GetType(
                            "IOStorage.Shared.Components.SlotStackManager", false) != null);
                    if (assembly == null) { return false; }

                    managerType = assembly.GetType(
                        "IOStorage.Shared.Components.SlotStackManager", true);
                    const BindingFlags pub = BindingFlags.Public | BindingFlags.Instance;
                    preserveMinProperty = managerType.GetProperty("PreserveMinPerSlot", pub);
                    getVirtualCount = managerType.GetMethod(
                        "GetVirtualCount", pub, null, new[] { typeof(int) }, null);
                    tryRestoreVirtualCount = managerType.GetMethods(pub)
                        .FirstOrDefault(m => m.Name == "TryRestoreVirtualCount");

                    Available = managerType != null &&
                        preserveMinProperty != null &&
                        getVirtualCount != null &&
                        tryRestoreVirtualCount != null;
                    return Available;
                }
                catch
                {
                    Available = false;
                    return false;
                }
            }

            public object FindManager(Item item)
            {
                if (item == null || !TryInitialize()) { return null; }
                return item.Components.FirstOrDefault(c =>
                    c != null && managerType.IsInstanceOfType(c));
            }

            public int GetPreserveMin(object manager)
                => Math.Max(1, Convert.ToInt32(
                    preserveMinProperty.GetValue(manager)));

            public int GetVirtualCount(object manager, int slot)
                => Convert.ToInt32(
                    getVirtualCount.Invoke(manager, new object[] { slot }));

            public bool TryRestoreVirtualCount(
                object manager,
                int slot,
                int amount,
                Identifier itemType,
                float condition,
                int quality,
                string caller,
                string callerFile)
            {
                if (manager == null || !TryInitialize()) { return false; }

                ParameterInfo[] p = tryRestoreVirtualCount.GetParameters();
                object[] args = new object[p.Length];
                for (int i = 0; i < p.Length; i++)
                {
                    Type t = p[i].ParameterType;
                    string name = p[i].Name ?? "";
                    if (i == 0) { args[i] = slot; }
                    else if (i == 1) { args[i] = amount; }
                    else if (i == 2) { args[i] = itemType; }
                    else if (i == 3) { args[i] = condition; }
                    else if (i == 4) { args[i] = quality; }
                    else if (t == typeof(string) &&
                             name.IndexOf("file", StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        args[i] = callerFile ?? "";
                    }
                    else if (t == typeof(string))
                    {
                        args[i] = caller ?? "";
                    }
                    else
                    {
                        args[i] = p[i].HasDefaultValue ? p[i].DefaultValue : null;
                    }
                }

                return Convert.ToBoolean(
                    tryRestoreVirtualCount.Invoke(manager, args));
            }
        }

        private sealed class InventorySnapshot
        {
            public long VirtualUnits;
            public int PhysicalUnits;
            public long TotalUnits;
        }

        private sealed class BridgeMetricsSnapshot
        {
            public bool IoStorageDetected { get; set; }
            public long GetItemObjectives { get; set; }
            public long UnresolvedGetItemObjectives { get; set; }
            public long VirtualDemandMatches { get; set; }
            public long ManagerBumps { get; set; }
            public long ImmediateRefillCalls { get; set; }
            public long ImmediateRefillQueued { get; set; }
            public long ManagerRestores { get; set; }
            public long PrefetchQueued { get; set; }
            public long PrefetchSucceeded { get; set; }
            public long PrefetchVirtualConsumed { get; set; }
            public long PrefetchVirtualRestored { get; set; }
            public long PrefetchValidationRollbacks { get; set; }
            public long PrefetchRestoreFailures { get; set; }
            public long PrefetchQueueFailures { get; set; }
            public long PrefetchCallbackFailures { get; set; }
            public long PrefetchSingleFlightHits { get; set; }
            public long PrefetchConditionRejected { get; set; }
            public long PrefetchInventoryRejected { get; set; }
            public long PrefetchCooldownHits { get; set; }
            public long PrefetchBlockedObjectiveHits { get; set; }
            public long PrefetchObjectiveBlockedAfterValidation { get; set; }
            public long PrefetchUnsupportedObjective { get; set; }
            public long FallbackManagerScans { get; set; }
            public long FallbackManagerCacheHits { get; set; }
            public long ReflectionFailures { get; set; }
            public double PollAverageMs { get; set; }
            public double MaxPollMs { get; set; }
            public double MaxIndexMs { get; set; }
            public long VirtualUnitsObserved { get; set; }
            public int ActiveLeases { get; set; }
            public string LastError { get; set; } = "";
        }

        private sealed class ProbeResult
        {
            public string Status { get; set; } = "RUNNING";
            public string Phase { get; set; } = "";
            public string Failure { get; set; } = "";
            public string TimestampUtc { get; set; } = "";
            public bool RoundSeen { get; set; }
            public string SelectedSubmarine { get; set; } = "";
            public bool IoStorageAssemblyLoaded { get; set; }
            public bool BoxPrefabFound { get; set; }
            public bool SteelPrefabFound { get; set; }
            public int BotsObserved { get; set; }
            public int BaseRealItemCount { get; set; }
            public int SpawnCallbacks { get; set; }
            public int SeededBoxes { get; set; }
            public long LogicalUnitsBeforeDemand { get; set; }
            public long VirtualUnitsBeforeDemand { get; set; }
            public int PhysicalSteelBeforeDemand { get; set; }
            public int RealItemCountAfterStress { get; set; }
            public int RealItemGrowthForStress { get; set; }
            public int PeakRealItemCount { get; set; }
            public int MaxPhysicalSteelObserved { get; set; }
            public bool StressEntityBoundPassed { get; set; }
            public int DemandsIssued { get; set; }
            public int BotsSatisfied { get; set; }
            public bool AiDemandBridgePassed { get; set; }
            public long LogicalUnitsAfterBots { get; set; }
            public bool LeaseRestorePassed { get; set; }
            public long FinalVirtualUnits { get; set; }
            public int FinalPhysicalSteel { get; set; }
            public long LogicalUnitsFinal { get; set; }
            public int NegativeVirtualSlots { get; set; }
            public bool ConservationPassed { get; set; }
            public bool PerformancePassed { get; set; }
            public bool BridgeIoStorageDetected { get; set; }
            public long BridgeGetItemObjectives { get; set; }
            public long BridgeUnresolvedGetItemObjectives { get; set; }
            public long BridgeVirtualDemandMatches { get; set; }
            public long BridgeManagerBumps { get; set; }
            public long BridgeImmediateRefillCalls { get; set; }
            public long BridgeImmediateRefillQueued { get; set; }
            public long BridgeManagerRestores { get; set; }
            public long BridgePrefetchQueued { get; set; }
            public long BridgePrefetchSucceeded { get; set; }
            public long BridgePrefetchVirtualConsumed { get; set; }
            public long BridgePrefetchVirtualRestored { get; set; }
            public long BridgePrefetchValidationRollbacks { get; set; }
            public long BridgePrefetchRestoreFailures { get; set; }
            public long BridgePrefetchQueueFailures { get; set; }
            public long BridgePrefetchCallbackFailures { get; set; }
            public long BridgePrefetchSingleFlightHits { get; set; }
            public long BridgePrefetchConditionRejected { get; set; }
            public long BridgePrefetchInventoryRejected { get; set; }
            public long BridgePrefetchCooldownHits { get; set; }
            public long BridgePrefetchBlockedObjectiveHits { get; set; }
            public long BridgePrefetchObjectiveBlockedAfterValidation { get; set; }
            public long BridgePrefetchUnsupportedObjective { get; set; }
            public long BridgeFallbackManagerScans { get; set; }
            public long BridgeFallbackManagerCacheHits { get; set; }
            public long BridgeReflectionFailures { get; set; }
            public double BridgePollAverageMs { get; set; }
            public double BridgeMaxPollMs { get; set; }
            public double BridgeMaxIndexMs { get; set; }
            public long BridgeVirtualUnitsObserved { get; set; }
            public int BridgeActiveLeases { get; set; }
            public string BridgeLastError { get; set; } = "";
            public bool TagDemandIssued { get; set; }
            public bool TagDemandPassed { get; set; }
            public bool MultiDemandIssued { get; set; }
            public bool MultiDemandPassed { get; set; }
            public bool FilterRejectIssued { get; set; }
            public bool FilterRejectRollbackPassed { get; set; }
            public long FilterRejectConsumeDelta { get; set; }
            public long FilterRejectRestoreDelta { get; set; }
            public bool ConditionRejectIssued { get; set; }
            public bool ConditionRejectPassed { get; set; }
            public bool UnsupportedDemandIssued { get; set; }
            public bool UnsupportedDemandPassed { get; set; }
            public string LastConservationStage { get; set; } = "";
            public long LastConservationTotal { get; set; }
            public string LastBridgeMetricsReadError { get; set; } = "";
            public string LastPrefabResolveError { get; set; } = "";
        }
    }
}
