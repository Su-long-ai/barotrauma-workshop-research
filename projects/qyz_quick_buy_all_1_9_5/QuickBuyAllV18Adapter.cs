using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Items.Components;
using Microsoft.Xna.Framework;
using QYZ.QuickBuyAll.V16;
using QYZ.QuickBuyAll.V17;
using QYZ.QuickBuyAll.V18;

namespace QuickBuyAllMod
{
    public sealed partial class QuickBuyAllPlugin
    {
        private const int V18FallbackSoftEntityBudget = 4500;
        private const int V18FallbackWarningEntityBudget = 5500;
        private const int V18FallbackHardEntityBudget = 6500;

        /// <summary>
        /// v1.8 is a guard/cap in front of the mature v1.6 purchase planner.
        /// It deliberately does not replace price ranking, budget reservation,
        /// novelty handling, or CargoManager execution.
        /// </summary>
        private List<StockSignal> ApplyV18ConsumableGuards(
            List<StockSignal> signals,
            List<Need> needs,
            Dictionary<string, int> onboard,
            Dictionary<string, int> pending,
            int physicalEntityCount,
            List<Item> allSubItems)
        {
            if (signals == null || signals.Count == 0) { return signals ?? new List<StockSignal>(); }

            var needById = (needs ?? new List<Need>())
                .Where(n => n != null)
                .ToDictionary(n => n.Id, StringComparer.OrdinalIgnoreCase);

            EntityBudgetProfile budget = BuildV18EntityBudgetProfile(
                allSubItems,
                physicalEntityCount);
            PlannerOptions options = budget.ToPlannerOptions(
                Math.Max(0, physicalEntityCount),
                previewOnly: false);

            foreach (StockSignal signal in signals)
            {
                if (signal == null || signal.Behavior == StockBehavior.Durable) { continue; }
                if (!needById.TryGetValue(signal.ItemId, out Need need)) { continue; }

                PlannerInput plannerInput = BuildV18PlannerInput(
                    need,
                    signal,
                    onboard,
                    pending,
                    canSell: false,
                    canDeconstruct: false,
                    canCompress: false);

                PlannedAction action = ActionPlanner.Plan(new[] { plannerInput }, options).Single();

                // v1.8 decides whether/how much may be acquired. v1.6 still decides
                // priority, cash allocation, risk multipliers and exact store allocation.
                if (action.Kind == PlannedActionKind.Buy && action.Quantity > 0)
                {
                    // Feed the uncapped v1.8 demand target forward so sustained real
                    // consumption can exceed the legacy v1.5 1,200 learned-target cap.
                    // v1.8 still caps the quantity permitted in this transaction.
                    signal.ExistingTarget = Math.Max(
                        signal.ExistingTarget,
                        action.Bands?.Target ?? signal.ExistingTarget);
                    signal.Available = Math.Min(signal.Available, action.Quantity);
                }
                else
                {
                    signal.Available = 0;
                }
            }

            return signals;
        }

