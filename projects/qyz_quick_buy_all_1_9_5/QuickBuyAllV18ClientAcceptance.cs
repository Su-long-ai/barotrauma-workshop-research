#if QYZ_V18_CLIENT_ACCEPTANCE
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Plugins;
using Microsoft.Xna.Framework;
using QYZ.QuickBuyAll.V16;
using QYZ.QuickBuyAll.V18;

namespace QuickBuyAllMod
{
    public sealed partial class QuickBuyAllPlugin
    {
        private bool active;
        private bool capacityDiagnostic;
        private int stage;
        private int ticks;
        private Snapshot beforePreview;
        private Snapshot afterPreview;
        private Snapshot afterFirst;
        private Snapshot afterSecond;
        private Snapshot afterReload;
        private Snapshot afterReloadSecond;
        private Snapshot afterSecondReload;
        private Snapshot stabilityCandidate;
        private int stabilityTicks;

        private static readonly string ModDir = Path.Combine("LocalMods", "QuickBuyAll");
        private static readonly string RequestPath = Path.Combine(ModDir, "acceptance_v18_request.flag");
        private static readonly string ResultPath = Path.Combine(ModDir, "acceptance_v18_client_result.json");
        private static readonly string ProgressPath = Path.Combine(ModDir, "acceptance_v18_progress.json");
        private static readonly string CapacityRequestPath = Path.Combine(ModDir, "capacity_v181_request.flag");
        private static readonly string CapacityResultPath = Path.Combine(ModDir, "capacity_v181_result.json");

        partial void ArmV18ClientAcceptanceIfRequested()
        {
            capacityDiagnostic = File.Exists(CapacityRequestPath);
            if (!capacityDiagnostic && !File.Exists(RequestPath)) { return; }

            try
            {
                if (capacityDiagnostic) { File.Delete(CapacityRequestPath); }
                else { File.Delete(RequestPath); }
            }
            catch { }

            active = true;
            WriteProgress("armed");
            hookService.RegisterHook<PluginOnPreUpdateDelegate>(OnV18AcceptanceTick);
            consoleService?.NewMessage(
                capacityDiagnostic
                    ? "QYZ QuickBuyAll v1.8.1 read-only capacity diagnostic armed."
                    : "QYZ QuickBuyAll v1.8.1 disposable client acceptance armed.",
                Color.Orange);
        }

        private void OnV18AcceptanceTick(float deltaTime)
        {
            if (!active) { return; }
            try
            {
                ticks++;
                if (ticks == 1 || ticks % 120 == 0)
                {
                    WriteProgress("tick");
                }
                switch (stage)
                {
                    case 0:
                        if (!GameMain.Instance.HasLoaded || GameMain.GameSession != null) { return; }
                        if (capacityDiagnostic) { LoadCapacityDiagnosticSave(); }
                        else { LoadDisposableSave(); }
                        stage = 1; ticks = 0; return;

                    case 1:
                        if (!TryStableSnapshot(out beforePreview)) { return; }
                        if (capacityDiagnostic)
                        {
                            WriteCapacityDiagnostic(beforePreview);
                            active = false;
                            return;
                        }
                        ExecuteConsoleCommand("buylogpreview");
                        stage = 2; ticks = 0; return;

                    case 2:
                        if (ticks < 20 || !TrySnapshot(out afterPreview)) { return; }
                        ExecuteConsoleCommand("buyallstation");
                        stage = 3; ticks = 0; return;

                    case 3:
                        if (ticks < 20 || !TrySnapshot(out afterFirst)) { return; }
                        ExecuteConsoleCommand("buyallstation");
                        stage = 4; ticks = 0; return;

                    case 4:
                        if (ticks < 20 || !TrySnapshot(out afterSecond)) { return; }
                        SaveRuntimeSubAndReload();
                        stage = 5; ticks = 0; return;

                    case 5:
                        if (!TryStableSnapshot(out afterReload)) { return; }
                        ExecuteConsoleCommand("buyallstation");
                        stage = 6; ticks = 0; return;

                    case 6:
                        if (ticks < 20 || !TrySnapshot(out afterReloadSecond)) { return; }
                        SaveRuntimeSubAndReload();
                        stage = 7; ticks = 0; return;

                    case 7:
                        if (!TryStableSnapshot(out afterSecondReload)) { return; }
                        ExecuteConsoleCommand("buyallstation");
                        stage = 8; ticks = 0; return;

                    case 8:
                        if (ticks < 20 || !TrySnapshot(out var afterSecondReloadBuy)) { return; }
                        WriteResult(afterSecondReloadBuy);
                        active = false;
                        return;
                }
            }
            catch (Exception ex)
            {
                WriteFailure(ex);
                active = false;
            }
        }

