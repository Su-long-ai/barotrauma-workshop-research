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
            SpawningOffSubSource,
            WaitingOffSubSource,
            IssuingOffSubDemand,
            WaitingOffSubDemand,
            SpawningMultiSkuSources,
            WaitingMultiSkuSources,
            IssuingMultiSkuDemands,
            WaitingMultiSkuDemands,
            WaitingLeaseRestore,
            Passed,
            Failed
        }

        private static readonly int TargetBotCount =
            ReadProbeInt("QYZ_QBA_AI_CACHE_PROBE_BOTS", 4, 1, 24);
        private static readonly int BoxCount =
            ReadProbeInt("QYZ_QBA_AI_CACHE_PROBE_BOXES", 50, 4, 1000);
        private static readonly int UnitsPerBox =
            // This stress fixture seeds vanilla steel. 1000 is the verified
            // per-slot virtual capacity for this fixture; larger aggregate
            // inventories must be represented by more storage managers.
            ReadProbeInt("QYZ_QBA_AI_CACHE_PROBE_UNITS_PER_BOX", 1000, 100, 1000);
        private static readonly long ExpectedLogicalUnits =
            (long)BoxCount * UnitsPerBox;
        private static readonly int MaxPhysicalStressUnits =
            ReadProbeInt(
                "QYZ_QBA_AI_CACHE_PROBE_MAX_PHYSICAL",
                Math.Max(250, checked(BoxCount * 4 + 50)),
                50,
                6000);
        private static readonly int MaxRealItemGrowth =
            ReadProbeInt(
                "QYZ_QBA_AI_CACHE_PROBE_MAX_REAL_GROWTH",
                Math.Max(400, checked(BoxCount + MaxPhysicalStressUnits + 100)),
                200,
                8000);
        private static readonly string ProbeMode =
            (Environment.GetEnvironmentVariable("QYZ_QBA_AI_CACHE_PROBE_MODE") ??
             "stress").Trim().ToLowerInvariant();
        private const int PersistenceMarkerUnits = 777;
        private const int PersistenceMarkerFloor = 700;
        private const int MultiSkuUnitsPerSource = 100;
        private static readonly string[] MultiSkuIdentifiers =
        {
            "plastic", "rubber", "titaniumaluminiumalloy", "copper"
        };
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
        private ItemPrefab remoteOnlyPrefab;
        private Item offSubBox;
        private object offSubManager;
        private int offSubVirtualBeforeDemand;
        private int offSubBotItemBefore;
        private string failure = "";

        private float persistenceSeconds;
        private bool persistenceSpawnRequested;
        private bool persistenceDone;
        private Item persistenceBox;
        private object persistenceManager;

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
        private long scenarioSourceScopeBase;

        private readonly List<MultiSkuCase> multiSkuCases =
            new List<MultiSkuCase>();
        private int multiSkuSpawnCallbacks;
        private int multiSkuSeededSources;
        private long multiSkuPrefetchBase;
        private long multiSkuHybridPrefetchBase;
        private long multiSkuManagerBumpBase;

        private static int ReadProbeInt(
            string name,
            int fallback,
            int min,
            int max)
        {
            string raw = Environment.GetEnvironmentVariable(name);
            if (!int.TryParse(raw, out int value)) { return fallback; }
            return Math.Max(min, Math.Min(max, value));
        }

        public void Init()
        {
            result.ConfiguredBotCount = TargetBotCount;
            result.ConfiguredBoxCount = BoxCount;
            result.ConfiguredUnitsPerBox = UnitsPerBox;
            result.ConfiguredLogicalUnits = ExpectedLogicalUnits;
            result.ConfiguredMaxPhysical = MaxPhysicalStressUnits;
            result.ConfiguredMaxRealGrowth = MaxRealItemGrowth;
            result.PersistenceMode = ProbeMode;
            result.PersistenceMarkerUnits = PersistenceMarkerUnits;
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

            if (ProbeMode == "persist-seed" || ProbeMode == "persist-verify")
            {
                persistenceSeconds += Math.Max(0f, deltaTime);
                try { TickPersistence(); }
                catch (Exception ex)
                {
                    Fail("persistence:" + ex.GetBaseException().GetType().Name +
                         ":" + ex.GetBaseException().Message);
                }
                return;
            }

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
                    case Phase.SpawningOffSubSource:
                        SpawnOffSubSource();
                        break;
                    case Phase.WaitingOffSubSource:
                        TickWaitingOffSubSource();
                        break;
                    case Phase.IssuingOffSubDemand:
                        IssueOffSubDemand();
                        break;
                    case Phase.WaitingOffSubDemand:
                        TickWaitingOffSubDemand();
                        break;
                    case Phase.SpawningMultiSkuSources:
                        SpawnMultiSkuSources();
                        break;
                    case Phase.WaitingMultiSkuSources:
                        TickWaitingMultiSkuSources();
                        break;
                    case Phase.IssuingMultiSkuDemands:
                        IssueMultiSkuDemands();
                        break;
                    case Phase.WaitingMultiSkuDemands:
                        TickWaitingMultiSkuDemands();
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

        private void TickPersistence()
        {
            if (persistenceDone) { return; }
            if (!TryResolveRequiredPrefabs() || !io.TryInitialize())
            {
                if (persistenceSeconds > 45f)
                {
                    Fail("persistence-required-prefab-or-io-missing");
                }
                return;
            }

            bool inRound = false;
            try
            {
                inRound = Screen.Selected == GameMain.GameScreen &&
                          Submarine.MainSub != null;
            }
            catch { }

            if (!inRound)
            {
                if (persistenceSeconds > 180f)
                {
                    Fail("persistence-round-not-started");
                }
                return;
            }

            roundSeen = true;
            result.RoundSeen = true;

            if (ProbeMode == "persist-seed")
            {
                TickPersistenceSeed();
            }
            else
            {
                TickPersistenceVerify();
            }
        }

        private void TickPersistenceSeed()
        {
            if (persistenceManager != null)
            {
                int virtualCount = io.GetVirtualCount(persistenceManager, 0);
                result.PersistenceVirtualUnits = virtualCount;
                if (virtualCount >= PersistenceMarkerFloor &&
                    result.PersistenceNestedInSavedInventory)
                {
                    result.PersistenceMatchedBoxes = 1;
                    bool friendlyOutpost = false;
                    try { friendlyOutpost = Level.IsLoadedFriendlyOutpost; }
                    catch { }
                    result.PersistenceFriendlyOutpost = friendlyOutpost;
                    if (!friendlyOutpost)
                    {
                        Fail("persistence-save-requires-friendly-outpost");
                        return;
                    }

                    result.PersistenceSaveAndQuitRequested = true;
                    WriteResult("RUNNING");
                    GameMain.Server.SaveAndQuitRound();
                    result.PersistenceSaveAndQuitReturned = true;
                    CompletePersistencePass();
                    return;
                }
            }

            if (!persistenceSpawnRequested)
            {
                if (Entity.Spawner == null || Submarine.MainSub == null)
                {
                    if (persistenceSeconds > 30f)
                    {
                        Fail("persistence-spawner-or-main-sub-missing");
                    }
                    return;
                }

                persistenceSpawnRequested = true;
                Item anchor = null;
                try
                {
                    anchor = Submarine.MainSub
                        .GetItems(alsoFromConnectedSubs: false)
                        .FirstOrDefault(item => item != null && !item.Removed);
                }
                catch { }

                Item persistenceHost = Submarine.MainSub
                    .GetItems(alsoFromConnectedSubs: false)
                    .FirstOrDefault(candidate =>
                    {
                        if (candidate == null || candidate.Removed) { return false; }
                        ItemContainer c = candidate.GetComponent<ItemContainer>();
                        if (c?.Inventory == null) { return false; }
                        try
                        {
                            return c.Inventory.CanProbablyBePut(
                                boxPrefab, 100f, 0);
                        }
                        catch { return false; }
                    });
                ItemContainer persistenceHostContainer =
                    persistenceHost?.GetComponent<ItemContainer>();
                if (persistenceHostContainer?.Inventory == null)
                {
                    Fail("persistence-no-save-backed-host-inventory");
                    return;
                }

                result.PersistenceHostEntityId =
                    persistenceHost.ID.ToString();
                result.PersistenceHostIdentifier =
                    persistenceHost.Prefab?.Identifier.ToString() ?? "";

                var position = persistenceHost.Position;
                Entity.Spawner.AddItemToSpawnQueue(
                    boxPrefab,
                    position,
                    Submarine.MainSub,
                    onSpawned: item =>
                    {
                        try
                        {
                            persistenceBox = item;
                            result.PersistenceBoxEntityId =
                                item?.ID.ToString() ?? "";

                            bool nested = TryPutPersistenceItem(
                                persistenceHostContainer.Inventory,
                                item);
                            result.PersistenceNestedInSavedInventory =
                                nested && item?.ParentInventory ==
                                    persistenceHostContainer.Inventory;
                            if (!result.PersistenceNestedInSavedInventory)
                            {
                                result.PersistenceError =
                                    "failed-to-nest-marker-box-in-save-backed-inventory";
                                return;
                            }

                            persistenceManager = io.FindManager(item);
                            if (persistenceManager == null)
                            {
                                result.PersistenceError =
                                    "marker-box-io-manager-missing";
                                return;
                            }

                            bool seeded = io.TryRestoreVirtualCount(
                                persistenceManager,
                                0,
                                PersistenceMarkerUnits,
                                steelPrefab.Identifier,
                                100f,
                                0,
                                "QYZCachePersistenceSeed",
                                "QYZIOStorageAICacheProbe.cs");
                            result.PersistenceSeeded = seeded;
                        }
                        catch (Exception ex)
                        {
                            result.PersistenceError =
                                ex.GetBaseException().Message;
                        }
                    });
            }

            if (persistenceSeconds > 45f)
            {
                Fail("persistence-seed-timeout seeded=" +
                     result.PersistenceSeeded +
                     " nested=" + result.PersistenceNestedInSavedInventory +
                     " virtual=" + result.PersistenceVirtualUnits +
                     " error=" + result.PersistenceError);
            }
        }

        private static bool TryPutPersistenceItem(
            Inventory inventory,
            Item item)
        {
            if (inventory == null || item == null) { return false; }

            const BindingFlags flags =
                BindingFlags.Public | BindingFlags.NonPublic |
                BindingFlags.Instance;
            foreach (MethodInfo method in inventory.GetType()
                         .GetMethods(flags)
                         .Where(m => m.Name == "TryPutItem")
                         .OrderBy(m => m.GetParameters().Length))
            {
                ParameterInfo[] parameters = method.GetParameters();
                if (parameters.Length == 0 ||
                    !typeof(Item).IsAssignableFrom(parameters[0].ParameterType))
                {
                    continue;
                }

                object[] args = new object[parameters.Length];
                args[0] = item;
                bool supported = true;
                for (int i = 1; i < parameters.Length; i++)
                {
                    Type t = parameters[i].ParameterType;
                    Type underlying = Nullable.GetUnderlyingType(t);
                    if (underlying != null)
                    {
                        args[i] = null;
                    }
                    else if (t == typeof(bool))
                    {
                        args[i] = false;
                    }
                    else if (t == typeof(int))
                    {
                        args[i] = -1;
                    }
                    else if (t.IsEnum)
                    {
                        args[i] = Activator.CreateInstance(t);
                    }
                    else if (!t.IsValueType)
                    {
                        args[i] = null;
                    }
                    else
                    {
                        supported = false;
                        break;
                    }
                }
                if (!supported) { continue; }

                try
                {
                    object value = method.Invoke(inventory, args);
                    bool returned = !(value is bool b) || b;
                    if (returned && item.ParentInventory == inventory)
                    {
                        return true;
                    }
                }
                catch { }
            }

            return item.ParentInventory == inventory;
        }

        private void TickPersistenceVerify()
        {
            int boxesSeen = 0;
            int matched = 0;
            int maxVirtual = 0;

            foreach (Item item in Item.ItemList.ToArray())
            {
                if (item == null || item.Removed ||
                    item.Prefab?.Identifier != boxPrefab.Identifier)
                {
                    continue;
                }

                object manager = io.FindManager(item);
                if (manager == null) { continue; }
                boxesSeen++;
                int count;
                try { count = io.GetVirtualCount(manager, 0); }
                catch { continue; }
                maxVirtual = Math.Max(maxVirtual, count);
                if (count >= PersistenceMarkerFloor)
                {
                    matched++;
                    persistenceBox = item;
                    persistenceManager = manager;
                }
            }

            result.PersistenceBoxesSeen = boxesSeen;
            result.PersistenceMatchedBoxes = matched;
            result.PersistenceVirtualUnits = maxVirtual;

            if (matched >= 1 && maxVirtual >= PersistenceMarkerFloor)
            {
                CompletePersistencePass();
                return;
            }

            if (persistenceSeconds > 60f)
            {
                Fail("persistence-marker-not-restored boxes=" + boxesSeen +
                     " matched=" + matched +
                     " maxVirtual=" + maxVirtual);
            }
        }

        private void CompletePersistencePass()
        {
            persistenceDone = true;
            phase = Phase.Passed;
            result.Phase = phase.ToString();
            result.Status = "PASS";
            result.Failure = "";
            result.RoundSeen = roundSeen;
            result.TimestampUtc = DateTime.UtcNow.ToString("O");
            WriteResult("PASS");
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

            for (int i = 0; i < BoxCount; i++)
            {
                // Distribute stress storage across the crew's actual working
                // areas instead of piling every test box around bot #0. That keeps
                // this an AI-cache test rather than a random door/path bottleneck.
                Character anchor = testBots[i % testBots.Count];
                int localIndex = i / testBots.Count;
                Submarine anchorSub = anchor.Submarine ?? Submarine.MainSub;
                var position = anchor.Position;
                // Keep even very large manager-count stress inside a bounded
                // working-area cluster. Beyond 64 boxes per bot positions repeat:
                // this test targets cache/index cardinality, not pathfinding distance.
                position.X += 24f + (localIndex % 8) * 18f;
                position.Y += ((localIndex / 8) % 8) * 18f;

                Entity.Spawner.AddItemToSpawnQueue(
                    boxPrefab,
                    position,
                    anchorSub,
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
            var uniqueManagers =
                new HashSet<object>(QuickBuyAllMod.ReferenceObjectComparer.Instance);
            var uniqueBoxes =
                new HashSet<object>(QuickBuyAllMod.ReferenceObjectComparer.Instance);
            foreach (ProbeManagerRef managerRef in managers)
            {
                if (managerRef?.Manager != null) { uniqueManagers.Add(managerRef.Manager); }
                if (managerRef?.Box != null) { uniqueBoxes.Add(managerRef.Box); }
            }
            result.StressManagerRefs = managers.Count;
            result.StressUniqueManagerRefs = uniqueManagers.Count;
            result.StressUniqueBoxRefs = uniqueBoxes.Count;

            if (managers.Count >= BoxCount &&
                (uniqueManagers.Count != BoxCount || uniqueBoxes.Count != BoxCount))
            {
                Fail(
                    "stress-fixture-duplicate-refs managerRefs=" + managers.Count +
                    " uniqueManagers=" + uniqueManagers.Count +
                    " uniqueBoxes=" + uniqueBoxes.Count +
                    " expected=" + BoxCount);
                return;
            }

            InventorySnapshot snapshot = CaptureInventorySnapshot();
            result.LogicalUnitsBeforeDemand = snapshot.TotalUnits;
            result.VirtualUnitsBeforeDemand = snapshot.VirtualUnits;
            result.PhysicalSteelBeforeDemand = snapshot.PhysicalUnits;
            result.RealItemCountAfterStress = Item.ItemList.Count;
            result.RealItemGrowthForStress = Item.ItemList.Count - baseItemCount;
            result.MaxPhysicalSteelObserved = Math.Max(
                result.MaxPhysicalSteelObserved, snapshot.PhysicalUnits);

            // Give IO Storage enough frames to turn each virtual slot into a bounded
            // physical working set. The threshold scales with the configured logical
            // stock while preserving a strict cap on the real hot working set.
            if (snapshot.TotalUnits == ExpectedLogicalUnits &&
                snapshot.VirtualUnits >= ExpectedLogicalUnits - MaxPhysicalStressUnits &&
                snapshot.PhysicalUnits <= MaxPhysicalStressUnits &&
                phaseSeconds >= 2.0f)
            {
                var qbaAllowedOwners = new HashSet<Item>(
                    Submarine.MainSub.GetItems(alsoFromConnectedSubs: true)
                        .Where(item => item != null && !item.Removed));
                var qbaReaderWatch = System.Diagnostics.Stopwatch.StartNew();
                QuickBuyAllMod.IOStorageVirtualStockSnapshot qbaVirtual =
                    QuickBuyAllMod.IOStorageVirtualStockReader.Read(qbaAllowedOwners);
                qbaReaderWatch.Stop();
                result.QbaVirtualStockReaderMs = qbaReaderWatch.Elapsed.TotalMilliseconds;

                var readerOwnerIds =
                    new HashSet<ushort>(qbaVirtual.ManagerOwnerEntityIds);
                var scopedStressOwnerIds = new HashSet<ushort>();
                var missingReaderDiagnostics = new List<string>();
                long scopedVirtualExpected = 0;
                int scopedPhysicalExpected = 0;
                int scopedManagerCount = 0;
                int outOfScopeManagerCount = 0;

                foreach (ProbeManagerRef managerRef in managers)
                {
                    if (managerRef?.Box == null || managerRef.Manager == null)
                    {
                        continue;
                    }

                    Item box = managerRef.Box;
                    bool inScope =
                        QuickBuyAllMod.IOStorageVirtualStockReader
                            .IsOwnerInPlayerCraftScope(box, qbaAllowedOwners);
                    if (inScope)
                    {
                        scopedManagerCount++;
                        scopedStressOwnerIds.Add(box.ID);
                        try
                        {
                            scopedVirtualExpected += Math.Max(
                                0,
                                io.GetVirtualCount(managerRef.Manager, 0));
                        }
                        catch { }

                        ItemContainer scopedContainer =
                            box.GetComponent<ItemContainer>();
                        if (scopedContainer?.Inventory != null)
                        {
                            scopedPhysicalExpected +=
                                scopedContainer.Inventory.AllItems.Count(item =>
                                    item != null && !item.Removed &&
                                    item.Prefab.Identifier == steelPrefab.Identifier);
                        }
                    }
                    else
                    {
                        outOfScopeManagerCount++;
                    }

                    if (readerOwnerIds.Contains(box.ID))
                    {
                        continue;
                    }

                    bool inItemList = false;
                    bool managerStillAttached = false;
                    try { inItemList = Item.ItemList.Contains(box); } catch { }
                    try
                    {
                        managerStillAttached = box.Components?.Any(
                            component => ReferenceEquals(component, managerRef.Manager)) == true;
                    }
                    catch { }

                    int retainedVirtual = -1;
                    try { retainedVirtual = io.GetVirtualCount(managerRef.Manager, 0); }
                    catch { }

                    string sub = box.Submarine == null
                        ? "null"
                        : box.Submarine.ID + "/" + box.Submarine.TeamID + "/" +
                          (box.Submarine.Info?.Type.ToString() ?? "null");
                    string hullSub = box.CurrentHull?.Submarine == null
                        ? "null"
                        : box.CurrentHull.Submarine.ID + "/" +
                          box.CurrentHull.Submarine.TeamID + "/" +
                          (box.CurrentHull.Submarine.Info?.Type.ToString() ?? "null");
                    string parentSub = box.ParentInventory?.Owner?.Submarine == null
                        ? "null"
                        : box.ParentInventory.Owner.Submarine.ID + "/" +
                          box.ParentInventory.Owner.Submarine.TeamID + "/" +
                          (box.ParentInventory.Owner.Submarine.Info?.Type.ToString() ?? "null");

                    missingReaderDiagnostics.Add(
                        "box=" + box.ID +
                        ",scope=" + (inScope ? "player" : "outside") +
                        ",removed=" + box.Removed +
                        ",itemList=" + inItemList +
                        ",managerAttached=" + managerStillAttached +
                        ",retainedVirtual=" + retainedVirtual +
                        ",sub=" + sub +
                        ",hullSub=" + hullSub +
                        ",parentSub=" + parentSub);
                }
                result.QbaVirtualMissingManagerDiagnostics =
                    string.Join("|", missingReaderDiagnostics);

                long qbaVirtualSteel = qbaVirtual.Entries
                    .Where(entry =>
                        entry != null &&
                        scopedStressOwnerIds.Contains(entry.OwnerEntityId) &&
                        string.Equals(
                            entry.Identifier,
                            "steel",
                            StringComparison.OrdinalIgnoreCase))
                    .Sum(entry => (long)Math.Max(0, entry.Count));
                int readerStressManagersSeen =
                    qbaVirtual.ManagerOwnerEntityIds.Count(id =>
                        scopedStressOwnerIds.Contains(id));

                result.QbaVirtualStockReaderAvailable = qbaVirtual.Available;
                result.QbaVirtualStockReaderFailures = qbaVirtual.ReflectionFailures;
                result.QbaVirtualManagersDiscovered = qbaVirtual.ManagersDiscovered;
                result.QbaVirtualRegistryManagersAdded = qbaVirtual.RegistryManagersAdded;
                result.QbaVirtualRegistryMembersScanned = qbaVirtual.RegistryMembersScanned;
                result.QbaVirtualManagersSeen = qbaVirtual.ManagersSeen;
                result.QbaVirtualManagersExcluded = qbaVirtual.ManagersExcluded;
                result.QbaVirtualExcludedOwnerDiagnostics =
                    string.Join("|", qbaVirtual.ExcludedOwnerDiagnostics);
                result.QbaStressManagersInScope = scopedManagerCount;
                result.QbaStressManagersOutOfScope = outOfScopeManagerCount;
                result.QbaStressManagersSeen = readerStressManagersSeen;
                result.QbaScopedVirtualSteelExpected = scopedVirtualExpected;
                result.QbaScopedPhysicalSteelExpected = scopedPhysicalExpected;
                result.QbaScopedLogicalSteelExpected =
                    scopedVirtualExpected + scopedPhysicalExpected;
                result.QbaVirtualSteelSeen = qbaVirtualSteel;
                result.QbaLogicalSteelSeen =
                    qbaVirtualSteel + scopedPhysicalExpected;

                int maxFixtureScopeDrift = Math.Max(2, BoxCount / 100);
                result.QbaVirtualInventoryAccountingPassed =
                    qbaVirtual.Available &&
                    qbaVirtual.ReflectionFailures == 0 &&
                    qbaReaderWatch.Elapsed.TotalMilliseconds < 100.0 &&
                    outOfScopeManagerCount <= maxFixtureScopeDrift &&
                    scopedManagerCount + outOfScopeManagerCount == managers.Count &&
                    readerStressManagersSeen == scopedManagerCount &&
                    qbaVirtualSteel == scopedVirtualExpected &&
                    result.QbaLogicalSteelSeen ==
                        result.QbaScopedLogicalSteelExpected;

                if (!result.QbaVirtualInventoryAccountingPassed)
                {
                    Fail(
                        "qba-virtual-stock-accounting-mismatch readerAvailable=" +
                        qbaVirtual.Available +
                        " readerFailures=" + qbaVirtual.ReflectionFailures +
                        " readerDiscovered=" + qbaVirtual.ManagersDiscovered +
                        " registryAdded=" + qbaVirtual.RegistryManagersAdded +
                        " registryMembers=" + qbaVirtual.RegistryMembersScanned +
                        " readerManagers=" + qbaVirtual.ManagersSeen +
                        " readerExcluded=" + qbaVirtual.ManagersExcluded +
                        " stressInScope=" + scopedManagerCount +
                        " stressOutOfScope=" + outOfScopeManagerCount +
                        " stressSeen=" + readerStressManagersSeen +
                        " excludedOwners=" + string.Join("|", qbaVirtual.ExcludedOwnerDiagnostics) +
                        " missingManagers=" + result.QbaVirtualMissingManagerDiagnostics +
                        " readerMs=" + qbaReaderWatch.Elapsed.TotalMilliseconds.ToString("0.###") +
                        " virtualReader=" + qbaVirtualSteel +
                        " scopedVirtualExpected=" + scopedVirtualExpected +
                        " scopedPhysicalExpected=" + scopedPhysicalExpected +
                        " globalVirtualIO=" + snapshot.VirtualUnits +
                        " globalPhysical=" + snapshot.PhysicalUnits +
                        " globalExpected=" + ExpectedLogicalUnits);
                    return;
                }

                result.StressEntityBoundPassed =
                    result.RealItemGrowthForStress <= MaxRealItemGrowth &&
                    snapshot.PhysicalUnits <= MaxPhysicalStressUnits;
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
                IgnoreStressPhysicalSteel(objective);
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

            if (!bridge.DirectPrefetchEnabled)
            {
                bool hybridScale =
                    bridge.AdaptivePrefetchEnabled &&
                    bridge.HybridPrefetchManagerThreshold > 0 &&
                    bridge.ManagerCount >=
                        bridge.HybridPrefetchManagerThreshold;
                bool pathPassed = hybridScale
                    ? bridge.HybridPrefetchSucceeded > 0 &&
                      bridge.PrefetchVirtualConsumed > 0
                    : bridge.ManagerBumps > 0 &&
                      bridge.ImmediateRefillCalls > 0 &&
                      bridge.RefillReadySearchResets > 0 &&
                      bridge.PrefetchSucceeded == 0 &&
                      bridge.PrefetchVirtualConsumed == 0;

                if (satisfied >= TargetBotCount &&
                    bridge.GetItemObjectives > 0 &&
                    bridge.VirtualDemandMatches > 0 &&
                    pathPassed)
                {
                    result.AiDemandBridgePassed = true;
                    result.LogicalUnitsAfterBots =
                        snapshot.TotalUnits + CountBotHeldStressSteel();
                    if (result.LogicalUnitsAfterBots != ExpectedLogicalUnits)
                    {
                        Fail("conservation-after-bots expected=" +
                             ExpectedLogicalUnits + " got=" +
                             result.LogicalUnitsAfterBots);
                        return;
                    }
                    SetPhase(Phase.SpawningOffSubSource);
                    return;
                }

                if (phaseSeconds > 25f)
                {
                    Fail("materialize-demand-timeout satisfied=" + satisfied +
                         " bridgeGet=" + bridge.GetItemObjectives +
                         " bridgeMatch=" + bridge.VirtualDemandMatches +
                         " managers=" + bridge.ManagerCount +
                         " hybridThreshold=" +
                         bridge.HybridPrefetchManagerThreshold +
                         " hybridSucceeded=" +
                         bridge.HybridPrefetchSucceeded +
                         " bumps=" + bridge.ManagerBumps +
                         " refillCalls=" + bridge.ImmediateRefillCalls +
                         " prefetched=" + bridge.PrefetchSucceeded);
                }
                return;
            }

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
            scenarioSourceScopeBase = bridge.SourceScopeRejections;
        }

        private void IgnoreStressPhysicalSteel(
            AIObjectiveGetItem objective)
        {
            if (objective == null || steelPrefab == null) { return; }

            foreach (ProbeManagerRef managerRef in managers)
            {
                if (managerRef?.Box == null || managerRef.Box.Removed)
                {
                    continue;
                }

                ItemContainer container =
                    managerRef.Box.GetComponent<ItemContainer>();
                if (container?.Inventory == null) { continue; }

                foreach (Item item in container.Inventory.AllItems)
                {
                    if (item != null &&
                        !item.Removed &&
                        item.Prefab.Identifier == steelPrefab.Identifier)
                    {
                        objective.ignoredItems.Add(item);
                    }
                }
            }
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
            IgnoreStressPhysicalSteel(objective);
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
            IgnoreStressPhysicalSteel(objective);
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
                SetPhase(Phase.SpawningOffSubSource);
                return;
            }

            if (phaseSeconds > 10f)
            {
                Fail("unsupported-demand-timeout unsupportedDelta=" +
                     unsupportedDelta + " consumedDelta=" + consumedDelta);
            }
        }

        private void SpawnOffSubSource()
        {
            if (Entity.Spawner == null || testBots.Count == 0)
            {
                Fail("off-sub-source-spawner-missing");
                return;
            }

            string[] candidates =
            {
                "physicorium", "fulgurium", "dementonite", "sulphurite"
            };

            foreach (string id in candidates)
            {
                ItemPrefab prefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
                    string.Equals(
                        p.Identifier.ToString(),
                        id,
                        StringComparison.OrdinalIgnoreCase));
                if (prefab == null) { continue; }

                bool alreadyOnSearchableSub = false;
                try
                {
                    alreadyOnSearchableSub =
                        testBots[0].Submarine?.GetItems(alsoFromConnectedSubs: true)
                            .Any(item =>
                                item != null &&
                                !item.Removed &&
                                item.Prefab.Identifier == prefab.Identifier) == true;
                }
                catch { }

                if (!alreadyOnSearchableSub)
                {
                    remoteOnlyPrefab = prefab;
                    break;
                }
            }

            if (remoteOnlyPrefab == null)
            {
                Fail("no-remote-only-prefab-candidate");
                return;
            }

            result.OffSubItemId = remoteOnlyPrefab.Identifier.ToString();
            var position = testBots[0].WorldPosition;
            // Deliberately place the carrier far outside the player's hulls so
            // Item.Submarine and CurrentHull cannot accidentally make it part of
            // the vanilla GetItems(alsoFromConnectedSubs:true) search domain.
            position.X += 10000f;
            position.Y += 10000f;

            Entity.Spawner.AddItemToSpawnQueue(
                boxPrefab,
                position,
                (Submarine)null,
                onSpawned: item =>
                {
                    try
                    {
                        offSubBox = item;
                        io.TryInitialize();
                        offSubManager = io.FindManager(item);
                        if (offSubBox == null || offSubBox.Removed ||
                            offSubManager == null)
                        {
                            return;
                        }

                        bool seeded = io.TryRestoreVirtualCount(
                            offSubManager,
                            0,
                            100,
                            remoteOnlyPrefab.Identifier,
                            100f,
                            0,
                            "QYZCacheProbeRemoteSeed",
                            "QYZIOStorageAICacheProbe.cs");
                        result.OffSubSourceSeeded = seeded;
                    }
                    catch (Exception ex)
                    {
                        result.OffSubSourceError =
                            ex.GetBaseException().Message;
                    }
                });

            result.OffSubSourceSpawnRequested = true;
            SetPhase(Phase.WaitingOffSubSource);
        }

        private void TickWaitingOffSubSource()
        {
            if (offSubBox != null &&
                !offSubBox.Removed &&
                offSubManager != null &&
                offSubBox.Submarine == null &&
                phaseSeconds >= 1.5f)
            {
                int virtualCount =
                    io.GetVirtualCount(offSubManager, 0);
                if (virtualCount > 0)
                {
                    QuickBuyAllMod.IOStorageVirtualStockSnapshot qbaStock =
                        QuickBuyAllMod.IOStorageVirtualStockReader.Read(
                            Submarine.MainSub?.GetItems(alsoFromConnectedSubs: true));
                    long leakedRemoteUnits = qbaStock.Entries
                        .Where(entry =>
                            entry != null &&
                            string.Equals(
                                entry.Identifier,
                                remoteOnlyPrefab.Identifier.ToString(),
                                StringComparison.OrdinalIgnoreCase))
                        .Sum(entry => (long)Math.Max(0, entry.Count));
                    result.QbaOffSubReaderScopePassed =
                        qbaStock.Available &&
                        qbaStock.ReflectionFailures == 0 &&
                        leakedRemoteUnits == 0;
                    result.QbaOffSubUnitsLeaked = leakedRemoteUnits;
                    if (!result.QbaOffSubReaderScopePassed)
                    {
                        Fail(
                            "qba-reader-off-sub-leak available=" + qbaStock.Available +
                            " failures=" + qbaStock.ReflectionFailures +
                            " leaked=" + leakedRemoteUnits);
                        return;
                    }

                    offSubVirtualBeforeDemand = virtualCount;
                    offSubBotItemBefore =
                        CountItem(testBots[0], remoteOnlyPrefab);
                    result.OffSubVirtualBeforeDemand =
                        offSubVirtualBeforeDemand;
                    SnapshotScenarioMetrics();
                    SetPhase(Phase.IssuingOffSubDemand);
                    return;
                }
            }

            if (phaseSeconds > 12f)
            {
                Fail("off-sub-source-not-ready seeded=" +
                     result.OffSubSourceSeeded +
                     " error=" + result.OffSubSourceError);
            }
        }

        private void IssueOffSubDemand()
        {
            Character bot = testBots[0];
            AIObjectiveManager om = GetObjectiveManager(bot);
            var objective = new AIObjectiveGetItem(
                bot,
                remoteOnlyPrefab.Identifier,
                om,
                equip: false,
                checkInventory: true,
                priorityModifier: 1f,
                spawnItemIfNotFound: false)
            {
                ItemCount = offSubBotItemBefore + 1
            };
            AddHighPriorityObjective(bot, objective);
            result.OffSubDemandIssued = true;
            SetPhase(Phase.WaitingOffSubDemand);
        }

        private void TickWaitingOffSubDemand()
        {
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);

            long scopeDelta =
                bridge.SourceScopeRejections -
                scenarioSourceScopeBase;
            long consumedDelta =
                bridge.PrefetchVirtualConsumed -
                scenarioConsumeBase;
            int botDelta =
                CountItem(testBots[0], remoteOnlyPrefab) -
                offSubBotItemBefore;
            int currentVirtual =
                offSubManager == null
                    ? -1
                    : io.GetVirtualCount(offSubManager, 0);

            if (phaseSeconds >= 2.0f &&
                scopeDelta >= 1 &&
                consumedDelta == 0 &&
                botDelta == 0 &&
                currentVirtual == offSubVirtualBeforeDemand)
            {
                result.OffSubSourceScopePassed = true;
                result.OffSubScopeRejectionDelta = scopeDelta;
                result.OffSubConsumeDelta = consumedDelta;
                result.OffSubVirtualAfterDemand = currentVirtual;
                if (!CheckConservation("off-sub-source")) { return; }
                SetPhase(Phase.SpawningMultiSkuSources);
                return;
            }

            if (phaseSeconds > 12f)
            {
                Fail("off-sub-source-timeout scopeDelta=" +
                     scopeDelta + " consumedDelta=" + consumedDelta +
                     " botDelta=" + botDelta +
                     " beforeVirtual=" + offSubVirtualBeforeDemand +
                     " currentVirtual=" + currentVirtual);
            }
        }

        private void SpawnMultiSkuSources()
        {
            if (testBots.Count < 4)
            {
                Fail("multi-sku-requires-at-least-4-bots");
                return;
            }
            if (Entity.Spawner == null || Submarine.MainSub == null)
            {
                Fail("multi-sku-spawner-or-main-sub-missing");
                return;
            }

            multiSkuCases.Clear();
            multiSkuSpawnCallbacks = 0;
            multiSkuSeededSources = 0;
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            multiSkuPrefetchBase = bridge.PrefetchSucceeded;
            multiSkuHybridPrefetchBase = bridge.HybridPrefetchSucceeded;
            multiSkuManagerBumpBase = bridge.ManagerBumps;

            for (int i = 0; i < MultiSkuIdentifiers.Length; i++)
            {
                string id = MultiSkuIdentifiers[i];
                ItemPrefab prefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
                    p != null &&
                    string.Equals(
                        p.Identifier.ToString(),
                        id,
                        StringComparison.OrdinalIgnoreCase));
                if (prefab == null)
                {
                    Fail("multi-sku-prefab-missing:" + id);
                    return;
                }

                var testCase = new MultiSkuCase
                {
                    Identifier = id,
                    Prefab = prefab,
                    Bot = testBots[i],
                    BotBefore = CountItem(testBots[i], prefab)
                };
                multiSkuCases.Add(testCase);

                Character sourceBot = testBots[i];
                Submarine sourceSub =
                    sourceBot.Submarine ?? Submarine.MainSub;
                var position = sourceBot.Position;
                // Bump mode deliberately preserves vanilla acquisition semantics:
                // keep each source in the requesting bot's real work area so this
                // gate measures cache/refill behavior, not arbitrary path reachability.
                position.X += 24f + i * 6f;
                position.Y += (i % 2) * 8f;
                Entity.Spawner.AddItemToSpawnQueue(
                    boxPrefab,
                    position,
                    sourceSub,
                    onSpawned: item =>
                    {
                        multiSkuSpawnCallbacks++;
                        if (item == null || item.Removed)
                        {
                            testCase.Error = "spawn-null-or-removed";
                            return;
                        }

                        testCase.Box = item;
                        io.TryInitialize();
                        testCase.Manager = io.FindManager(item);
                        if (testCase.Manager == null)
                        {
                            testCase.Error = "manager-missing";
                            return;
                        }

                        bool seeded = io.TryRestoreVirtualCount(
                            testCase.Manager,
                            0,
                            MultiSkuUnitsPerSource,
                            testCase.Prefab.Identifier,
                            100f,
                            0,
                            "QYZCacheMultiSkuSeed",
                            "QYZIOStorageAICacheProbe.cs");
                        testCase.Seeded = seeded;
                        if (seeded) { multiSkuSeededSources++; }
                    });
            }

            result.MultiSkuStarted = true;
            result.MultiSkuIdentifiers =
                string.Join(",", MultiSkuIdentifiers);
            SetPhase(Phase.WaitingMultiSkuSources);
        }

        private int CountMultiSkuPhysical(MultiSkuCase testCase)
        {
            if (testCase?.Box == null || testCase.Box.Removed ||
                testCase.Prefab == null)
            {
                return 0;
            }
            ItemContainer container =
                testCase.Box.GetComponent<ItemContainer>();
            if (container?.Inventory == null) { return 0; }
            return container.Inventory.AllItems.Count(item =>
                item != null &&
                !item.Removed &&
                item.Prefab.Identifier == testCase.Prefab.Identifier);
        }

        private void TickWaitingMultiSkuSources()
        {
            result.MultiSkuSpawnCallbacks = multiSkuSpawnCallbacks;
            result.MultiSkuSeededSources = multiSkuSeededSources;

            if (multiSkuSpawnCallbacks < MultiSkuIdentifiers.Length)
            {
                if (phaseSeconds > 20f)
                {
                    Fail("multi-sku-spawn-timeout callbacks=" +
                         multiSkuSpawnCallbacks);
                }
                return;
            }
            if (multiSkuSeededSources != MultiSkuIdentifiers.Length ||
                multiSkuCases.Any(c => c.Manager == null || !c.Seeded))
            {
                Fail("multi-sku-seed-incomplete seeded=" +
                     multiSkuSeededSources + " errors=" +
                     string.Join("|", multiSkuCases.Select(c =>
                         c.Identifier + ":" + (c.Error ?? ""))));
                return;
            }

            bool stable = true;
            foreach (MultiSkuCase testCase in multiSkuCases)
            {
                int virtualCount =
                    io.GetVirtualCount(testCase.Manager, 0);
                int physicalCount = CountMultiSkuPhysical(testCase);
                testCase.VirtualBeforeDemand = virtualCount;
                testCase.PhysicalBeforeDemand = physicalCount;
                if (virtualCount + physicalCount != MultiSkuUnitsPerSource ||
                    virtualCount < MultiSkuUnitsPerSource - 12)
                {
                    stable = false;
                }
            }

            if (stable && phaseSeconds >= 2f)
            {
                result.MultiSkuVirtualizationPassed = true;
                SetPhase(Phase.IssuingMultiSkuDemands);
                return;
            }

            if (phaseSeconds > 20f)
            {
                Fail("multi-sku-virtualization-not-stable:" +
                     string.Join("|", multiSkuCases.Select(c =>
                         c.Identifier + "=v" + c.VirtualBeforeDemand +
                         "/p" + c.PhysicalBeforeDemand)));
            }
        }

        private void IssueMultiSkuDemands()
        {
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            multiSkuPrefetchBase = bridge.PrefetchSucceeded;
            multiSkuHybridPrefetchBase = bridge.HybridPrefetchSucceeded;
            multiSkuManagerBumpBase = bridge.ManagerBumps;

            foreach (MultiSkuCase testCase in multiSkuCases)
            {
                testCase.BotBefore = CountItem(testCase.Bot, testCase.Prefab);
                AIObjectiveManager om = GetObjectiveManager(testCase.Bot);
                if (om == null)
                {
                    Fail("multi-sku-objective-manager-missing:" +
                         testCase.Identifier);
                    return;
                }

                var objective = new AIObjectiveGetItem(
                    testCase.Bot,
                    testCase.Prefab.Identifier,
                    om,
                    equip: false,
                    checkInventory: true,
                    priorityModifier: 1f,
                    spawnItemIfNotFound: false)
                {
                    BasePriority = AIObjectiveManager.MaxObjectivePriority
                };

                foreach (Item item in Item.ItemList.ToArray())
                {
                    if (item != null &&
                        !item.Removed &&
                        item.Prefab.Identifier == testCase.Prefab.Identifier)
                    {
                        objective.ignoredItems.Add(item);
                    }
                }

                om.AddObjective(objective);
                om.WaitTimer = 0f;
                om.SortObjectives();
            }

            result.MultiSkuDemandsIssued = multiSkuCases.Count;
            SetPhase(Phase.WaitingMultiSkuDemands);
        }

        private void TickWaitingMultiSkuDemands()
        {
            int satisfied = 0;
            int sourcesReady = 0;
            bool conservation = true;
            foreach (MultiSkuCase testCase in multiSkuCases)
            {
                int botDelta = Math.Max(
                    0,
                    CountItem(testCase.Bot, testCase.Prefab) -
                    testCase.BotBefore);
                if (botDelta > 0) { satisfied++; }

                int virtualCount =
                    io.GetVirtualCount(testCase.Manager, 0);
                int physicalCount = CountMultiSkuPhysical(testCase);
                if (botDelta > 0 ||
                    physicalCount > testCase.PhysicalBeforeDemand)
                {
                    sourcesReady++;
                }
                int total = virtualCount + physicalCount + botDelta;
                testCase.FinalVirtual = virtualCount;
                testCase.FinalPhysical = physicalCount;
                testCase.BotDelta = botDelta;
                if (total != MultiSkuUnitsPerSource ||
                    virtualCount < 0)
                {
                    conservation = false;
                }
            }

            result.MultiSkuBotsSatisfied = satisfied;
            result.MultiSkuSourcesReady = sourcesReady;
            BridgeMetricsSnapshot bridge = ReadBridgeMetrics();
            ApplyBridgeMetrics(bridge);
            long prefetchDelta =
                bridge.PrefetchSucceeded - multiSkuPrefetchBase;
            long hybridDelta =
                bridge.HybridPrefetchSucceeded -
                multiSkuHybridPrefetchBase;
            long bumpDelta =
                bridge.ManagerBumps - multiSkuManagerBumpBase;
            result.MultiSkuPrefetchDelta = prefetchDelta;
            result.MultiSkuHybridPrefetchDelta = hybridDelta;
            result.MultiSkuManagerBumpDelta = bumpDelta;

            bool hybridScale =
                bridge.AdaptivePrefetchEnabled &&
                !bridge.DirectPrefetchEnabled &&
                bridge.HybridPrefetchManagerThreshold > 0 &&
                bridge.ManagerCount >=
                    bridge.HybridPrefetchManagerThreshold;
            bool bridgePathPassed = bridge.DirectPrefetchEnabled
                ? prefetchDelta >= MultiSkuIdentifiers.Length
                : hybridScale
                    ? hybridDelta > 0
                    : bumpDelta >= MultiSkuIdentifiers.Length &&
                      bridge.RefillReadySearchResets > 0;

            bool demandSemanticsPassed = bridge.DirectPrefetchEnabled || hybridScale
                ? satisfied == MultiSkuIdentifiers.Length
                : sourcesReady == MultiSkuIdentifiers.Length;

            if (demandSemanticsPassed &&
                conservation &&
                bridgePathPassed)
            {
                result.MultiSkuConservationPassed = true;
                result.MultiSkuPassed = true;
                result.MultiSkuFinalState = string.Join(
                    "|",
                    multiSkuCases.Select(c =>
                        c.Identifier + ":v" + c.FinalVirtual +
                        "/p" + c.FinalPhysical +
                        "/b" + c.BotDelta));
                SetPhase(Phase.WaitingLeaseRestore);
                return;
            }

            if (phaseSeconds > 30f)
            {
                Fail("multi-sku-demand-timeout satisfied=" + satisfied +
                     " sourcesReady=" + sourcesReady +
                     " conservation=" + conservation +
                     " prefetchDelta=" + prefetchDelta +
                     " hybridDelta=" + hybridDelta +
                     " bumpDelta=" + bumpDelta +
                     " state=" + string.Join("|", multiSkuCases.Select(c =>
                         c.Identifier + ":v" + c.FinalVirtual +
                         "/p" + c.FinalPhysical +
                         "/b" + c.BotDelta)));
            }
        }

        private int CountItem(Character bot, ItemPrefab prefab)
        {
            if (bot?.Inventory == null || prefab == null) { return 0; }
            return bot.Inventory.AllItems.Count(item =>
                item != null &&
                !item.Removed &&
                item.Prefab.Identifier == prefab.Identifier);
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

                bool hybridScale =
                    bridge.AdaptivePrefetchEnabled &&
                    !bridge.DirectPrefetchEnabled &&
                    bridge.HybridPrefetchManagerThreshold > 0 &&
                    bridge.ManagerCount >=
                        bridge.HybridPrefetchManagerThreshold;
                bool bridgeClean = bridge.DirectPrefetchEnabled
                    ? result.TagDemandPassed &&
                      result.MultiDemandPassed &&
                      result.FilterRejectRollbackPassed &&
                      result.ConditionRejectPassed &&
                      result.UnsupportedDemandPassed &&
                      result.OffSubSourceScopePassed &&
                      result.MultiSkuPassed &&
                      bridge.ReflectionFailures == 0 &&
                      bridge.PrefetchRestoreFailures == 0 &&
                      bridge.PrefetchQueueFailures == 0 &&
                      bridge.PrefetchCallbackFailures == 0 &&
                      bridge.PrefetchSucceeded >= TargetBotCount
                    : hybridScale
                        ? result.OffSubSourceScopePassed &&
                          result.MultiSkuPassed &&
                          bridge.ReflectionFailures == 0 &&
                          bridge.HybridPrefetchSucceeded > 0 &&
                          bridge.PrefetchRestoreFailures == 0 &&
                          bridge.PrefetchQueueFailures == 0 &&
                          bridge.PrefetchCallbackFailures == 0
                        : result.OffSubSourceScopePassed &&
                          result.MultiSkuPassed &&
                          bridge.ReflectionFailures == 0 &&
                          bridge.ManagerBumps > 0 &&
                          bridge.ImmediateRefillCalls > 0 &&
                          bridge.RefillReadySearchResets > 0 &&
                          bridge.PrefetchSucceeded == 0 &&
                          bridge.PrefetchVirtualConsumed == 0 &&
                          bridge.PrefetchRestoreFailures == 0 &&
                          bridge.PrefetchQueueFailures == 0 &&
                          bridge.PrefetchCallbackFailures == 0;

                if (!result.LeaseRestorePassed)
                {
                    if (phaseSeconds > 15f)
                    {
                        Fail("lease-restore-timeout active=" + bridge.ActiveLeases);
                    }
                    return;
                }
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
            result.BridgeDirectPrefetchEnabled = m.DirectPrefetchEnabled;
            result.BridgeAdaptivePrefetchEnabled = m.AdaptivePrefetchEnabled;
            result.BridgeHybridPrefetchManagerThreshold =
                m.HybridPrefetchManagerThreshold;
            result.BridgeHybridPrefetchActivations =
                m.HybridPrefetchActivations;
            result.BridgeHybridPrefetchAttempts =
                m.HybridPrefetchAttempts;
            result.BridgeHybridPrefetchSucceeded =
                m.HybridPrefetchSucceeded;
            result.BridgeHybridPrefetchFallbackBumps =
                m.HybridPrefetchFallbackBumps;
            result.BridgeManagerCount = m.ManagerCount;
            result.BridgeGetItemObjectives = m.GetItemObjectives;
            result.BridgeUnresolvedGetItemObjectives = m.UnresolvedGetItemObjectives;
            result.BridgeVirtualDemandMatches = m.VirtualDemandMatches;
            result.BridgeSourceScopeRejections = m.SourceScopeRejections;
            result.BridgeSourceTeamRejections = m.SourceTeamRejections;
            result.BridgeSourceIllegitimateRejections =
                m.SourceIllegitimateRejections;
            result.BridgeManagerBumps = m.ManagerBumps;
            result.BridgeImmediateRefillCalls = m.ImmediateRefillCalls;
            result.BridgeImmediateRefillQueued = m.ImmediateRefillQueued;
            result.BridgeObjectiveSearchResets = m.ObjectiveSearchResets;
            result.BridgeRefillRescansScheduled = m.RefillRescansScheduled;
            result.BridgeRefillRescanAwaitPolls = m.RefillRescanAwaitPolls;
            result.BridgeRefillReadySearchResets = m.RefillReadySearchResets;
            result.BridgeRefillTimeoutSearchResets = m.RefillTimeoutSearchResets;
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
                WriteTextAtomically(ResultPath, JsonSerializer.Serialize(result,
                    new JsonSerializerOptions { WriteIndented = true }));
            }
            catch { }
        }

        private static void WriteTextAtomically(string path, string contents)
        {
            string tempPath = path + ".tmp";
            File.WriteAllText(tempPath, contents);
            File.Move(tempPath, path, true);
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

        private sealed class MultiSkuCase
        {
            public string Identifier = "";
            public ItemPrefab Prefab;
            public Character Bot;
            public Item Box;
            public object Manager;
            public bool Seeded;
            public string Error = "";
            public int BotBefore;
            public int VirtualBeforeDemand;
            public int PhysicalBeforeDemand;
            public int FinalVirtual;
            public int FinalPhysical;
            public int BotDelta;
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
            public bool DirectPrefetchEnabled { get; set; }
            public bool AdaptivePrefetchEnabled { get; set; }
            public int HybridPrefetchManagerThreshold { get; set; }
            public long HybridPrefetchActivations { get; set; }
            public long HybridPrefetchAttempts { get; set; }
            public long HybridPrefetchSucceeded { get; set; }
            public long HybridPrefetchFallbackBumps { get; set; }
            public int ManagerCount { get; set; }
            public long GetItemObjectives { get; set; }
            public long UnresolvedGetItemObjectives { get; set; }
            public long VirtualDemandMatches { get; set; }
            public long SourceScopeRejections { get; set; }
            public long SourceTeamRejections { get; set; }
            public long SourceIllegitimateRejections { get; set; }
            public long ManagerBumps { get; set; }
            public long ImmediateRefillCalls { get; set; }
            public long ImmediateRefillQueued { get; set; }
            public long ObjectiveSearchResets { get; set; }
            public long RefillRescansScheduled { get; set; }
            public long RefillRescanAwaitPolls { get; set; }
            public long RefillReadySearchResets { get; set; }
            public long RefillTimeoutSearchResets { get; set; }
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
            public int ConfiguredBotCount { get; set; }
            public int ConfiguredBoxCount { get; set; }
            public int ConfiguredUnitsPerBox { get; set; }
            public long ConfiguredLogicalUnits { get; set; }
            public int ConfiguredMaxPhysical { get; set; }
            public int ConfiguredMaxRealGrowth { get; set; }
            public string PersistenceMode { get; set; } = "";
            public int PersistenceMarkerUnits { get; set; }
            public bool PersistenceSeeded { get; set; }
            public string PersistenceBoxEntityId { get; set; } = "";
            public string PersistenceHostEntityId { get; set; } = "";
            public string PersistenceHostIdentifier { get; set; } = "";
            public bool PersistenceNestedInSavedInventory { get; set; }
            public bool PersistenceFriendlyOutpost { get; set; }
            public bool PersistenceSaveAndQuitRequested { get; set; }
            public bool PersistenceSaveAndQuitReturned { get; set; }
            public int PersistenceBoxesSeen { get; set; }
            public int PersistenceMatchedBoxes { get; set; }
            public int PersistenceVirtualUnits { get; set; }
            public string PersistenceError { get; set; } = "";
            public string SelectedSubmarine { get; set; } = "";
            public bool IoStorageAssemblyLoaded { get; set; }
            public bool BoxPrefabFound { get; set; }
            public bool SteelPrefabFound { get; set; }
            public int BotsObserved { get; set; }
            public int BaseRealItemCount { get; set; }
            public int SpawnCallbacks { get; set; }
            public int SeededBoxes { get; set; }
            public int StressManagerRefs { get; set; }
            public int StressUniqueManagerRefs { get; set; }
            public int StressUniqueBoxRefs { get; set; }
            public long LogicalUnitsBeforeDemand { get; set; }
            public long VirtualUnitsBeforeDemand { get; set; }
            public int PhysicalSteelBeforeDemand { get; set; }
            public int RealItemCountAfterStress { get; set; }
            public int RealItemGrowthForStress { get; set; }
            public int PeakRealItemCount { get; set; }
            public int MaxPhysicalSteelObserved { get; set; }
            public bool StressEntityBoundPassed { get; set; }
            public bool QbaVirtualStockReaderAvailable { get; set; }
            public int QbaVirtualStockReaderFailures { get; set; }
            public int QbaVirtualManagersDiscovered { get; set; }
            public int QbaVirtualRegistryManagersAdded { get; set; }
            public int QbaVirtualRegistryMembersScanned { get; set; }
            public int QbaVirtualManagersSeen { get; set; }
            public int QbaVirtualManagersExcluded { get; set; }
            public int QbaStressManagersInScope { get; set; }
            public int QbaStressManagersOutOfScope { get; set; }
            public int QbaStressManagersSeen { get; set; }
            public long QbaScopedVirtualSteelExpected { get; set; }
            public int QbaScopedPhysicalSteelExpected { get; set; }
            public long QbaScopedLogicalSteelExpected { get; set; }
            public string QbaVirtualExcludedOwnerDiagnostics { get; set; } = "";
            public string QbaVirtualMissingManagerDiagnostics { get; set; } = "";
            public double QbaVirtualStockReaderMs { get; set; }
            public long QbaVirtualSteelSeen { get; set; }
            public long QbaLogicalSteelSeen { get; set; }
            public bool QbaVirtualInventoryAccountingPassed { get; set; }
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
            public bool BridgeDirectPrefetchEnabled { get; set; }
            public bool BridgeAdaptivePrefetchEnabled { get; set; }
            public int BridgeHybridPrefetchManagerThreshold { get; set; }
            public long BridgeHybridPrefetchActivations { get; set; }
            public long BridgeHybridPrefetchAttempts { get; set; }
            public long BridgeHybridPrefetchSucceeded { get; set; }
            public long BridgeHybridPrefetchFallbackBumps { get; set; }
            public int BridgeManagerCount { get; set; }
            public long BridgeGetItemObjectives { get; set; }
            public long BridgeUnresolvedGetItemObjectives { get; set; }
            public long BridgeVirtualDemandMatches { get; set; }
            public long BridgeSourceScopeRejections { get; set; }
            public long BridgeSourceTeamRejections { get; set; }
            public long BridgeSourceIllegitimateRejections { get; set; }
            public long BridgeManagerBumps { get; set; }
            public long BridgeImmediateRefillCalls { get; set; }
            public long BridgeImmediateRefillQueued { get; set; }
            public long BridgeObjectiveSearchResets { get; set; }
            public long BridgeRefillRescansScheduled { get; set; }
            public long BridgeRefillRescanAwaitPolls { get; set; }
            public long BridgeRefillReadySearchResets { get; set; }
            public long BridgeRefillTimeoutSearchResets { get; set; }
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
            public bool OffSubSourceSpawnRequested { get; set; }
            public bool OffSubSourceSeeded { get; set; }
            public string OffSubSourceError { get; set; } = "";
            public string OffSubItemId { get; set; } = "";
            public int OffSubVirtualBeforeDemand { get; set; }
            public bool QbaOffSubReaderScopePassed { get; set; }
            public long QbaOffSubUnitsLeaked { get; set; }
            public bool OffSubDemandIssued { get; set; }
            public bool OffSubSourceScopePassed { get; set; }
            public long OffSubScopeRejectionDelta { get; set; }
            public long OffSubConsumeDelta { get; set; }
            public int OffSubVirtualAfterDemand { get; set; }
            public bool MultiSkuStarted { get; set; }
            public string MultiSkuIdentifiers { get; set; } = "";
            public int MultiSkuSpawnCallbacks { get; set; }
            public int MultiSkuSeededSources { get; set; }
            public bool MultiSkuVirtualizationPassed { get; set; }
            public int MultiSkuDemandsIssued { get; set; }
            public int MultiSkuBotsSatisfied { get; set; }
            public int MultiSkuSourcesReady { get; set; }
            public long MultiSkuPrefetchDelta { get; set; }
            public long MultiSkuHybridPrefetchDelta { get; set; }
            public long MultiSkuManagerBumpDelta { get; set; }
            public bool MultiSkuConservationPassed { get; set; }
            public bool MultiSkuPassed { get; set; }
            public string MultiSkuFinalState { get; set; } = "";
            public string LastConservationStage { get; set; } = "";
            public long LastConservationTotal { get; set; }
            public string LastBridgeMetricsReadError { get; set; } = "";
            public string LastPrefabResolveError { get; set; } = "";
        }
    }
}