        private PlannerInput BuildV18PlannerInput(
            Need need,
            StockSignal signal,
            Dictionary<string, int> onboard,
            Dictionary<string, int> pending,
            bool canSell,
            bool canDeconstruct,
            bool canCompress)
        {
            int ready = GetCount(onboard, need.Id);
            int pendingCount = GetCount(pending, need.Id);

            var ledger = new LogisticsLedgerItem
            {
                Id = need.Id,
                Ready = ready,
                Pending = pendingCount,
                IsBulk = signal.Kind == SupplyKind.Material,
                // SupplyKind.Other is not inherently unsafe: the mature v1.6 novelty
                // policy already controls first-time acquisitions. Reserve Uncertain
                // for adapters that have positive evidence of ambiguous ownership.
                Uncertain = false
            };

            // Build once so AdapterClass is materialized for diagnostics.
            LogisticsLedger.Build(new[] { ledger });

            InventoryBands bands = InventoryBands.Compute(new BandInput
            {
                BaseTarget = Math.Max(0, need.BaseTarget),
                ExistingTarget = Math.Max(0, signal.ExistingTarget),
                ManualTarget = need.Learning?.ManualTarget ?? -1,
                EmaUse = Math.Max(0.0, signal.LearnedAverageConsumption),
                PeakUse = Math.Max(0.0, signal.RecentPeakConsumption),
                DurableCoverage = Math.Max(0, signal.CoverageTarget),
                DurableSpare = Math.Max(0, signal.FixedSpareTarget),
                DurableLossEma = Math.Max(0.0, signal.DurableLossEma),
                Durable = signal.Behavior == StockBehavior.Durable
            });

            return new PlannerInput
            {
                Id = need.Id,
                Ledger = ledger,
                Bands = bands,
                Emergency =
                    signal.Kind == SupplyKind.Critical ||
                    signal.Kind == SupplyKind.Medical,
                CanBuy = signal.Available > 0 && signal.UnitPrice >= 0,
                CanCraft = false,
                PreferCraft = false,
                CanSell = canSell,
                ExactInstanceNativePrefixSafe = false,
                SupportsDeconstruction = canDeconstruct,
                SupportsCompression = canCompress,
                RecentlySold = false,
                Uncertain = ledger.Uncertain
            };
        }

        private ShipCapacityMetrics BuildV18ShipCapacityMetrics(
            List<Item> allSubItems,
            int physicalEntityCount)
        {
            var metrics = new ShipCapacityMetrics
            {
                PhysicalEntities = Math.Max(0, physicalEntityCount)
            };

            foreach (Item item in allSubItems ?? new List<Item>())
            {
                if (item?.Prefab == null || item.Submarine == null || !item.InPlayerSubmarine)
                {
                    continue;
                }

                // Nested inventory contents are cargo, not part of the submarine's
                // structural baseline or fixed storage hardware.
                if (item.ParentInventory != null)
                {
                    continue;
                }

                Pickable pickable = item.GetComponent<Pickable>();
                if (pickable == null)
                {
                    metrics.StructuralBaseline++;
                }
                else
                {
                    metrics.LoosePortableRootItems++;
                }

                ItemContainer container = item.GetComponent<ItemContainer>();
                if (container == null || pickable != null)
                {
                    continue;
                }

                // Only the main fixed container is counted. Sub-containers are excluded
                // to avoid double-counting nested inventories. Tiny process/feed slots
                // are deliberately ignored; they are not meaningful logistics storage.
                int capacity = Math.Max(0, container.MainContainerCapacity);
                if (capacity < 4)
                {
                    continue;
                }

                metrics.FixedStorageContainers++;
                metrics.FixedStorageSlots += capacity;
            }

            return metrics;
        }

        private EntityBudgetProfile BuildV18EntityBudgetProfile(
            List<Item> allSubItems,
            int physicalEntityCount)
        {
            try
            {
                ShipCapacityMetrics metrics = BuildV18ShipCapacityMetrics(
                    allSubItems,
                    physicalEntityCount);
                return DynamicEntityBudgetPolicy.Compute(metrics);
            }
            catch (Exception ex)
            {
                consoleService?.AddWarning(
                    "Dynamic ship-capacity budget failed; using conservative v1.8 fallback: " +
                    ex.Message);
                return DynamicEntityBudgetPolicy.FixedFallback(
                    V18FallbackSoftEntityBudget,
                    V18FallbackWarningEntityBudget,
                    V18FallbackHardEntityBudget);
            }
        }

        private EntityBudgetProfile GetV18CurrentEntityBudgetProfile(int physicalEntityCount)
        {
            List<Item> allSubItems = Submarine.MainSub?.GetItems(alsoFromConnectedSubs: true)
                .Where(i => i?.Prefab != null)
                .ToList() ?? new List<Item>();
            return BuildV18EntityBudgetProfile(allSubItems, physicalEntityCount);
        }

        private EntityPressureBand GetV18EntityPressureBand(int physicalEntityCount)
        {
            EntityBudgetProfile budget = GetV18CurrentEntityBudgetProfile(physicalEntityCount);
            return EntityBudgetPolicy.GetBand(
                budget.ToPlannerOptions(Math.Max(0, physicalEntityCount)));
        }