        private void WriteProgress(string note)
        {
            try
            {
                bool hasLoaded = false;
                string screen = "";
                try { hasLoaded = GameMain.Instance?.HasLoaded == true; } catch { }
                try { screen = Screen.Selected?.GetType().Name ?? ""; } catch { }

                File.WriteAllText(
                    ProgressPath,
                    JsonSerializer.Serialize(new
                    {
                        utc = DateTime.UtcNow.ToString("O"),
                        note = note ?? "",
                        stage,
                        ticks,
                        active,
                        capacity_diagnostic = capacityDiagnostic,
                        game_has_loaded = hasLoaded,
                        has_game_session = GameMain.GameSession != null,
                        selected_screen = screen
                    }, new JsonSerializerOptions { WriteIndented = true }));
            }
            catch { }
        }

        private void SaveRuntimeSubAndReload()
        {
            GameSession session = GameMain.GameSession
                ?? throw new InvalidOperationException("No game session while refreshing runtime submarine snapshot.");
            Submarine runtimeSub = session.Submarine ?? Submarine.MainSub
                ?? throw new InvalidOperationException("No runtime submarine while refreshing save snapshot.");

            // Match SinglePlayerCampaign's successful transition/save path:
            // serialize the live runtime submarine first, then save the campaign.
            session.SubmarineInfo = new SubmarineInfo(runtimeSub);
            CampaignDataPath reloadPath = session.DataPath;
            SaveUtil.SaveGame(reloadPath);
            ResetStability();
            SaveUtil.LoadGame(reloadPath);
        }

        private static void ExecuteConsoleCommand(string command)
        {
            var type = typeof(GameMain).Assembly.GetType("Barotrauma.DebugConsole", throwOnError: true);
            var method = type.GetMethod(
                "ExecuteCommand",
                System.Reflection.BindingFlags.Static |
                System.Reflection.BindingFlags.Public |
                System.Reflection.BindingFlags.NonPublic,
                binder: null,
                types: new[] { typeof(string) },
                modifiers: null);
            if (method == null) { throw new MissingMethodException("Barotrauma.DebugConsole.ExecuteCommand(string)"); }
            method.Invoke(null, new object[] { command });
        }

        private static void LoadCapacityDiagnosticSave()
        {
            string root = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Daedalic Entertainment GmbH",
                "Barotrauma");
            string save = Path.Combine(root, "QYZ_CAPACITY_DIAGNOSTIC.save");
            if (!File.Exists(save)) { throw new FileNotFoundException("Capacity diagnostic save copy not found.", save); }
            SaveUtil.LoadGame(CampaignDataPath.CreateRegular(save));
        }

        private static void WriteCapacityDiagnostic(Snapshot snapshot)
        {
            File.WriteAllText(CapacityResultPath, JsonSerializer.Serialize(new
            {
                status = "PASS",
                generated_at = DateTime.Now.ToString("O"),
                save_copy = "QYZ_CAPACITY_DIAGNOSTIC.save",
                read_only = true,
                physical_entities = snapshot.PhysicalTotal,
                structural_baseline = snapshot.StructuralBaseline,
                fixed_storage_containers = snapshot.FixedStorageContainers,
                fixed_storage_slots = snapshot.FixedStorageSlots,
                budget_soft = snapshot.BudgetSoft,
                budget_warning = snapshot.BudgetWarning,
                budget_hard = snapshot.BudgetHard,
                pending_total = snapshot.PendingTotal,
                balance = snapshot.Balance
            }, new JsonSerializerOptions { WriteIndented = true }));
        }