        private string GetV18EntityPressureLabel(int physicalEntityCount)
            => GetV18EntityPressureBand(physicalEntityCount).ToString().ToUpperInvariant();

        /// <summary>
        /// Read-only logistics preview. BuildNeeds currently touches learning objects while
        /// computing adaptive targets, so the entire in-memory learning state is serialized
        /// and restored around the preview. No campaign transaction is issued.
        /// </summary>
        private void ShowV18LogisticsPreview()
        {
            SmartState stateSnapshot = null;
            try
            {
                var campaign = GameMain.GameSession?.Campaign;
                var location = campaign?.Map?.CurrentLocation;
                var cargo = campaign?.CargoManager;
                if (campaign == null || location == null || cargo == null)
                {
                    consoleService.AddWarning("No active campaign station.");
                    return;
                }
                if (location.Stores == null || location.Stores.Count == 0)
                {
                    consoleService.AddWarning("This station has no stores.");
                    return;
                }

                stateSnapshot = CloneState(state);

                Dictionary<string, int> onboard = GetCurrentSubCounts(
                    out int totalItems,
                    out int managedItems);
                Dictionary<string, int> pending = GetPendingCounts(
                    location,
                    cargo,
                    out int pendingItems);
                BuyCrateReservations cartReservations =
                    GetBuyCrateReservations(location, cargo);
                Dictionary<string, int> futureReserved =
                    BuyCrateReservationPolicy.MergeWithPending(
                        pending,
                        cartReservations);

                List<Need> needs = BuildNeeds(
                    location,
                    cargo,
                    onboard,
                    futureReserved,
                    cartReservations,
                    onlyStore: null);
                List<Item> physicalSubItems = Submarine.MainSub?.GetItems(alsoFromConnectedSubs: true)
                    .Where(i => i?.Prefab != null)
                    .ToList() ?? new List<Item>();
                List<Item> logisticsItems = GetV192LogisticsInventoryItems();
                IOStorageVirtualStockSnapshot virtualStock =
                    GetV192VirtualStockSnapshot(logisticsItems);
                int crewCount = GetV192CrewCount();

                List<StockSignal> signals = needs
                    .Where(IsV192AutoManagedNeed)
                    .Select(n => BuildV16Signal(n, logisticsItems, crewCount))
                    .ToList();
                ApplyV192CapabilityDemand(
                    signals,
                    needs,
                    logisticsItems,
                    futureReserved,
                    virtualStock,
                    crewCount);

                var sellableIds = new HashSet<string>(
                    (cargo.GetSellableItemsFromSub() ?? Enumerable.Empty<Item>())
                    .Where(i => i?.Prefab != null)
                    .Select(i => NormalizeId(i.Prefab.Identifier.ToString())),
                    StringComparer.OrdinalIgnoreCase);

                // Current public Item.DeconstructItems is the global queue of items
                // already marked for deconstruction, not an item capability descriptor.
                // Do not infer capability from it; keep the deconstruction executor closed
                // until a typed prefab/recipe adapter is proven.
                var deconstructableIds = new HashSet<string>(
                    StringComparer.OrdinalIgnoreCase);

                var plannerInputs = new List<PlannerInput>();
                var needById = needs.ToDictionary(n => n.Id, StringComparer.OrdinalIgnoreCase);
                foreach (StockSignal signal in signals)
                {
                    if (!needById.TryGetValue(signal.ItemId, out Need need)) { continue; }
                    plannerInputs.Add(BuildV18PlannerInput(
                        need,
                        signal,
                        onboard,
                        futureReserved,
                        canSell: sellableIds.Contains(signal.ItemId),
                        canDeconstruct: deconstructableIds.Contains(signal.ItemId),
                        // IO/deep-storage support is intentionally not claimed until a
                        // typed adapter is attached. The pure planner already supports it.
                        canCompress: false));
                }

                EntityBudgetProfile budget = BuildV18EntityBudgetProfile(
                    physicalSubItems,
                    totalItems);
                PlannerOptions options = budget.ToPlannerOptions(
                    totalItems,
                    previewOnly: true);

                IReadOnlyList<PlannedAction> actions = ActionPlanner.Plan(plannerInputs, options);
                EntityPressureBand pressure = EntityBudgetPolicy.GetBand(options);

                foreach (IGrouping<string, StockSignal> family in signals
                    .Where(x => !string.IsNullOrWhiteSpace(x.DemandFamily) && x.FamilyTarget >= 0)
                    .GroupBy(x => x.DemandFamily, StringComparer.OrdinalIgnoreCase)
                    .Where(g => g.First().FamilyOwned < g.First().FamilyTarget)
                    .OrderByDescending(g => g.Max(x => x.DemandPriorityBonus))
                    .ThenBy(g => g.Key, StringComparer.OrdinalIgnoreCase)
                    .Take(12))
                {
                    StockSignal sample = family.First();
                    consoleService.NewMessage(
                        $"DEMAND {family.Key}: {sample.FamilyOwned:N0}/{sample.FamilyTarget:N0}; " +
                        $"short {Math.Max(0, sample.FamilyTarget - sample.FamilyOwned):N0}; " +
                        $"station variants={family.Count()}; " +
                        (family.Any(x => x.EquipmentCompatible)
                            ? "current equipment match"
                            : "learned/crew demand"),
                        family.Any(x => x.EquipmentCompatible) ? Color.LightGreen : Color.LightGray);
                }

                consoleService.NewMessage(
                    $"QYZ Logistics v1.8.1 PREVIEW: physical entities {totalItems:N0}; " +
                    $"dynamic budget {budget.Soft:N0}/{budget.Warning:N0}/{budget.Hard:N0}; " +
                    $"structure={budget.StructuralBaseline:N0}; fixed-storage={budget.FixedStorageContainers:N0} containers/" +
                    $"{budget.FixedStorageSlots:N0} slots; storage-cap={budget.StorageDerivedHard:N0}; " +
                    $"performance-cap={budget.PerformanceDerivedHard:N0}; pressure={pressure}; pending={pendingItems:N0}; " +
                    $"manual-cart={cartReservations.TotalQuantity:N0}/{cartReservations.ReservedCost:N0} Mk reserved. " +
                    $"No campaign state was changed.",
                    pressure >= EntityPressureBand.Warning ? Color.Orange : Color.LightGreen);

                PlannedAction[] interesting = actions
                    .Where(a => a.Kind != PlannedActionKind.Hold)
                    .OrderByDescending(a =>
                        a.Kind == PlannedActionKind.Buy ? 3 :
                        a.Kind == PlannedActionKind.Compress ? 2 : 1)
                    .ThenByDescending(a => a.Quantity)
                    .Take(16)
                    .ToArray();

                if (interesting.Length == 0)
                {
                    consoleService.NewMessage(
                        "Logistics preview: all station-actionable stock is inside hysteresis bands or held safely.",
                        Color.LightGray);
                }
                else
                {
                    foreach (PlannedAction a in interesting)
                    {
                        consoleService.NewMessage(
                            $"{a.Kind.ToString().ToUpperInvariant()} {a.Id} x{a.Quantity:N0}; " +
                            $"stock={a.UsableBefore:N0}; band={a.Bands.Min:N0}/{a.Bands.Target:N0}/{a.Bands.Max:N0}; " +
                            $"{a.Reason}",
                            a.Kind == PlannedActionKind.Buy ? Color.LightGreen : Color.LightGray);
                    }
                }

                foreach (PlannedAction a in actions
                    .Where(a => a.Kind == PlannedActionKind.Hold &&
                                (a.Reason.Contains("uncertain", StringComparison.OrdinalIgnoreCase) ||
                                 a.Reason.Contains("manual target 0", StringComparison.OrdinalIgnoreCase)))
                    .Take(8))
                {
                    consoleService.NewMessage(
                        $"HOLD {a.Id}; stock={a.UsableBefore:N0}; {a.Reason}",
                        Color.LightGray);
                }

                if (managedItems > MaxManagedBuyableItems)
                {
                    consoleService.NewMessage(
                        $"Legacy manageable count is {managedItems:N0}; v1.8 no longer treats the old " +
                        $"{MaxManagedBuyableItems:N0} value as a hard stop. Physical entity pressure is authoritative.",
                        Color.LightGray);
                }
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("QYZ Logistics v1.8.1 preview failed.", ex);
            }
            finally
            {
                if (stateSnapshot != null) { state = stateSnapshot; }
            }
        }

        private int ExecuteExactNativeSalePlan(
            CargoManager cargo,
            Location.StoreInfo store,
            EquipmentSalePlan sale,
            out int actualValue)
        {
            actualValue = 0;
            if (cargo == null || store == null || sale == null || sale.Lines.Count == 0) { return 0; }
            if (!GameMain.IsSingleplayer)
            {
                consoleService?.AddWarning("QYZ Logistics safe auto-sell is single-player only.");
                return 0;
            }

            CampaignMode campaign = GameMain.GameSession?.Campaign;
            if (campaign == null) { return 0; }

            SellCrateReservations manualSellReservations =
                GetManualSubSellReservations(cargo, store);
            int availableMerchantBalance =
                SellCrateReservationPolicy.AvailableMerchantBalance(
                    store.Balance,
                    manualSellReservations);

            List<Item> currentSellable =
                (cargo.GetSellableItemsFromSub() ?? Enumerable.Empty<Item>())
                    .Where(i => i?.Prefab != null)
                    .ToList();

            var nativeGroups = currentSellable
                .GroupBy(i => NormalizeId(i.Prefab.Identifier.ToString()), StringComparer.OrdinalIgnoreCase)
                .ToDictionary(g => g.Key, g => g.ToList(), StringComparer.OrdinalIgnoreCase);

            var itemsToSell = new List<PurchasedItem>();
            int quotedValue = 0;
            foreach (IGrouping<string, EquipmentSaleLine> plannedGroup in sale.Lines
                .GroupBy(l => NormalizeId(l.ItemId), StringComparer.OrdinalIgnoreCase))
            {
                if (manualSellReservations.ContainsItem(plannedGroup.Key))
                {
                    consoleService?.AddWarning(
                        $"Safe auto-sell aborted: {plannedGroup.Key} is reserved in the manual SellSub cart.");
                    return 0;
                }

                if (!nativeGroups.TryGetValue(plannedGroup.Key, out List<Item> nativeMatches) ||
                    nativeMatches.Count == 0)
                {
                    consoleService?.AddWarning(
                        $"Safe auto-sell aborted: {plannedGroup.Key} is no longer natively sellable.");
                    return 0;
                }

                string[] nativeKeys = nativeMatches.Select(i => i.ID.ToString()).ToArray();
                string[] plannedKeys = plannedGroup.Select(l => l.InstanceKey).ToArray();
                if (!SmartTradePolicy.IsExactNativeSalePrefix(nativeKeys, plannedKeys))
                {
                    consoleService?.AddWarning(
                        $"Safe auto-sell aborted: exact-instance prefix changed for {plannedGroup.Key}.");
                    return 0;
                }

                ItemPrefab prefab = nativeMatches[0].Prefab;
                Dictionary<ItemPrefab, int> values =
                    cargo.GetSellValuesAtCurrentLocation(store.Identifier, new[] { prefab });
                if (!values.TryGetValue(prefab, out int unitValue) || unitValue <= 0)
                {
                    consoleService?.AddWarning(
                        $"Safe auto-sell aborted: no positive live sell value for {plannedGroup.Key}.");
                    return 0;
                }

                int quantity = plannedKeys.Length;
                long groupValue = (long)unitValue * quantity;
                if (groupValue > int.MaxValue || quotedValue > int.MaxValue - groupValue)
                {
                    consoleService?.AddWarning("Safe auto-sell aborted: sale value overflow guard.");
                    return 0;
                }

                quotedValue += (int)groupValue;
                itemsToSell.Add(new PurchasedItem(prefab, quantity));
            }

            if (itemsToSell.Count == 0) { return 0; }
            if (quotedValue > availableMerchantBalance)
            {
                consoleService?.AddWarning(
                    $"Safe auto-sell aborted: merchant has {availableMerchantBalance:N0} Mk available after " +
                    $"reserving {manualSellReservations.ReservedMerchantBalance:N0} Mk for the manual SellSub cart; " +
                    $"QBA needs {quotedValue:N0} Mk.");
                return 0;
            }

            if (!NativeTransactionSafetyPolicy.CanCommitSaleValue(
                quotedValue,
                campaign.GetBalance(),
                availableMerchantBalance,
                CampaignMode.MaxMoney))
            {
                int room = NativeTransactionSafetyPolicy.RemainingPlayerMoneyRoom(
                    campaign.GetBalance(),
                    CampaignMode.MaxMoney);
                consoleService?.AddWarning(
                    $"Safe auto-sell aborted by native transaction guard: sale is {quotedValue:N0} Mk, " +
                    $"player wallet has only {room:N0} Mk safe room before Barotrauma MaxMoney. " +
                    "This prevents int wallet-add overflow before Barotrauma's balance clamp.");
                return 0;
            }

            string[] plannedInstanceKeys = sale.Lines
                .Select(line => line.InstanceKey)
                .Where(key => !string.IsNullOrWhiteSpace(key))
                .ToArray();
            string[] beforeSoldInstanceKeys =
                (cargo.GetSoldItems(store) ?? new List<SoldItem>())
                    .Where(item => item != null && item.ID != Entity.NullEntityID)
                    .Select(item => item.ID.ToString())
                    .ToArray();
            long beforeBalance = campaign.GetBalance();
            int beforeMerchantBalance = store.Balance;

            cargo.SellItems(store.Identifier, itemsToSell, Store.StoreTab.SellSub);

            string[] afterSoldInstanceKeys =
                (cargo.GetSoldItems(store) ?? new List<SoldItem>())
                    .Where(item => item != null && item.ID != Entity.NullEntityID)
                    .Select(item => item.ID.ToString())
                    .ToArray();
            SaleReceipt receipt = SaleReceiptPolicy.Evaluate(
                plannedInstanceKeys,
                beforeSoldInstanceKeys,
                afterSoldInstanceKeys,
                beforeBalance,
                campaign.GetBalance(),
                beforeMerchantBalance,
                store.Balance,
                quotedValue);

            actualValue = receipt.ActualPlayerGain;

            if (!receipt.QuantityMatched)
            {
                consoleService?.AddWarning(
                    $"Safe auto-sell receipt mismatch: planned {receipt.PlannedCount:N0} instances, " +
                    $"authoritative sold-ledger accepted {receipt.AcceptedCount:N0}.");
            }
            if (!receipt.QuoteMatched || !receipt.BalanceMatched)
            {
                consoleService?.AddWarning(
                    $"Safe auto-sell value receipt mismatch: quoted {receipt.QuotedValue:N0} Mk, " +
                    $"player gained {receipt.ActualPlayerGain:N0} Mk, " +
                    $"merchant debited {receipt.ActualMerchantDebit:N0} Mk.");
            }

            return receipt.AcceptedCount;
        }