        private static void LoadDisposableSave()
        {
            string root = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Daedalic Entertainment GmbH",
                "Barotrauma");
            string save = Path.Combine(root, "QYZ_B1_CLIENT_ACCEPTANCE.save");
            if (!File.Exists(save)) { throw new FileNotFoundException("Disposable acceptance save not found.", save); }
            SaveUtil.LoadGame(CampaignDataPath.CreateRegular(save));
        }

        private bool TrySnapshot(out Snapshot snapshot)
        {
            snapshot = null;
            var campaign = GameMain.GameSession?.Campaign;
            var location = campaign?.Map?.CurrentLocation;
            var cargo = campaign?.CargoManager;
            var sub = Submarine.MainSub;
            if (campaign == null || location?.Stores == null || location.Stores.Count == 0 ||
                cargo == null || sub == null) { return false; }

            var pendingEntries = new List<QYZ.QuickBuyAll.V17.PendingPurchaseEntry>();
            foreach (var store in location.Stores.Values)
            {
                if (store == null) { continue; }
                foreach (PurchasedItem purchase in
                    cargo.GetPurchasedItems(store) ?? new List<PurchasedItem>())
                {
                    if (purchase?.ItemPrefab == null) { continue; }
                    pendingEntries.Add(new QYZ.QuickBuyAll.V17.PendingPurchaseEntry
                    {
                        ItemId = purchase.ItemPrefab.Identifier.ToString(),
                        Quantity = purchase.Quantity,
                        Delivered = purchase.Delivered
                    });
                }
            }
            Dictionary<string, int> pendingCounts =
                QYZ.QuickBuyAll.V17.PendingPurchasePolicy.BuildCounts(
                    pendingEntries,
                    out int pendingTotal);
            var pendingById = new SortedDictionary<string, int>(
                pendingCounts,
                StringComparer.OrdinalIgnoreCase);

            var onboardById = new SortedDictionary<string, int>(StringComparer.OrdinalIgnoreCase);

            // Match production stock accounting exactly: portable submarine stock plus
            // recursively nested crew-carried/equipped inventory. Installed structures
            // are not spare stock and must not influence duplicate-purchase assertions.
            List<Item> logisticsItems = GetV192LogisticsInventoryItems();
            int onboardTotal = 0;
            foreach (Item item in logisticsItems)
            {
                if (item?.Prefab == null) { continue; }
                string id = item.Prefab.Identifier.ToString();
                onboardById.TryGetValue(id, out int old);
                onboardById[id] = old + 1;
                onboardTotal++;
            }

            var allSubItems = sub.GetItems(alsoFromConnectedSubs: true)
                .Where(item => item?.Prefab != null)
                .ToList();
            int physicalTotal = allSubItems.Count;

            // Ask the same production planner what SHOULD be bought before the
            // acceptance action. A no-op F8 must not pass when the planner has
            // actionable deficits.
            Dictionary<string, int> productionOnboard =
                GetCurrentSubCounts(out int productionTotal, out int productionManaged);
            Dictionary<string, int> productionPending =
                GetPendingCounts(location, cargo, out int productionPendingTotal);
            QYZ.QuickBuyAll.V17.BuyCrateReservations productionCartReservations =
                GetBuyCrateReservations(location, cargo);
            string[] expectedConsumablePurchaseIds = Array.Empty<string>();
            string[] requiredAmmoPurchaseIds = Array.Empty<string>();

            // Mirror TryCreateContext + ExecuteV17Restock on a cloned adaptive state.
            // The oracle must not mutate the live learning/station ledger before the
            // production command executes, but it must see the same epoch reset,
            // observation update, V18 guards and cash-reserve pinning.
            // Full production-planner simulation is expensive against the complete
            // mod registry. Run it only on the final stable sample used as beforePreview,
            // not on every stability tick or on post-action snapshots.
            if (stage == 1 && stabilityTicks >= 179)
            {
                SmartState livePlanningState = state;
                state = CloneState(state);
                try
                {
                    PrepareV17StationPurchaseLedger(location);
                    ObserveConsumption(
                        productionOnboard,
                        productionPending,
                        productionTotal,
                        productionManaged,
                        productionPendingTotal);

                    Dictionary<string, int> productionFutureReserved =
                        QYZ.QuickBuyAll.V17.BuyCrateReservationPolicy.MergeWithPending(
                            productionPending,
                            productionCartReservations);
                    List<Need> productionNeeds =
                        BuildNeeds(
                            location,
                            cargo,
                            productionOnboard,
                            productionFutureReserved,
                            productionCartReservations,
                            onlyStore: null);
                    int productionCrewCount = GetV192CrewCount();
                    IOStorageVirtualStockSnapshot productionVirtualStock =
                        GetV192VirtualStockSnapshot(logisticsItems);
                    List<StockSignal> productionSignals = productionNeeds
                        .Where(IsV192AutoManagedNeed)
                        .Select(n => BuildV16Signal(n, logisticsItems, productionCrewCount))
                        .ToList();

                    ApplyV192CapabilityDemand(
                        productionSignals,
                        productionNeeds,
                        logisticsItems,
                        productionFutureReserved,
                        productionVirtualStock,
                        productionCrewCount);

                    try
                    {
                        productionSignals = ApplyV18ConsumableGuards(
                            productionSignals,
                            productionNeeds,
                            productionOnboard,
                            productionFutureReserved,
                            productionTotal,
                            logisticsItems);
                    }
                    catch
                    {
                        // Production deliberately falls back to the proven V17 signal set.
                    }

                    long productionStartingBalanceLong = campaign.GetBalance();
                    int productionStartingBalance = (int)Math.Max(
                        0,
                        Math.Min(int.MaxValue, productionStartingBalanceLong));
                    var planningContext = new QYZ.QuickBuyAll.V16.SmartBuyContext
                    {
                        Profile = V17Profile,
                        Balance = productionStartingBalance,
                        CrewCount = productionCrewCount,
                        ShipScale = 1.0,
                        DepartureEnvironmentRisk = EstimateV17EnvironmentRisk(location),
                        RecentOperationalStress = 0.0,
                        ManagedOwnedTotal = Math.Max(
                            0,
                            productionManaged +
                            productionPendingTotal +
                            productionCartReservations.TotalQuantity),
                        DelegateDurableExecutionToTradePolicy = true,
                        AllowNewNovelTypes = !(state?.StationRestockExecuted ?? false)
                    };
                    planningContext.CashReserveOverride =
                        QYZ.QuickBuyAll.V17.BuyCrateReservationPolicy.CombinedCashReserve(
                            planningContext.CashReserveAmount,
                            productionCartReservations.ReservedCost);

                    var planningCycle = new QYZ.QuickBuyAll.V17.StationTradeCycle(
                        location.MapIndex);
                    QYZ.QuickBuyAll.V16.SmartBuyContext pinnedPlanningContext =
                        planningCycle.OpenConsumablePurchase(planningContext);
                    QYZ.QuickBuyAll.V16.PurchasePlan expectedConsumablePlan =
                        QYZ.QuickBuyAll.V16.SmartBuyPolicy.BuildPlan(
                            pinnedPlanningContext,
                            productionSignals);

                    expectedConsumablePurchaseIds = expectedConsumablePlan.Lines
                        .Where(line => line != null && line.Quantity > 0)
                        .Select(line => line.ItemId)
                        .Distinct(StringComparer.OrdinalIgnoreCase)
                        .OrderBy(id => id, StringComparer.OrdinalIgnoreCase)
                        .ToArray();
                    requiredAmmoPurchaseIds = productionSignals
                        .Where(signal =>
                            signal != null &&
                            signal.Kind == QYZ.QuickBuyAll.V16.SupplyKind.Ammo &&
                            signal.EquipmentCompatible &&
                            signal.FamilyTarget > signal.FamilyOwned &&
                            signal.Available > 0)
                        .Select(signal => signal.ItemId)
                        .Distinct(StringComparer.OrdinalIgnoreCase)
                        .OrderBy(id => id, StringComparer.OrdinalIgnoreCase)
                        .ToArray();
                }
                finally
                {
                    state = livePlanningState;
                }

            }

            EntityBudgetProfile budget = BuildV18EntityBudgetProfile(
                allSubItems,
                physicalTotal);

            var soldInstanceKeys = new SortedSet<string>(StringComparer.Ordinal);
            foreach (Location.StoreInfo store in location.Stores.Values)
            {
                if (store == null) { continue; }
                foreach (SoldItem sold in cargo.GetSoldItems(store) ?? new List<SoldItem>())
                {
                    if (sold == null || sold.ID == Entity.NullEntityID) { continue; }
                    soldInstanceKeys.Add(sold.ID.ToString());
                }
            }

            snapshot = new Snapshot
            {
                Balance = campaign.GetBalance(),
                PendingTotal = pendingTotal,
                OnboardTotal = onboardTotal,
                PhysicalTotal = physicalTotal,
                StoreCount = location.Stores.Count,
                CharacterCount = GetV192CrewCharacters().Count,
                BudgetSoft = budget.Soft,
                BudgetWarning = budget.Warning,
                BudgetHard = budget.Hard,
                StructuralBaseline = budget.StructuralBaseline,
                FixedStorageSlots = budget.FixedStorageSlots,
                FixedStorageContainers = budget.FixedStorageContainers,
                PendingById = pendingById,
                OnboardById = onboardById,
                ExpectedConsumablePurchaseIds = expectedConsumablePurchaseIds,
                RequiredAmmoPurchaseIds = requiredAmmoPurchaseIds,
                TrackedSources = BuildTrackedSources(logisticsItems),
                SoldInstanceKeys = soldInstanceKeys.ToArray()
            };
            return true;
        }

        private static SortedDictionary<string, List<string>> BuildTrackedSources(List<Item> items)
        {
            var tracked = new HashSet<string>(new[]
            {
                "divingsuit",
                "oxygentank",
                "advancedarmor_night_vision_goggles"
            }, StringComparer.OrdinalIgnoreCase);
            var result = new SortedDictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);
            var crew = new HashSet<Character>(GetV192CrewCharacters());

            foreach (Item item in items ?? new List<Item>())
            {
                if (item?.Prefab == null) { continue; }
                string id = item.Prefab.Identifier.ToString();
                if (!tracked.Contains(id)) { continue; }

                Entity rootOwner = null;
                try { rootOwner = item.GetRootInventoryOwner(); } catch { }

                string root = "none";
                if (rootOwner is Character ch)
                {
                    root = "character:" + (ch.Name ?? "") +
                        "|actualCrew=" + (crew.Contains(ch) ? "1" : "0") +
                        "|team=" + ch.TeamID;
                }
                else if (rootOwner is Item rootItem)
                {
                    root = "item:" + rootItem.Prefab?.Identifier;
                }

                string parent = "none";
                try
                {
                    if (item.ParentInventory?.Owner is Character pch)
                    {
                        parent = "character:" + (pch.Name ?? "") +
                            "|actualCrew=" + (crew.Contains(pch) ? "1" : "0");
                    }
                    else if (item.ParentInventory?.Owner is Item pit)
                    {
                        parent = "item:" + pit.Prefab?.Identifier;
                    }
                    else if (item.ParentInventory?.Owner != null)
                    {
                        parent = item.ParentInventory.Owner.GetType().Name;
                    }
                }
                catch { }

                string sub = item.Submarine == null
                    ? "null"
                    : (item.Submarine.Info?.Name ?? "") +
                      "|type=" + item.Submarine.Info?.Type +
                      "|isPlayer=" + (item.Submarine.Info?.IsPlayer == true ? "1" : "0") +
                      "|team=" + item.Submarine.TeamID;

                string line =
                    "entity=" + item.ID +
                    "|sub=" + sub +
                    "|root=" + root +
                    "|parent=" + parent +
                    "|spawnedNonPlayer=" + (item.SpawnedInNonPlayerOutpostOrSubmarine ? "1" : "0") +
                    "|condition=" + item.Condition.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture);

                if (!result.TryGetValue(id, out List<string> list))
                {
                    list = new List<string>();
                    result[id] = list;
                }
                list.Add(line);
            }

            foreach (List<string> list in result.Values)
            {
                list.Sort(StringComparer.Ordinal);
            }
            return result;
        }
        private void ResetStability()
        {
            stabilityCandidate = null;
            stabilityTicks = 0;
        }

        private bool TryStableSnapshot(out Snapshot stable)
        {
            stable = null;
            if (!TrySnapshot(out Snapshot current) || current.CharacterCount <= 0)
            {
                ResetStability();
                return false;
            }

            bool same =
                stabilityCandidate != null &&
                current.Balance == stabilityCandidate.Balance &&
                current.PendingTotal == stabilityCandidate.PendingTotal &&
                current.OnboardTotal == stabilityCandidate.OnboardTotal &&
                current.PhysicalTotal == stabilityCandidate.PhysicalTotal &&
                current.StoreCount == stabilityCandidate.StoreCount &&
                current.CharacterCount == stabilityCandidate.CharacterCount;

            if (!same)
            {
                stabilityCandidate = current;
                stabilityTicks = 1;
                return false;
            }

            stabilityTicks++;
            stabilityCandidate = current;
            if (stabilityTicks < 180)
            {
                return false;
            }

            stable = current;
            ResetStability();
            return true;
        }
        private void WriteResult(Snapshot afterSecondReloadBuy)
        {
            bool previewNoMutation =
                afterPreview.Balance == beforePreview.Balance &&
                afterPreview.PendingTotal == beforePreview.PendingTotal &&
                afterPreview.OnboardTotal == beforePreview.OnboardTotal &&
                GetPositiveSoldDeltaIds(beforePreview, afterPreview).Count == 0;

            int firstPendingDelta = afterFirst.PendingTotal - afterPreview.PendingTotal;
            int secondPendingDelta = afterSecond.PendingTotal - afterFirst.PendingTotal;
            int postReloadPendingDelta = afterReloadSecond.PendingTotal - afterReload.PendingTotal;
            int secondReloadPendingDelta =
                afterSecondReloadBuy.PendingTotal - afterSecondReload.PendingTotal;

            HashSet<string> firstPurchaseIds = GetPositivePendingDeltaIds(
                beforePreview,
                afterFirst);
            HashSet<string> postReloadPurchaseIds = GetPositivePendingDeltaIds(
                afterReload,
                afterReloadSecond);
            HashSet<string> secondReloadPurchaseIds = GetPositivePendingDeltaIds(
                afterSecondReload,
                afterSecondReloadBuy);

            HashSet<string> firstSaleIds = GetPositiveSoldDeltaIds(
                afterPreview,
                afterFirst);
            HashSet<string> immediateRepeatSaleIds = GetPositiveSoldDeltaIds(
                afterFirst,
                afterSecond);
            HashSet<string> postReloadSaleIds = GetPositiveSoldDeltaIds(
                afterReload,
                afterReloadSecond);
            HashSet<string> secondReloadSaleIds = GetPositiveSoldDeltaIds(
                afterSecondReload,
                afterSecondReloadBuy);

            // A first transaction may legitimately net-gain money when safe auto-sale
            // exceeds purchase spend. Every repeat at the same station epoch must be
            // fully idempotent across immediate presses and native save/reload.
            bool firstBalanceMovementExplained =
                afterFirst.Balance <= afterPreview.Balance ||
                firstSaleIds.Count > 0;

            bool immediateNoDuplicate =
                secondPendingDelta == 0 &&
                immediateRepeatSaleIds.Count == 0 &&
                afterSecond.Balance == afterFirst.Balance;

            bool postReloadNoDuplicate =
                postReloadPurchaseIds.Count == 0 &&
                postReloadSaleIds.Count == 0 &&
                afterReloadSecond.Balance == afterReload.Balance &&
                secondReloadPurchaseIds.Count == 0 &&
                secondReloadSaleIds.Count == 0 &&
                afterSecondReloadBuy.Balance == afterSecondReload.Balance &&
                !firstPurchaseIds.Overlaps(postReloadPurchaseIds) &&
                !firstPurchaseIds.Overlaps(secondReloadPurchaseIds);

            bool reloadPreservedPurchasedItems =
                PurchasedItemsSurvivedReload(afterReload) &&
                PurchasedItemsSurvivedReload(afterSecondReload);

            var expectedConsumableIds = new HashSet<string>(
                beforePreview.ExpectedConsumablePurchaseIds ?? Array.Empty<string>(),
                StringComparer.OrdinalIgnoreCase);
            var requiredAmmoIds = new HashSet<string>(
                beforePreview.RequiredAmmoPurchaseIds ?? Array.Empty<string>(),
                StringComparer.OrdinalIgnoreCase);

            bool expectedPurchaseExecuted =
                expectedConsumableIds.Count == 0 ||
                (firstPendingDelta > 0 &&
                 firstPurchaseIds.Overlaps(expectedConsumableIds));
            bool criticalAmmoPurchaseSatisfied =
                requiredAmmoIds.Count == 0 ||
                (firstPendingDelta > 0 &&
                 firstPurchaseIds.Overlaps(requiredAmmoIds));

            bool passed =
                previewNoMutation &&
                expectedPurchaseExecuted &&
                criticalAmmoPurchaseSatisfied &&
                immediateNoDuplicate &&
                postReloadNoDuplicate &&
                reloadPreservedPurchasedItems &&
                firstBalanceMovementExplained;

            File.WriteAllText(ResultPath, JsonSerializer.Serialize(new
            {
                status = passed ? "PASS" : "FAIL",
                generated_at = DateTime.Now.ToString("O"),
                save = "QYZ_B1_CLIENT_ACCEPTANCE.save",
                preview_no_mutation = previewNoMutation,
                before_preview = beforePreview,
                after_preview = afterPreview,
                after_first = afterFirst,
                after_second = afterSecond,
                after_reload = afterReload,
                after_reload_second = afterReloadSecond,
                after_second_reload = afterSecondReload,
                after_second_reload_buy = afterSecondReloadBuy,
                first_purchase_pending_delta = firstPendingDelta,
                second_immediate_pending_delta = secondPendingDelta,
                post_reload_new_shortage_pending_delta = postReloadPendingDelta,
                second_reload_new_shortage_pending_delta = secondReloadPendingDelta,
                expected_consumable_purchase_ids =
                    expectedConsumableIds.OrderBy(x => x).ToArray(),
                required_ammo_purchase_ids =
                    requiredAmmoIds.OrderBy(x => x).ToArray(),
                first_purchase_ids = firstPurchaseIds.OrderBy(x => x).ToArray(),
                first_sale_instance_ids = firstSaleIds.OrderBy(x => x).ToArray(),
                immediate_repeat_sale_instance_ids =
                    immediateRepeatSaleIds.OrderBy(x => x).ToArray(),
                post_reload_purchase_ids =
                    postReloadPurchaseIds.OrderBy(x => x).ToArray(),
                post_reload_sale_instance_ids =
                    postReloadSaleIds.OrderBy(x => x).ToArray(),
                second_reload_purchase_ids =
                    secondReloadPurchaseIds.OrderBy(x => x).ToArray(),
                second_reload_sale_instance_ids =
                    secondReloadSaleIds.OrderBy(x => x).ToArray(),
                expected_purchase_executed = expectedPurchaseExecuted,
                critical_ammo_purchase_satisfied = criticalAmmoPurchaseSatisfied,
                no_duplicate_immediate = immediateNoDuplicate,
                no_same_trade_after_reload = postReloadNoDuplicate,
                reload_preserved_purchased_items = reloadPreservedPurchasedItems,
                first_balance_movement_explained_by_sale =
                    firstBalanceMovementExplained,
                automatic_sell_commit = firstSaleIds.Count > 0
            }, new JsonSerializerOptions { WriteIndented = true }));

            consoleService?.NewMessage(
                passed ? "QYZ QuickBuyAll v1.9.6.3 disposable client acceptance PASS."
                       : "QYZ QuickBuyAll v1.9.6.3 disposable client acceptance FAIL.",
                passed ? Color.LightGreen : Color.Orange);
        }

        private static HashSet<string> GetPositivePendingDeltaIds(
            Snapshot before,
            Snapshot after)
        {
            var ids = new HashSet<string>(
                (before?.PendingById?.Keys ?? Enumerable.Empty<string>())
                .Concat(after?.PendingById?.Keys ?? Enumerable.Empty<string>()),
                StringComparer.OrdinalIgnoreCase);
            var positive = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (string id in ids)
            {
                int delta = Get(after?.PendingById, id) - Get(before?.PendingById, id);
                if (delta > 0)
                {
                    positive.Add(id);
                }
            }
            return positive;
        }

        private static HashSet<string> GetPositiveSoldDeltaIds(
            Snapshot before,
            Snapshot after)
        {
            var previous = new HashSet<string>(
                before?.SoldInstanceKeys ?? Array.Empty<string>(),
                StringComparer.Ordinal);
            var current = new HashSet<string>(
                after?.SoldInstanceKeys ?? Array.Empty<string>(),
                StringComparer.Ordinal);
            current.ExceptWith(previous);
            return current;
        }

        private bool PurchasedItemsSurvivedReload(Snapshot targetReload)
        {
            var ids = new HashSet<string>(
                beforePreview.PendingById.Keys.Concat(afterSecond.PendingById.Keys),
                StringComparer.OrdinalIgnoreCase);
            foreach (string id in ids)
            {
                int beforeOnboard = Get(beforePreview.OnboardById, id);
                int beforePending = Get(beforePreview.PendingById, id);
                int afterSecondPending = Get(afterSecond.PendingById, id);
                int purchasedThisRun = Math.Max(0, afterSecondPending - beforePending);
                if (purchasedThisRun <= 0) { continue; }

                int expectedMinimum = beforeOnboard + beforePending + purchasedThisRun;
                int actualAfterReload =
                    Get(targetReload.OnboardById, id) +
                    Get(targetReload.PendingById, id);
                if (actualAfterReload < expectedMinimum) { return false; }
            }
            return true;
        }

        private static int Get(SortedDictionary<string, int> counts, string id)
            => counts != null && counts.TryGetValue(id, out int value) ? value : 0;

        private static void WriteFailure(Exception ex)
        {
            try
            {
                File.WriteAllText(ResultPath, JsonSerializer.Serialize(new
                {
                    status = "FAIL",
                    generated_at = DateTime.Now.ToString("O"),
                    error = ex.ToString()
                }, new JsonSerializerOptions { WriteIndented = true }));
            }
            catch { }
        }

        private sealed class Snapshot
        {
            public long Balance { get; set; }
            public int PendingTotal { get; set; }
            public int OnboardTotal { get; set; }
            public int PhysicalTotal { get; set; }
            public int StoreCount { get; set; }
            public int CharacterCount { get; set; }
            public int BudgetSoft { get; set; }
            public int BudgetWarning { get; set; }
            public int BudgetHard { get; set; }
            public int StructuralBaseline { get; set; }
            public int FixedStorageSlots { get; set; }
            public int FixedStorageContainers { get; set; }
            public SortedDictionary<string, int> PendingById { get; set; }
            public SortedDictionary<string, int> OnboardById { get; set; }
            public string[] ExpectedConsumablePurchaseIds { get; set; } = Array.Empty<string>();
            public string[] RequiredAmmoPurchaseIds { get; set; } = Array.Empty<string>();
            public SortedDictionary<string, List<string>> TrackedSources { get; set; }
            public string[] SoldInstanceKeys { get; set; } = Array.Empty<string>();
        }
    }
}
#endif