        private void ExecuteV17SafeAutoSellCommand()
        {
            SmartState stateSnapshot = null;
            try
            {
                CampaignMode campaign = GameMain.GameSession?.Campaign;
                Location location = campaign?.Map?.CurrentLocation;
                CargoManager cargo = campaign?.CargoManager;
                if (campaign == null || location?.Stores == null || location.Stores.Count == 0 || cargo == null)
                {
                    consoleService?.AddWarning("No active campaign station with a merchant.");
                    return;
                }

                stateSnapshot = CloneState(state);

                Dictionary<string, int> onboard = GetCurrentSubCounts(
                    out int totalItems,
                    out int managedItems);
                Dictionary<string, int> pending = GetPendingCounts(location, cargo, out int pendingItems);
                BuyCrateReservations cartReservations =
                    GetBuyCrateReservations(location, cargo);
                List<Need> needs = BuildNeeds(
                    location,
                    cargo,
                    onboard,
                    pending,
                    cartReservations,
                    onlyStore: null);
                List<Item> allSubItems = Submarine.MainSub?.GetItems(alsoFromConnectedSubs: true)
                    .Where(i => i?.Prefab != null)
                    .ToList() ?? new List<Item>();
                IOStorageVirtualStockSnapshot virtualStock =
                    GetV192VirtualStockSnapshot(allSubItems);
                int crewCount = GetV192CrewCount();

                List<StockSignal> signals = needs
                    .Where(IsV192AutoManagedNeed)
                    .Select(n => BuildV16Signal(n, allSubItems, crewCount))
                    .ToList();

                int balance = (int)Math.Max(0, Math.Min(int.MaxValue, campaign.GetBalance()));
                var buyContext = new SmartBuyContext
                {
                    Profile = V17Profile,
                    Balance = balance,
                    CrewCount = crewCount,
                    ManagedOwnedTotal = managedItems + pendingItems,
                    DepartureEnvironmentRisk = EstimateV17EnvironmentRisk(location),
                    DelegateDurableExecutionToTradePolicy = true,
                    AllowNewNovelTypes = false
                };

                List<EquipmentRequirement> requirements = BuildDurableRequirements(
                    signals,
                    needs,
                    allSubItems,
                    crewCount,
                    buyContext.InventoryPressure);
                Location.StoreInfo store = SelectPreviewStore(location, null);
                if (store == null)
                {
                    consoleService?.AddWarning("No merchant is available for safe auto-sell.");
                    return;
                }

                SellCrateReservations sellReservations =
                    GetManualSubSellReservations(cargo, store);
                if (sellReservations.TotalQuantity > 0)
                {
                    consoleService?.NewMessage(
                        $"Safe auto-sell preserving manual SellSub cart: " +
                        $"{sellReservations.TotalQuantity:N0} items / " +
                        $"{sellReservations.ReservedMerchantBalance:N0} merchant Mk reserved.",
                        Color.LightGray);
                }
                SmartTradeContext tradeContext = SmartTradePolicy.ContextFromSharedBudget(
                    buyContext,
                    balance,
                    SellCrateReservationPolicy.AvailableMerchantBalance(
                        store.Balance,
                        sellReservations),
                    location.MapIndex);
                List<EquipmentAsset> assets = BuildOwnedDurableAssets(
                    cargo,
                    allSubItems,
                    store,
                    needs,
                    pending,
                    virtualStock,
                    requirements,
                    sellReservations);
                EquipmentSalePlan sale = SmartTradePolicy.BuildSalePlan(
                    tradeContext,
                    assets,
                    requirements);
                sale = AppendV192SurplusCommoditySale(
                    cargo,
                    store,
                    allSubItems,
                    sale,
                    sellReservations);

                if (sale.Lines.Count == 0)
                {
                    consoleService?.NewMessage(
                        "Safe auto-sell: nothing is safely redundant.",
                        Color.LightGray);
                    return;
                }

                int soldCount = ExecuteExactNativeSalePlan(
                    cargo,
                    store,
                    sale,
                    out int actualValue);

                if (soldCount > 0)
                {
                    consoleService?.NewMessage(
                        $"Safe auto-sell committed {soldCount:N0} exact-prefix redundant items for {actualValue:N0} Mk.",
                        Color.LightGreen);
                }
                else
                {
                    consoleService?.AddWarning(
                        "Safe auto-sell committed nothing; the transaction failed closed.");
                }
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("QYZ Logistics safe auto-sell failed closed.", ex);
            }
            finally
            {
                if (stateSnapshot != null) { state = stateSnapshot; }
            }
        }
    }
}

