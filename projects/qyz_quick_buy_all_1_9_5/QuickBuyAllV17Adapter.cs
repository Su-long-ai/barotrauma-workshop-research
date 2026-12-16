using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using Barotrauma;
using Barotrauma.Items.Components;
using Microsoft.Xna.Framework;
using QYZ.QuickBuyAll.V16;
using QYZ.QuickBuyAll.V17;

namespace QuickBuyAllMod
{
    public sealed partial class QuickBuyAllPlugin
    {
        private const SupplyProfile V17Profile = SupplyProfile.Standard;

        private sealed class V17OfferBinding
        {
            public string Key;
            public Need Need;
            public Offer Offer;
        }

        private void ExecuteV17Restock(Location.StoreInfo onlyStore)
        {
            if (!TryCreateContext(
                out var campaign,
                out var location,
                out var cargo,
                out var onboard,
                out var pending,
                out var cartReservations,
                out IOStorageVirtualStockSnapshot virtualStock,
                out int totalItems,
                out int managedItems,
                out int pendingItems,
                out int headroom))
            {
                return;
            }

            try
            {
                Dictionary<string, int> futureReserved =
                    BuyCrateReservationPolicy.MergeWithPending(
                        pending,
                        cartReservations);
                var needs = BuildNeeds(
                    location,
                    cargo,
                    onboard,
                    futureReserved,
                    cartReservations,
                    onlyStore);
                var allSubItems = GetV192LogisticsInventoryItems();
                int crewCount = GetV192CrewCount();

                var signals = needs
                    .Where(IsV192AutoManagedNeed)
                    .Select(n => BuildV16Signal(n, allSubItems, crewCount))
                    .ToList();

                ApplyV192CapabilityDemand(
                    signals,
                    needs,
                    allSubItems,
                    futureReserved,
                    virtualStock,
                    crewCount);

                // v1.8 sits in front of the proven v1.6 planner as a conservative
                // hysteresis/entity-budget gate. If it ever fails, retain the exact
                // v1.7 signal set and continue through the proven purchase path.
                try
                {
                    signals = ApplyV18ConsumableGuards(
                        signals,
                        needs,
                        onboard,
                        futureReserved,
                        totalItems,
                        allSubItems);
                }
                catch (Exception v18Ex)
                {
                    consoleService?.AddWarning(
                        "QYZ Logistics v1.8.1 guard failed closed; continuing with proven v1.7 planning: " +
                        v18Ex.Message);
                }

                long startingBalanceLong = campaign.GetBalance();
                int startingBalance = (int)Math.Max(0, Math.Min(int.MaxValue, startingBalanceLong));
                var buyContext = new SmartBuyContext
                {
                    Profile = V17Profile,
                    Balance = startingBalance,
                    CrewCount = crewCount,
                    ShipScale = 1.0,
                    DepartureEnvironmentRisk = EstimateV17EnvironmentRisk(location),
                    RecentOperationalStress = 0.0,
                    ManagedOwnedTotal = Math.Max(
                        0,
                        managedItems + pendingItems + cartReservations.TotalQuantity),
                    DelegateDurableExecutionToTradePolicy = true,
                    AllowNewNovelTypes = !(state?.StationRestockExecuted ?? false)
                };
                buyContext.CashReserveOverride =
                    BuyCrateReservationPolicy.CombinedCashReserve(
                        buyContext.CashReserveAmount,
                        cartReservations.ReservedCost);

                int stationIndex = location.MapIndex;
                var cycle = new StationTradeCycle(stationIndex);

                var durableRequirements = BuildDurableRequirements(
                    signals, needs, allSubItems, crewCount, buyContext.InventoryPressure);
                var previewStore = SelectPreviewStore(location, onlyStore);
                SellCrateReservations preSellReservations =
                    GetManualSubSellReservations(cargo, previewStore);
                int availableMerchantBalance =
                    SellCrateReservationPolicy.AvailableMerchantBalance(
                        previewStore?.Balance ?? 0,
                        preSellReservations);
                var preTradeContext = SmartTradePolicy.ContextFromSharedBudget(
                    buyContext,
                    startingBalance,
                    availableMerchantBalance,
                    stationIndex);
                var ownedAssets = BuildOwnedDurableAssets(
                    cargo,
                    allSubItems,
                    previewStore,
                    needs,
                    pending,
                    virtualStock,
                    durableRequirements,
                    preSellReservations);
                var preSale = SmartTradePolicy.BuildSalePlan(
                    preTradeContext,
                    ownedAssets,
                    durableRequirements);

                ReportSalePreview(preSale, prefix: "Pre-shopping");

                SmartBuyContext pinnedBuyContext = cycle.OpenConsumablePurchase(buyContext);
                PurchasePlan consumablePlan = SmartBuyPolicy.BuildPlan(pinnedBuyContext, signals);

                var planned = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
                int startingHeadroom = headroom;
                long consumableBudget = pinnedBuyContext.SpendableBudget;
                int consumableBought = ExecuteConsumablePlan(
                    cargo,
                    consumablePlan,
                    needs,
                    ref headroom,
                    ref consumableBudget,
                    planned);

                long balanceAfterConsumablesLong = campaign.GetBalance();
                long consumableSpent = Math.Max(0L, startingBalanceLong - balanceAfterConsumablesLong);
                int balanceAfterConsumables = (int)Math.Max(
                    0,
                    Math.Min(int.MaxValue, balanceAfterConsumablesLong));

                SmartTradeContext tradeContext = cycle.OpenDurablePurchase(
                    balanceAfterConsumables,
                    availableMerchantBalance);

                var offerBindings = BuildDurableOffers(needs);
                var durableOffers = offerBindings.Values
                    .Select(b => BuildEquipmentOffer(b))
                    .ToList();

                List<EquipmentAsset> acquisitionAssets =
                    AppendBuyCrateDurableReservations(
                        ownedAssets,
                        needs,
                        cartReservations);
                EquipmentAcquisitionPlan durablePlan = SmartTradePolicy.BuildAcquisitionPlan(
                    tradeContext,
                    acquisitionAssets,
                    durableOffers,
                    durableRequirements);

                long durableBudget = tradeContext.SpendableBudget;
                int durableBought = ExecuteDurablePlan(
                    cargo,
                    durablePlan,
                    offerBindings,
                    ref headroom,
                    ref durableBudget,
                    planned);

                long balanceAfterDurablesLong = campaign.GetBalance();
                long durableSpent = Math.Max(0L, balanceAfterConsumablesLong - balanceAfterDurablesLong);

                cycle.OpenPostPurchaseSale();

                int postSaleSold = 0;
                int postSaleValue = 0;
                if (previewStore != null && !(state?.StationAutoSellExecuted ?? false))
                {
                    List<Item> postPurchaseItems = Submarine.MainSub?.GetItems(alsoFromConnectedSubs: true)
                        .Where(i => i?.Prefab != null)
                        .ToList() ?? new List<Item>();

                    int refreshedBalance = (int)Math.Max(
                        0,
                        Math.Min(int.MaxValue, campaign.GetBalance()));
                    SellCrateReservations postSellReservations =
                        GetManualSubSellReservations(cargo, previewStore);
                    int postAvailableMerchantBalance =
                        SellCrateReservationPolicy.AvailableMerchantBalance(
                            previewStore.Balance,
                            postSellReservations);
                    SmartTradeContext postSaleContext = SmartTradePolicy.ContextFromSharedBudget(
                        pinnedBuyContext,
                        refreshedBalance,
                        postAvailableMerchantBalance,
                        stationIndex);

                    Dictionary<string, int> postPurchasePending =
                        GetPendingCounts(location, cargo, out _);
                    // Reuse the complete pre-transaction virtual snapshot. This whole
                    // restock transaction runs synchronously on the game thread, so a second
                    // reflective read only creates a new transient-failure window without
                    // adding useful freshness.
                    IOStorageVirtualStockSnapshot postVirtualStock = virtualStock;
                    List<EquipmentAsset> postPurchaseAssets = BuildOwnedDurableAssets(
                        cargo,
                        postPurchaseItems,
                        previewStore,
                        needs,
                        postPurchasePending,
                        postVirtualStock,
                        durableRequirements,
                        postSellReservations);
                    EquipmentSalePlan postSale = SmartTradePolicy.BuildSalePlan(
                        postSaleContext,
                        postPurchaseAssets,
                        durableRequirements);
                    postSale = AppendV192SurplusCommoditySale(
                        cargo,
                        previewStore,
                        postPurchaseItems,
                        postSale,
                        postSellReservations);

                    ReportSalePreview(postSale, prefix: "Post-shopping");
                    postSaleSold = ExecuteExactNativeSalePlan(
                        cargo,
                        previewStore,
                        postSale,
                        out postSaleValue);
                }

                // v1.9 deliberately stops after the post-purchase sale. A final
                // acquisition replan would need a sold-family suppression ledger
                // before it can be allowed to buy again without oscillation.
                cycle.CompleteWithoutFinalReplan();

                int totalBought = consumableBought + durableBought;
                bool canPersistLocalReceiptState =
                    PurchaseReceiptPolicy.CanPersistLocalReceiptState(GameMain.IsSingleplayer);
                if (canPersistLocalReceiptState && postSaleSold > 0)
                {
                    MarkV17StationAutoSellExecuted();
                }
                if (canPersistLocalReceiptState && (totalBought > 0 || postSaleSold > 0))
                {
                    MarkV17StationRestockExecuted();
                }

                Dictionary<string, int> committedPlanned = canPersistLocalReceiptState
                    ? planned
                    : new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
                CommitExpectedCounts(
                    onboard,
                    pending,
                    committedPlanned,
                    totalItems,
                    managedItems,
                    pendingItems);

                long totalSpent = consumableSpent + durableSpent;
                long netCashCost = totalSpent - postSaleValue;

                consoleService.NewMessage(
                    $"Quick Buy All Runtime v1.9.6.3: bought {totalBought:N0} items " +
                    $"({consumableBought:N0} consumable, {durableBought:N0} durable), " +
                    $"auto-sold {postSaleSold:N0} exact-prefix redundant durable items for {postSaleValue:N0} Mk; " +
                    $"gross spend {totalSpent:N0} Mk, net cash cost {netCashCost:N0} Mk. " +
                    $"Used {startingHeadroom - headroom:N0}/{startingHeadroom:N0} item headroom. " +
                    $"Cash reserve {pinnedBuyContext.CashReserveAmount:N0} Mk " +
                    $"(manual Buy cart {cartReservations.TotalQuantity:N0} items / {cartReservations.ReservedCost:N0} Mk reserved; " +
                    $"manual SellSub cart {preSellReservations.TotalQuantity:N0} items / " +
                    $"{preSellReservations.ReservedMerchantBalance:N0} merchant Mk reserved). " +
                    $"Entity pressure {GetV18EntityPressureLabel(totalItems)}. " +
                    "Pre-shopping sale remains preview-only; crafting/deconstruction/compression remain recommendation-only.",
                    Color.LightGreen);

                ReportAcquisitionDiagnostics(durablePlan);
            }
            catch (Exception ex)
            {
                consoleService?.AddWarning(
                    "Quick Buy All v1.7 purchase core failed; falling back to proven v1.5 buying only: " +
                    ex.Message);
                ExecuteAdaptiveRestock(onlyStore);
            }
        }

        private int ExecuteConsumablePlan(
            CargoManager cargo,
            PurchasePlan plan,
            List<Need> needs,
            ref int headroom,
            ref long moneyBudget,
            Dictionary<string, int> planned)
        {
            if (plan == null || plan.Lines.Count == 0 || headroom <= 0)
            {
                return 0;
            }

            var byId = needs.ToDictionary(n => n.Id, StringComparer.OrdinalIgnoreCase);
            var buckets = new Dictionary<Location.StoreInfo, PurchaseBucket>();

            foreach (PurchasePlanLine line in plan.Lines)
            {
                if (!byId.TryGetValue(line.ItemId, out var need)) { continue; }
                AllocateNeed(
                    need,
                    line.Quantity,
                    buckets,
                    ref headroom,
                    ref moneyBudget,
                    planned);
                if (headroom <= 0) { break; }
            }

            return SubmitPurchaseBuckets(cargo, buckets, planned, ref headroom);
        }

        private int ExecuteDurablePlan(
            CargoManager cargo,
            EquipmentAcquisitionPlan plan,
            Dictionary<string, V17OfferBinding> bindings,
            ref int headroom,
            ref long moneyBudget,
            Dictionary<string, int> planned)
        {
            if (plan == null || plan.Lines.Count == 0 || headroom <= 0)
            {
                return 0;
            }

            var buckets = new Dictionary<Location.StoreInfo, PurchaseBucket>();

            foreach (EquipmentBuyLine line in plan.Lines)
            {
                if (!bindings.TryGetValue(line.OfferKey, out var binding)) { continue; }
                int price = binding.Offer.UnitPrice;
                int affordable = SmartBuyPolicy.MaxAffordableQuantity(
                    moneyBudget,
                    price,
                    line.Quantity);
                int quantity = Math.Min(
                    affordable,
                    Math.Min(binding.Offer.Available, headroom));

                if (quantity <= 0) { continue; }

                AddPurchase(buckets, binding.Offer.Store, binding.Offer.Prefab, quantity);
                binding.Offer.Available -= quantity;
                headroom -= quantity;
                moneyBudget -= (long)price * quantity;
                Increment(planned, binding.Need.Id, quantity);
            }

            return SubmitPurchaseBuckets(cargo, buckets, planned, ref headroom);
        }

        private int SubmitPurchaseBuckets(
            CargoManager cargo,
            Dictionary<Location.StoreInfo, PurchaseBucket> buckets,
            Dictionary<string, int> planned,
            ref int headroom)
        {
            int acceptedTotal = 0;
            CampaignMode campaign = GameMain.GameSession?.Campaign;

            foreach (PurchaseBucket bucket in buckets.Values)
            {
                var requested = bucket.Quantities
                    .Where(p => p.Key != null && p.Value > 0)
                    .ToList();

                foreach (var pair in requested)
                {
                    int desired = Math.Max(0, pair.Value);
                    if (desired <= 0) { continue; }

                    string id = NormalizeId(pair.Key.Identifier.ToString());
                    Dictionary<ItemPrefab, int> liveValues =
                        cargo.GetBuyValuesAtCurrentLocation(
                            bucket.Store.Identifier,
                            new[] { pair.Key });
                    int unitPrice = liveValues.TryGetValue(pair.Key, out int livePrice)
                        ? livePrice
                        : -1;

                    int safeRequest = NativeTransactionSafetyPolicy.MaxSafePurchaseQuantity(
                        desired,
                        unitPrice,
                        campaign?.GetBalance() ?? 0,
                        bucket.Store.Balance);

                    int before = cargo.GetPurchasedItemCount(bucket.Store, pair.Key);
                    if (safeRequest > 0)
                    {
                        cargo.PurchaseItems(
                            bucket.Store.Identifier,
                            new List<PurchasedItem>
                            {
                                new PurchasedItem(pair.Key, safeRequest)
                                {
                                    DeliverImmediately = false
                                }
                            },
                            removeFromCrate: false);
                    }

                    int after = cargo.GetPurchasedItemCount(bucket.Store, pair.Key);
                    int accepted = PurchaseReceiptPolicy.AcceptedQuantity(
                        before,
                        after,
                        safeRequest);
                    int rejected = Math.Max(0, desired - accepted);

                    if (accepted > 0)
                    {
                        acceptedTotal += accepted;
                        if (PurchaseReceiptPolicy.ShouldPersistStationLedger(
                            GameMain.IsSingleplayer,
                            accepted))
                        {
                            RecordV17StationPurchase(bucket.Store, id, accepted);
                        }
                    }

                    if (safeRequest < desired)
                    {
                        consoleService?.AddWarning(
                            $"Quick Buy All native transaction guard capped {id}: planned {desired}, " +
                            $"safe native request {safeRequest}, unit {unitPrice:N0} Mk, " +
                            $"player balance {(campaign?.GetBalance() ?? 0):N0} Mk, " +
                            $"store balance {bucket.Store.Balance:N0} Mk. " +
                            "This prevents Barotrauma int price/store-balance overflow.");
                    }

                    if (rejected > 0)
                    {
                        headroom += rejected;
                        if (planned != null && planned.TryGetValue(id, out int plannedQuantity))
                        {
                            planned[id] = Math.Max(0, plannedQuantity - rejected);
                        }

                        consoleService?.AddWarning(
                            $"Quick Buy All purchase receipt mismatch: {id} planned {desired}, " +
                            $"native-safe request {safeRequest}, authoritative pending delta {accepted}. " +
                            $"Rejected {rejected}; unaccepted quantity was not written to the station ledger.");
                    }
                }
            }

            if (acceptedTotal > 0)
            {
                GameMain.Client?.SendCampaignState();
            }

            return acceptedTotal;
        }

        private StockSignal BuildV16Signal(
            Need need,
            List<Item> allSubItems,
            int crewCount)
        {
            bool durable = IsV17DurablePrefab(need.Prefab);
            string family = durable ? GetV17DurableFamily(need.Prefab) : string.Empty;
            double effectiveOwned = durable
                ? allSubItems
                    .Where(i => NormalizeId(i.Prefab.Identifier.ToString()) == need.Id)
                    .Sum(i => Math.Max(0.0, Math.Min(1.0, i.ConditionPercentage / 100.0)))
                : -1.0;

            int coverage = durable ? GetV17CoverageTarget(family, crewCount) : 0;
            int spare = durable ? GetV17FixedSpare(family, coverage) : 0;
            int cheapest = need.Offers.Count == 0 ? 0 : need.Offers.Min(o => o.UnitPrice);
            int regular = need.Prefab.DefaultPrice?.Price ?? cheapest;

            return new StockSignal
            {
                ItemId = need.Id,
                Kind = GetV17SupplyKind(need.Prefab),
                Behavior = durable ? StockBehavior.Durable : StockBehavior.Consumable,
                Owned = Math.Max(0, need.Current),
                EffectiveOwned = effectiveOwned,
                CoverageTarget = coverage,
                FixedSpareTarget = spare,
                DurableLossEma = 0.0,
                InCart = Math.Max(0, need.Planned),
                ExistingTarget = Math.Max(0, need.Target),
                Available = Math.Max(0, need.Offers.Sum(o => o.Available)),
                UnitPrice = Math.Max(0, cheapest),
                RegularPrice = Math.Max(0, regular),
                LearnedAverageConsumption = Math.Max(0.0, need.Learning.EmaUse),
                RecentPeakConsumption = Math.Max(0.0, need.Learning.PeakUse),
                NearEmptyRate = Math.Max(0.0, Math.Min(1.0, need.Learning.DepletionScore / 3.0)),
                EquipmentCompatible = !durable && IsV17InstalledEquipmentCompatible(need.Prefab),
                // A type remains novel until the player has actually consumed it.
                // Merely auto-buying it must not graduate it and open another novelty slot.
                IsNovelType = need.Learning.TotalObservedUse <= 0 &&
                              need.Learning.ManualTarget < 0,
                IsManualTarget = need.Learning.ManualTarget >= 0
            };
        }

        private static double EstimateV17EnvironmentRisk(Location location)
        {
            var input = new DepartureEnvironmentInput();
            if (location?.Connections != null)
            {
                foreach (LocationConnection connection in location.Connections)
                {
                    if (connection?.LevelData == null) { continue; }
                    input.ReachableConnectionDifficulties.Add(connection.LevelData.Difficulty);
                    if (connection.LevelData.HasHuntingGrounds)
                    {
                        input.ReachableHuntingGroundConnections++;
                    }
                }
            }
            return SmartBuyPolicy.EstimateDepartureEnvironmentRisk(input);
        }

        private List<EquipmentRequirement> BuildDurableRequirements(
            List<StockSignal> signals,
            List<Need> needs,
            List<Item> allSubItems,
            int crewCount,
            double inventoryPressure)
        {
            var needById = needs.ToDictionary(n => n.Id, StringComparer.OrdinalIgnoreCase);
            var byFamily = new Dictionary<string, EquipmentRequirement>(StringComparer.Ordinal);

            foreach (StockSignal signal in signals.Where(s => s.Behavior == StockBehavior.Durable))
            {
                if (!needById.TryGetValue(signal.ItemId, out var need)) { continue; }
                string family = GetV17DurableFamily(need.Prefab);
                if (string.IsNullOrWhiteSpace(family)) { continue; }

                EquipmentRequirement requirement =
                    SmartTradePolicy.RequirementFromDurableSignal(
                        family,
                        signal,
                        inventoryPressure,
                        minUpgradeRatio: 0.18);

                if (!byFamily.TryGetValue(family, out var current))
                {
                    byFamily[family] = requirement;
                }
                else
                {
                    current.Active = Math.Max(current.Active, requirement.Active);
                    current.Reserve = Math.Max(current.Reserve, requirement.Reserve);
                    current.MinUpgradeRatio = Math.Max(current.MinUpgradeRatio, requirement.MinUpgradeRatio);
                }
            }

            foreach (var group in allSubItems
                .Where(i => i?.Prefab != null && IsV17DurablePrefab(i.Prefab))
                .GroupBy(i => GetV17DurableFamily(i.Prefab), StringComparer.Ordinal))
            {
                string family = group.Key;
                if (string.IsNullOrWhiteSpace(family)) { continue; }

                int coverage = GetV17CoverageTarget(family, crewCount);
                int spare = GetV17FixedSpare(family, coverage);
                int totalTarget = SmartBuyPolicy.ComputeDurableTarget(
                    coverage,
                    spare,
                    durableLossEma: 0.0,
                    inventoryPressure);

                if (!byFamily.TryGetValue(family, out var current))
                {
                    byFamily[family] = new EquipmentRequirement
                    {
                        Family = family,
                        Active = coverage,
                        Reserve = Math.Max(0, totalTarget - coverage),
                        MinUpgradeRatio = 0.18
                    };
                }
                else
                {
                    current.Active = Math.Max(current.Active, coverage);
                    current.Reserve = Math.Max(current.Reserve, Math.Max(0, totalTarget - coverage));
                }
            }

            return byFamily.Values.ToList();
        }

        private Dictionary<string, V17OfferBinding> BuildDurableOffers(List<Need> needs)
        {
            var result = new Dictionary<string, V17OfferBinding>(StringComparer.Ordinal);
            int serial = 0;

            foreach (Need need in needs)
            {
                if (!IsV17DurablePrefab(need.Prefab)) { continue; }
                string family = GetV17DurableFamily(need.Prefab);
                if (string.IsNullOrWhiteSpace(family)) { continue; }

                foreach (Offer offer in need.Offers)
                {
                    if (offer.Available <= 0 || offer.UnitPrice < 0) { continue; }
                    string key =
                        need.Id + "|" + offer.Store.Identifier.ToString() + "|" + serial++.ToString();
                    result[key] = new V17OfferBinding
                    {
                        Key = key,
                        Need = need,
                        Offer = offer
                    };
                }
            }

            return result;
        }

        private EquipmentOffer BuildEquipmentOffer(V17OfferBinding binding)
        {
            ItemPrefab prefab = binding.Offer.Prefab;
            return new EquipmentOffer
            {
                OfferKey = binding.Key,
                ItemId = NormalizeId(prefab.Identifier.ToString()),
                Family = GetV17DurableFamily(prefab),
                Utility = GetV17Utility(prefab),
                UtilityConfidence = GetV17UtilityConfidence(prefab),
                UnitPrice = binding.Offer.UnitPrice,
                Available = binding.Offer.Available,
                AmmoFamily = GetV17AmmoFamily(prefab),
                CapabilityTags = GetV17CapabilityTags(prefab),
                SwitchPenalty = string.IsNullOrWhiteSpace(GetV17AmmoFamily(prefab)) ? 0.0 : 8.0
            };
        }

        private SellCrateReservations GetManualSubSellReservations(
            CargoManager cargo,
            Location.StoreInfo store)
        {
            if (cargo == null || store == null)
            {
                return SellCrateReservationPolicy.Build(
                    Array.Empty<SellCrateReservationEntry>());
            }

            List<Item> nativeSellable =
                (cargo.GetSellableItemsFromSub() ?? Enumerable.Empty<Item>())
                    .Where(i => i?.Prefab != null)
                    .ToList();
            var maxSellableById = nativeSellable
                .GroupBy(
                    i => NormalizeId(i.Prefab.Identifier.ToString()),
                    StringComparer.OrdinalIgnoreCase)
                .ToDictionary(
                    g => g.Key,
                    g => g.Count(),
                    StringComparer.OrdinalIgnoreCase);

            List<PurchasedItem> cart =
                cargo.GetSubCrateItems(store) ?? new List<PurchasedItem>();
            ItemPrefab[] prefabs = cart
                .Where(i => i?.ItemPrefab != null)
                .Select(i => i.ItemPrefab)
                .Distinct()
                .ToArray();
            Dictionary<ItemPrefab, int> values = prefabs.Length == 0
                ? new Dictionary<ItemPrefab, int>()
                : cargo.GetSellValuesAtCurrentLocation(store.Identifier, prefabs);

            var entries = new List<SellCrateReservationEntry>();
            foreach (PurchasedItem item in cart)
            {
                if (item?.ItemPrefab == null || item.Quantity <= 0) { continue; }
                string id = NormalizeId(item.ItemPrefab.Identifier.ToString());
                maxSellableById.TryGetValue(id, out int maxSellable);
                values.TryGetValue(item.ItemPrefab, out int unitValue);
                entries.Add(new SellCrateReservationEntry
                {
                    ItemId = id,
                    Quantity = item.Quantity,
                    MaxSellable = maxSellable,
                    UnitValue = Math.Max(0, unitValue),
                    Eligible = true
                });
            }

            return SellCrateReservationPolicy.Build(entries);
        }

        private List<EquipmentAsset> BuildOwnedDurableAssets(
            CargoManager cargo,
            List<Item> allSubItems,
            Location.StoreInfo previewStore,
            List<Need> needs,
            Dictionary<string, int> pending,
            IOStorageVirtualStockSnapshot virtualStock,
            IEnumerable<EquipmentRequirement> requirements,
            SellCrateReservations manualSellReservations = null)
        {
            List<Item> nativeSellableOrdered =
                (cargo.GetSellableItemsFromSub() ?? Enumerable.Empty<Item>())
                    .Where(i => i?.Prefab != null)
                    .ToList();
            var nativeSellable = new HashSet<Item>(nativeSellableOrdered);
            var manualSellReservedInstances = new HashSet<Item>();
            if (manualSellReservations != null && manualSellReservations.TotalQuantity > 0)
            {
                foreach (IGrouping<string, Item> group in nativeSellableOrdered
                    .GroupBy(
                        i => NormalizeId(i.Prefab.Identifier.ToString()),
                        StringComparer.OrdinalIgnoreCase))
                {
                    int reserved = manualSellReservations.GetItemQuantity(group.Key);
                    foreach (Item item in group.Take(reserved))
                    {
                        manualSellReservedInstances.Add(item);
                    }
                }
            }
            var nativeSaleOrdinals = new Dictionary<Item, int>();
            var nativeOrdinalByPrefab = new Dictionary<ItemPrefab, int>();
            foreach (Item sellable in nativeSellableOrdered)
            {
                nativeOrdinalByPrefab.TryGetValue(sellable.Prefab, out int ordinal);
                nativeSaleOrdinals[sellable] = ordinal;
                nativeOrdinalByPrefab[sellable.Prefab] = ordinal + 1;
            }

            Dictionary<ItemPrefab, int> sellValues = previewStore == null
                ? new Dictionary<ItemPrefab, int>()
                : cargo.GetSellValuesAtCurrentLocation(
                    previewStore.Identifier,
                    allSubItems.Select(i => i.Prefab).Distinct());

            var result = new List<EquipmentAsset>();
            foreach (Item item in allSubItems)
            {
                if (item?.Prefab == null ||
                    manualSellReservedInstances.Contains(item) ||
                    !IsV17DurablePrefab(item.Prefab)) { continue; }
                string family = GetV17DurableFamily(item.Prefab);
                if (string.IsNullOrWhiteSpace(family)) { continue; }

                string itemId = NormalizeId(item.Prefab.Identifier.ToString());
                sellValues.TryGetValue(item.Prefab, out int sellValue);
                bool manualBuyDisabled =
                    state?.Items != null &&
                    state.Items.TryGetValue(itemId, out var learning) &&
                    learning != null &&
                    learning.ManualTarget == 0;

                int nativeSaleOrdinal = nativeSaleOrdinals.TryGetValue(item, out int ordinal)
                    ? ordinal
                    : int.MaxValue;

                result.Add(new EquipmentAsset
                {
                    InstanceKey = item.ID.ToString(),
                    ItemId = itemId,
                    Family = family,
                    Utility = GetV17Utility(item.Prefab),
                    UtilityConfidence = GetV17UtilityConfidence(item.Prefab),
                    Condition01 = Math.Max(0.0, Math.Min(1.0, item.ConditionPercentage / 100.0)),
                    SellValue = Math.Max(0, sellValue),
                    AmmoFamily = GetV17AmmoFamily(item.Prefab),
                    CapabilityTags = GetV17CapabilityTags(item.Prefab),
                    UsedRecently = false,
                    NativeSellable = nativeSellable.Contains(item),
                    NativeSaleOrdinal = nativeSaleOrdinal,
                    Protected =
                        IsV17ProtectedItem(item) ||
                        manualBuyDisabled ||
                        (manualSellReservations?.ContainsItem(itemId) ?? false),
                    AcquiredStation = -999,
                    Origin = EquipmentOrigin.Submarine
                });
            }

            foreach (Need need in needs)
            {
                if (need?.Prefab == null || !IsV17DurablePrefab(need.Prefab)) { continue; }
                int pendingCount = GetCount(pending, need.Id);
                if (pendingCount <= 0) { continue; }

                string family = GetV17DurableFamily(need.Prefab);
                for (int i = 0; i < pendingCount; i++)
                {
                    result.Add(new EquipmentAsset
                    {
                        InstanceKey = "pending:" + need.Id + ":" + i,
                        ItemId = need.Id,
                        Family = family,
                        Utility = GetV17Utility(need.Prefab),
                        UtilityConfidence = GetV17UtilityConfidence(need.Prefab),
                        Condition01 = 1.0,
                        SellValue = 0,
                        AmmoFamily = GetV17AmmoFamily(need.Prefab),
                        CapabilityTags = GetV17CapabilityTags(need.Prefab),
                        UsedRecently = false,
                        NativeSellable = false,
                        Protected = true,
                        AcquiredStation = 0,
                        Origin = EquipmentOrigin.Submarine
                    });
                }
            }

            if (virtualStock?.Available == true &&
                virtualStock.Entries != null &&
                requirements != null)
            {
                var requirementByFamily = requirements
                    .Where(r => r != null && !string.IsNullOrWhiteSpace(r.Family))
                    .GroupBy(r => r.Family, StringComparer.Ordinal)
                    .ToDictionary(
                        g => g.Key,
                        g => g.Max(r => Math.Max(0, r.Active) + Math.Max(0, r.Reserve)),
                        StringComparer.Ordinal);
                var prefabById = ItemPrefab.Prefabs
                    .Where(p => p != null)
                    .GroupBy(
                        p => NormalizeId(p.Identifier.ToString()),
                        StringComparer.OrdinalIgnoreCase)
                    .Where(g => !string.IsNullOrWhiteSpace(g.Key))
                    .ToDictionary(g => g.Key, g => g.First(), StringComparer.OrdinalIgnoreCase);
                foreach (Need need in needs ?? new List<Need>())
                {
                    if (need?.Prefab != null)
                    {
                        prefabById[need.Id] = need.Prefab;
                    }
                }
                var representedByFamily = result
                    .Where(a => a != null && !string.IsNullOrWhiteSpace(a.Family))
                    .GroupBy(a => a.Family, StringComparer.Ordinal)
                    .ToDictionary(g => g.Key, g => g.Count(), StringComparer.Ordinal);

                foreach (IOStorageVirtualStockEntry entry in virtualStock.Entries)
                {
                    if (entry == null || entry.Count <= 0) { continue; }
                    string id = NormalizeId(entry.Identifier);
                    if (!prefabById.TryGetValue(id, out ItemPrefab virtualPrefab) ||
                        virtualPrefab == null ||
                        !IsV17DurablePrefab(virtualPrefab))
                    {
                        continue;
                    }

                    string family = GetV17DurableFamily(virtualPrefab);
                    if (string.IsNullOrWhiteSpace(family) ||
                        !requirementByFamily.TryGetValue(family, out int target) ||
                        target <= 0)
                    {
                        continue;
                    }

                    representedByFamily.TryGetValue(family, out int represented);
                    int add =
                        QYZ.QuickBuyAll.V18.VirtualStockPlanningPolicy.BoundedCoverageAssets(
                            entry.Count,
                            target,
                            represented);
                    if (add <= 0) { continue; }

                    double condition01 = Math.Max(
                        0.0,
                        Math.Min(1.0, entry.ConditionPercentage / 100.0));
                    for (int i = 0; i < add; i++)
                    {
                        result.Add(new EquipmentAsset
                        {
                            InstanceKey = "virtual:" + id + ":" + represented + ":" + i,
                            ItemId = id,
                            Family = family,
                            Utility = GetV17Utility(virtualPrefab),
                            UtilityConfidence = GetV17UtilityConfidence(virtualPrefab),
                            Condition01 = condition01,
                            SellValue = 0,
                            AmmoFamily = GetV17AmmoFamily(virtualPrefab),
                            CapabilityTags = GetV17CapabilityTags(virtualPrefab),
                            UsedRecently = false,
                            NativeSellable = false,
                            NativeSaleOrdinal = int.MaxValue,
                            Protected = true,
                            AcquiredStation = -999,
                            Origin = EquipmentOrigin.Submarine
                        });
                    }
                    representedByFamily[family] = represented + add;
                }
            }

            return result;
        }

        private List<EquipmentAsset> AppendBuyCrateDurableReservations(
            List<EquipmentAsset> source,
            List<Need> needs,
            BuyCrateReservations cartReservations)
        {
            var result = source?.ToList() ?? new List<EquipmentAsset>();
            if (cartReservations == null || cartReservations.TotalQuantity <= 0 || needs == null)
            {
                return result;
            }

            foreach (Need need in needs)
            {
                if (need?.Prefab == null || !IsV17DurablePrefab(need.Prefab)) { continue; }
                int cartCount = cartReservations.GetItemQuantity(need.Id);
                if (cartCount <= 0) { continue; }

                string family = GetV17DurableFamily(need.Prefab);
                for (int i = 0; i < cartCount; i++)
                {
                    result.Add(new EquipmentAsset
                    {
                        InstanceKey = "cart:" + need.Id + ":" + i,
                        ItemId = need.Id,
                        Family = family,
                        Utility = GetV17Utility(need.Prefab),
                        UtilityConfidence = GetV17UtilityConfidence(need.Prefab),
                        Condition01 = 1.0,
                        SellValue = 0,
                        AmmoFamily = GetV17AmmoFamily(need.Prefab),
                        CapabilityTags = GetV17CapabilityTags(need.Prefab),
                        UsedRecently = false,
                        NativeSellable = false,
                        Protected = true,
                        AcquiredStation = 0,
                        Origin = EquipmentOrigin.Submarine
                    });
                }
            }

            return result;
        }

        private void ShowV17TradePreview()
        {
            try
            {
                if (!TryCreateContext(
                    out var campaign,
                    out var location,
                    out var cargo,
                    out var onboard,
                    out var pending,
                    out var cartReservations,
                    out IOStorageVirtualStockSnapshot virtualStock,
                    out int totalItems,
                    out int managedItems,
                    out int pendingItems,
                    out int headroom))
                {
                    return;
                }

                Dictionary<string, int> futureReserved =
                    BuyCrateReservationPolicy.MergeWithPending(
                        pending,
                        cartReservations);
                var needs = BuildNeeds(
                    location,
                    cargo,
                    onboard,
                    futureReserved,
                    cartReservations,
                    onlyStore: null);
                var allSubItems = GetV192LogisticsInventoryItems();
                int crewCount = GetV192CrewCount();

                var signals = needs
                    .Where(IsV192AutoManagedNeed)
                    .Select(n => BuildV16Signal(n, allSubItems, crewCount))
                    .ToList();
                int balance = (int)Math.Max(0, Math.Min(int.MaxValue, campaign.GetBalance()));
                var buyContext = new SmartBuyContext
                {
                    Profile = V17Profile,
                    Balance = balance,
                    CrewCount = crewCount,
                    ManagedOwnedTotal = managedItems + pendingItems + cartReservations.TotalQuantity,
                    DepartureEnvironmentRisk = EstimateV17EnvironmentRisk(location),
                    DelegateDurableExecutionToTradePolicy = true,
                    AllowNewNovelTypes = !(state?.StationRestockExecuted ?? false)
                };
                buyContext.CashReserveOverride =
                    BuyCrateReservationPolicy.CombinedCashReserve(
                        buyContext.CashReserveAmount,
                        cartReservations.ReservedCost);

                var requirements = BuildDurableRequirements(
                    signals, needs, allSubItems, crewCount, buyContext.InventoryPressure);
                Location.StoreInfo store = SelectPreviewStore(location, null);
                SellCrateReservations sellReservations =
                    GetManualSubSellReservations(cargo, store);
                var tradeContext = SmartTradePolicy.ContextFromSharedBudget(
                    buyContext,
                    balance,
                    SellCrateReservationPolicy.AvailableMerchantBalance(
                        store?.Balance ?? 0,
                        sellReservations),
                    location.MapIndex);
                var assets = BuildOwnedDurableAssets(
                    cargo,
                    allSubItems,
                    store,
                    needs,
                    pending,
                    virtualStock,
                    requirements,
                    sellReservations);
                var sale = SmartTradePolicy.BuildSalePlan(tradeContext, assets, requirements);
                sale = AppendV192SurplusCommoditySale(
                    cargo,
                    store,
                    allSubItems,
                    sale,
                    sellReservations);
                if (sellReservations.TotalQuantity > 0)
                {
                    consoleService?.NewMessage(
                        $"Manual SellSub cart preserved: {sellReservations.TotalQuantity:N0} items; " +
                        $"{sellReservations.ReservedMerchantBalance:N0} Mk of merchant balance reserved.",
                        Color.LightGray);
                }
                ReportSalePreview(sale, prefix: "Manual");
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("Quick Buy All v1.7 trade preview failed.", ex);
            }
        }

        private void ReportSalePreview(EquipmentSalePlan sale, string prefix)
        {
            if (sale == null) { return; }
            if (sale.Lines.Count == 0)
            {
                consoleService.NewMessage(
                    $"{prefix} sell preview: nothing is safely redundant.",
                    Color.LightGray);
                return;
            }

            consoleService.NewMessage(
                $"{prefix} sell preview: {sale.Lines.Count:N0} exact planned instances, " +
                $"{sale.TotalValue:N0} Mk theoretical value. PREVIEW ONLY.",
                Color.Orange);

            foreach (EquipmentSaleLine line in sale.Lines.Take(8))
            {
                consoleService.NewMessage(
                    $"SELL? {line.ItemId} instance={line.InstanceKey} family={line.Family} value={line.Value:N0}",
                    Color.LightGray);
            }
        }

        private void ShowAmmoDebug()
        {
            if (!TryCreateContext(
                out var campaign,
                out var location,
                out var cargo,
                out var onboard,
                out var pending,
                out var cartReservations,
                out IOStorageVirtualStockSnapshot virtualStock,
                out int totalItems,
                out int managedItems,
                out int pendingItems,
                out int headroom))
            {
                return;
            }

            try
            {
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
                List<Item> allItems = GetV192LogisticsInventoryItems();
                int crewCount = GetV192CrewCount();

                List<StockSignal> signals = needs
                    .Where(IsV192AutoManagedNeed)
                    .Select(n => BuildV16Signal(n, allItems, crewCount))
                    .ToList();
                ApplyV192CapabilityDemand(
                    signals,
                    needs,
                    allItems,
                    futureReserved,
                    virtualStock,
                    crewCount);

                var signalById = signals
                    .Where(x => x != null && !string.IsNullOrWhiteSpace(x.ItemId))
                    .ToDictionary(x => x.ItemId, StringComparer.OrdinalIgnoreCase);

                var rows = new List<string>();
                foreach (Need need in needs)
                {
                    if (need?.Prefab == null) { continue; }
                    TradeItemClassification c = TradeItemClassifier.Classify(need.Prefab);
                    if (c.SupplyKind != SupplyKind.Ammo) { continue; }

                    string id = need.Id;
                    V192AmmoDemandBinding binding = GetV192AmmoDemandBinding(need.Prefab, allItems);
                    string fallbackFamily = TradeItemClassifier.GetAmmoFamily(need.Prefab);
                    string family = !string.IsNullOrWhiteSpace(binding.Family)
                        ? binding.Family
                        : "ammo:" + (string.IsNullOrWhiteSpace(fallbackFamily) ? id : fallbackFamily);

                    signalById.TryGetValue(id, out StockSignal signal);
                    int on = GetCount(onboard, id);
                    int pend = GetCount(pending, id);
                    int cart = cartReservations.GetItemQuantity(id);
                    int store = need.Offers.Sum(o => Math.Max(0, o.Available));
                    int target = signal?.FamilyTarget ?? -1;
                    int familyOwned = signal?.FamilyOwned ?? 0;
                    bool compatible = signal?.EquipmentCompatible ?? false;
                    int consumers = binding.ConsumerCount;

                    rows.Add(
                        $"{id} | onboard={on} pending={pend} cart={cart} store={store} " +
                        $"consumers={consumers} compatible={compatible} " +
                        $"family={family} familyStock={familyOwned}/{target} " +
                        $"learned={need.Learning?.LearnedTarget ?? 0}");
                }

                rows = rows
                    .OrderByDescending(line => line.Contains("compatible=True", StringComparison.OrdinalIgnoreCase))
                    .ThenBy(line => line, StringComparer.OrdinalIgnoreCase)
                    .ToList();

                string header =
                    $"Quick Buy All ammo debug @ {DateTime.Now:O}\n" +
                    $"location={location.NameIdentifier} crew={crewCount} rows={rows.Count} " +
                    $"cart={cartReservations.TotalQuantity}/{cartReservations.ReservedCost}Mk\n";
                string body = header + string.Join(Environment.NewLine, rows);
                string path = Path.Combine("LocalMods", "QuickBuyAll", "ammo_debug.txt");
                File.WriteAllText(path, body);

                consoleService?.NewMessage(
                    $"Quick Buy All ammo debug: {rows.Count} buyable ammo types. Wrote {path}.",
                    Color.LightGreen);

                foreach (string line in rows.Take(20))
                {
                    consoleService?.NewMessage(line, Color.LightGray);
                }
            }
            catch (Exception ex)
            {
                consoleService?.AddWarning("Quick Buy All ammo debug failed: " + ex.Message);
            }
        }

        private void ReportAcquisitionDiagnostics(EquipmentAcquisitionPlan plan)
        {
            if (plan == null) { return; }
            foreach (TradeDiagnosticLine d in plan.Diagnostics
                .Where(d => d.Code.StartsWith("BUY_", StringComparison.Ordinal) ||
                            d.Code.StartsWith("HOLD_", StringComparison.Ordinal))
                .Take(8))
            {
                consoleService.NewMessage(
                    $"v1.7 {d.Code}: family={d.Family} item={d.OfferKey} reason={d.Reason}",
                    Color.LightGray);
            }
        }

        private static string ReadV17StationTradeEpoch()
        {
            try
            {
                string path = Path.GetFullPath(
                    Path.Combine(
                        "LocalMods",
                        "QuickBuyAll",
                        "station_trade_epoch.txt"));
                if (!File.Exists(path)) { return "0"; }
                string value = (File.ReadAllText(path) ?? "").Trim();
                return string.IsNullOrWhiteSpace(value) ? "0" : value;
            }
            catch
            {
                return "0";
            }
        }

        private void PrepareV17StationPurchaseLedger(Location location)
        {
            if (state == null || location == null) { return; }

            string savePath = GameMain.GameSession?.DataPath.SavePath ?? "";
            string stationKey = StationTradeEpochPolicy.BuildStationKey(
                Path.GetFullPath(savePath),
                location.MapIndex,
                location.NameIdentifier.ToString(),
                ReadV17StationTradeEpoch());

            if (StationTradeEpochPolicy.IsNewTradeEpoch(
                state.LastPurchaseStationKey,
                stationKey))
            {
                state.LastPurchaseStationKey = stationKey;
                state.StationPurchased ??=
                    new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
                state.StationPurchased.Clear();
                state.StationRestockExecuted = false;
                state.StationAutoSellExecuted = false;
            }
        }

        private void MarkV17StationRestockExecuted()
        {
            if (state != null)
            {
                state.StationRestockExecuted = true;
            }
        }

        private void MarkV17StationAutoSellExecuted()
        {
            if (state != null)
            {
                state.StationAutoSellExecuted = true;
            }
        }


        private static string GetV17StationPurchaseLedgerKey(
            Location.StoreInfo store,
            string itemId)
        {
            return NormalizeId(store?.Identifier.ToString()) + "|" + NormalizeId(itemId);
        }

        private int GetV17StationPurchased(Location.StoreInfo store, string itemId)
        {
            if (state?.StationPurchased == null) { return 0; }
            string key = GetV17StationPurchaseLedgerKey(store, itemId);
            return state.StationPurchased.TryGetValue(key, out int count)
                ? Math.Max(0, count)
                : 0;
        }

        private void RecordV17StationPurchase(
            Location.StoreInfo store,
            string itemId,
            int quantity)
        {
            if (state == null || store == null || quantity <= 0) { return; }
            state.StationPurchased ??=
                new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            string key = GetV17StationPurchaseLedgerKey(store, itemId);
            if (state.StationPurchased.TryGetValue(key, out int old))
            {
                state.StationPurchased[key] = old + quantity;
            }
            else
            {
                state.StationPurchased[key] = quantity;
            }
        }

        private static Location.StoreInfo SelectPreviewStore(
            Location location,
            Location.StoreInfo onlyStore)
        {
            if (onlyStore != null) { return onlyStore; }
            return location?.Stores?.Values
                .Where(s => s != null)
                .OrderByDescending(s => s.Balance)
                .FirstOrDefault();
        }

        private sealed class V192AmmoDemandBinding
        {
            public string Family { get; set; } = "";
            public int ConsumerCount { get; set; }
        }

        private static void ApplyV192CapabilityDemand(
            List<StockSignal> signals,
            List<Need> needs,
            List<Item> allLogisticsItems,
            Dictionary<string, int> futureReserved,
            IOStorageVirtualStockSnapshot virtualStock,
            int crewCount)
        {
            if (signals == null || signals.Count == 0) { return; }

            crewCount = Math.Max(1, crewCount);
            allLogisticsItems ??= new List<Item>();

            var needById = (needs ?? new List<Need>())
                .Where(n => n?.Prefab != null)
                .ToDictionary(n => n.Id, StringComparer.OrdinalIgnoreCase);
            var prefabById = ItemPrefab.Prefabs
                .Where(p => p != null)
                .GroupBy(
                    p => NormalizeId(p.Identifier.ToString()),
                    StringComparer.OrdinalIgnoreCase)
                .Where(g => !string.IsNullOrWhiteSpace(g.Key))
                .ToDictionary(g => g.Key, g => g.First(), StringComparer.OrdinalIgnoreCase);
            foreach (Need need in needs ?? new List<Need>())
            {
                if (need?.Prefab != null) { prefabById[need.Id] = need.Prefab; }
            }

            Dictionary<string, int> fallbackInstalledAmmo =
                GetV192InstalledAmmoFamilyCounts(allLogisticsItems);
            var ammoBindingCache =
                new Dictionary<string, V192AmmoDemandBinding>(StringComparer.OrdinalIgnoreCase);
            var equippedConsumerCounts =
                new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

            V192AmmoDemandBinding ResolveAmmoBinding(ItemPrefab prefab)
            {
                if (prefab == null) { return new V192AmmoDemandBinding(); }
                string id = NormalizeId(prefab.Identifier.ToString());
                if (ammoBindingCache.TryGetValue(id, out V192AmmoDemandBinding cached))
                {
                    return cached;
                }

                V192AmmoDemandBinding binding =
                    GetV192AmmoDemandBinding(prefab, allLogisticsItems);

                if (string.IsNullOrWhiteSpace(binding.Family))
                {
                    string known = TradeItemClassifier.GetAmmoFamily(prefab);
                    string fallback = string.IsNullOrWhiteSpace(known) ? id : known;
                    binding.Family = "ammo:" + fallback;
                    binding.ConsumerCount =
                        fallbackInstalledAmmo.TryGetValue(fallback, out int count) ? count : 0;
                }

                ammoBindingCache[id] = binding;
                if (binding.ConsumerCount > 0)
                {
                    if (equippedConsumerCounts.TryGetValue(binding.Family, out int old))
                        equippedConsumerCounts[binding.Family] = Math.Max(old, binding.ConsumerCount);
                    else
                        equippedConsumerCounts[binding.Family] = binding.ConsumerCount;
                }
                return binding;
            }

            string ResolveFamily(ItemPrefab prefab)
            {
                if (prefab == null) { return ""; }
                TradeItemClassification c = TradeItemClassifier.Classify(prefab);
                if (c.Disposition != TradeDisposition.AdaptiveConsumable) { return ""; }
                if (c.SupplyKind == SupplyKind.Ammo)
                {
                    return ResolveAmmoBinding(prefab).Family;
                }
                return GetV192DemandFamily(prefab);
            }

            // Family ownership is based on real portable inventory, not installed
            // submarine fixtures. Ammo is mapped through the actual compatible
            // loader/weapon binding when available.
            var familyOwnedEffective = new Dictionary<string, double>(StringComparer.OrdinalIgnoreCase);
            foreach (Item item in allLogisticsItems.Where(i => i?.Prefab != null))
            {
                string family = ResolveFamily(item.Prefab);
                if (string.IsNullOrWhiteSpace(family)) { continue; }

                double contribution = 1.0;
                if (family.StartsWith("ammo", StringComparison.OrdinalIgnoreCase))
                {
                    // Count public ammo by usable fill/condition, not by shell entity.
                    // Loaded/carried/loader-contained/empty/deconstruction-marked ammo
                    // contributes zero through the shared production policy.
                    contribution = AmmoReservePolicy.GetPublicSpareEquivalent(item);
                    if (contribution <= 0.0001) { continue; }
                }

                if (familyOwnedEffective.TryGetValue(family, out double old))
                    familyOwnedEffective[family] = old + contribution;
                else
                    familyOwnedEffective[family] = contribution;
            }

            // Virtual IO Storage stock is a third source alongside physical
            // inventory and future-reserved deliveries/cart entries. Keep it
            // explicit so condition-aware ammo is not mistaken for pending stock.
            if (virtualStock?.Available == true && virtualStock.Entries != null)
            {
                foreach (IOStorageVirtualStockEntry entry in virtualStock.Entries)
                {
                    if (entry == null || entry.Count <= 0) { continue; }
                    string id = NormalizeId(entry.Identifier);
                    if (!prefabById.TryGetValue(id, out ItemPrefab virtualPrefab) ||
                        virtualPrefab == null)
                    {
                        continue;
                    }

                    string family = ResolveFamily(virtualPrefab);
                    if (string.IsNullOrWhiteSpace(family)) { continue; }

                    double perUnit = family.StartsWith(
                        "ammo",
                        StringComparison.OrdinalIgnoreCase)
                        ? AmmoReservePolicy.GetVirtualPublicSpareEquivalent(
                            virtualPrefab,
                            entry.ConditionPercentage,
                            entry.Owner)
                        : AmmoReservePolicy.GetConditionBasedCriticalEquivalent(
                            virtualPrefab,
                            entry.ConditionPercentage);
                    double contribution = QYZ.QuickBuyAll.V18.VirtualStockPlanningPolicy.EffectiveUnits(entry.Count, perUnit);
                    if (contribution <= 0.0001) { continue; }

                    if (familyOwnedEffective.TryGetValue(family, out double old))
                        familyOwnedEffective[family] = old + contribution;
                    else
                        familyOwnedEffective[family] = contribution;
                }
            }

            // Future deliveries and the player's manual Buy cart are already
            // authoritative ledgers. Add them directly rather than deriving them
            // from Owned-physical, which would double-count virtual stock.
            foreach (StockSignal signal in signals)
            {
                if (!needById.TryGetValue(signal.ItemId, out Need need)) { continue; }
                string family = ResolveFamily(need.Prefab);
                signal.DemandFamily = family ?? "";
                if (string.IsNullOrWhiteSpace(signal.DemandFamily)) { continue; }

                int reserved = 0;
                if (futureReserved != null)
                {
                    futureReserved.TryGetValue(signal.ItemId, out reserved);
                    reserved = Math.Max(0, reserved);
                }
                if (reserved > 0)
                {
                    if (familyOwnedEffective.TryGetValue(signal.DemandFamily, out double old))
                        familyOwnedEffective[signal.DemandFamily] = old + reserved;
                    else
                        familyOwnedEffective[signal.DemandFamily] = reserved;
                }
            }

            int reactorCount = GetV192InstalledReactorCount();

            foreach (IGrouping<string, StockSignal> group in signals
                .Where(x => !string.IsNullOrWhiteSpace(x.DemandFamily))
                .GroupBy(x => x.DemandFamily, StringComparer.OrdinalIgnoreCase))
            {
                string family = group.Key;
                int owned = familyOwnedEffective.TryGetValue(family, out double n)
                    ? QYZ.QuickBuyAll.V18.VirtualStockPlanningPolicy
                        .SaturatingNonNegativeInt(n)
                    : 0;
                double ema = group.Sum(x => Math.Max(0.0, x.LearnedAverageConsumption));
                double peak = group.Max(x => Math.Max(0.0, x.RecentPeakConsumption));
                double nearEmpty = group.Max(x => Math.Max(0.0, x.NearEmptyRate));
                int learnedFloor = (int)Math.Ceiling(
                    ema * 2.5 + peak * 1.25 + nearEmpty * 2.0);

                int target;
                double priority;
                bool equipmentRequired = false;

                if (family.StartsWith("ammo", StringComparison.OrdinalIgnoreCase))
                {
                    int installed = equippedConsumerCounts.TryGetValue(family, out int count)
                        ? count
                        : 0;

                    if (installed <= 0 && family.StartsWith("ammo:", StringComparison.OrdinalIgnoreCase))
                    {
                        string ammoFamily = family.Substring("ammo:".Length);
                        installed = fallbackInstalledAmmo.TryGetValue(ammoFamily, out int known)
                            ? known
                            : 0;
                    }

                    equipmentRequired = installed > 0;
                    int equipmentFloor = installed > 0 ? Math.Max(4, installed * 4) : 0;
                    target = installed > 0
                        ? Math.Min(48, Math.Max(equipmentFloor, learnedFloor))
                        : 0;
                    priority = installed > 0 ? 48.0 : -20.0;
                }
                else if (family.Equals("medical:bloodloss", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(
                        crewCount * 2,
                        Math.Max(Math.Max(6, (int)Math.Ceiling(crewCount * 0.50)), learnedFloor));
                    priority = 38.0;
                }
                else if (family.Equals("medical:bleeding", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(
                        crewCount * 2,
                        Math.Max(Math.Max(8, (int)Math.Ceiling(crewCount * 0.75)), learnedFloor));
                    priority = 32.0;
                }
                else if (family.Equals("medical:stabilization", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(
                        crewCount,
                        Math.Max(Math.Max(6, (int)Math.Ceiling(crewCount * 0.40)), learnedFloor));
                    priority = 28.0;
                }
                else if (family.Equals("medical:infection", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(
                        crewCount,
                        Math.Max(Math.Max(4, (int)Math.Ceiling(crewCount * 0.25)), learnedFloor));
                    priority = 22.0;
                }
                else if (family.Equals("medical:husk", StringComparison.OrdinalIgnoreCase) ||
                         family.Equals("medical:antinarc", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(
                        crewCount,
                        Math.Max(Math.Max(4, (int)Math.Ceiling(crewCount * 0.20)), learnedFloor));
                    priority = 24.0;
                }
                else if (family.Equals("medical:analgesic", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(
                        crewCount,
                        Math.Max(Math.Max(4, (int)Math.Ceiling(crewCount * 0.30)), learnedFloor));
                    priority = 20.0;
                }
                else if (family.Equals("medical:antidote", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(crewCount,
                        Math.Max(Math.Max(4, (int)Math.Ceiling(crewCount * 0.20)), learnedFloor));
                    priority = 24.0;
                }
                else if (family.Equals("medical:radiation", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(crewCount,
                        Math.Max(Math.Max(4, (int)Math.Ceiling(crewCount * 0.20)), learnedFloor));
                    priority = 24.0;
                }
                else if (family.Equals("medical:stimulant", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(crewCount,
                        Math.Max(Math.Max(4, (int)Math.Ceiling(crewCount * 0.20)), learnedFloor));
                    priority = 16.0;
                }
                else if (family.Equals("critical:reactorfuel", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(
                        48,
                        Math.Max(Math.Max(8, reactorCount * 8), learnedFloor));
                    priority = 36.0;
                }
                else if (family.StartsWith("medical:", StringComparison.OrdinalIgnoreCase))
                {
                    target = Math.Min(crewCount, learnedFloor);
                    priority = learnedFloor > 0 ? 12.0 : -12.0;
                }
                else if (family.StartsWith("utility:", StringComparison.OrdinalIgnoreCase))
                {
                    // Electrical/building components cannot be distinguished reliably
                    // from installed structure by historical count deltas. Keep their
                    // automatic family target at zero. Explicit manual targets bypass
                    // family caps later in SmartBuyPolicy.
                    target = 0;
                    priority = -30.0;
                }
                else
                {
                    // Materials, food and miscellaneous mod consumables grow only from
                    // real observed use. Manual targets bypass this family cap.
                    target = Math.Min(64, learnedFloor);
                    priority = learnedFloor > 0 ? 4.0 : -18.0;
                }

                foreach (StockSignal signal in group)
                {
                    signal.FamilyOwned = owned;
                    signal.FamilyTarget = Math.Max(0, target);
                    signal.DemandPriorityBonus = priority;
                    if (family.StartsWith("ammo", StringComparison.OrdinalIgnoreCase))
                    {
                        signal.EquipmentCompatible = equipmentRequired;
                    }
                }
            }
        }

        private static string GetV192DemandFamily(ItemPrefab prefab)
        {
            if (prefab == null) { return ""; }

            TradeItemClassification c = TradeItemClassifier.Classify(prefab);
            if (c.Disposition != TradeDisposition.AdaptiveConsumable) { return ""; }

            string id = NormalizeId(prefab.Identifier.ToString());
            if (c.SupplyKind == SupplyKind.Ammo)
            {
                string ammoFamily = TradeItemClassifier.GetAmmoFamily(prefab);
                return "ammo:" + (string.IsNullOrWhiteSpace(ammoFamily) ? id : ammoFamily);
            }

            if (c.SupplyKind == SupplyKind.Medical)
            {
                return TradeItemClassifier.GetDemandFamily(prefab);
            }

            if (c.SupplyKind == SupplyKind.Critical)
            {
                if (ContainsAny(id, "fuelrod")) return "critical:reactorfuel";
                return "critical:" + id;
            }

            if (c.SupplyKind == SupplyKind.Material) return "material:" + id;
            if (c.SupplyKind == SupplyKind.Utility) return "utility:" + id;
            return "other:" + id;
        }

        private static V192AmmoDemandBinding GetV192AmmoDemandBinding(
            ItemPrefab ammoPrefab,
            List<Item> allLogisticsItems)
        {
            if (ammoPrefab == null) { return new V192AmmoDemandBinding(); }

            var semanticConsumerKeys = new List<string>();
            int physicalConsumerCount = 0;

            if (Submarine.MainSub != null)
            {
                List<Item> installedItems = Submarine.MainSub
                    .GetItems(alsoFromConnectedSubs: true)
                    .Where(i => i?.Prefab != null && i.ParentInventory == null)
                    .ToList();

                // Turrets are the actual firing consumers. A single external loader can
                // legally feed multiple linked turrets, so use the same shared production
                // topology policy that the R20 dedicated-server gate exercises.
                int linkedTurretConsumers =
                    AmmoReservePolicy.CountInstalledTurretConsumers(ammoPrefab, installedItems);
                physicalConsumerCount += linkedTurretConsumers;

                foreach (Item turretItem in installedItems)
                {
                    if (turretItem.GetComponent<Turret>() == null) { continue; }

                    string linkedLoaderFamily = "";
                    bool compatible = false;
                    try
                    {
                        if (AmmoReservePolicy.IsAnyContainerCompatibleWithPrefab(
                            turretItem,
                            ammoPrefab))
                        {
                            compatible = true;
                            linkedLoaderFamily = "direct";
                        }
                    }
                    catch { }

                    if (!compatible)
                    {
                        try
                        {
                            foreach (MapEntity linkedEntity in turretItem.linkedTo)
                            {
                                if (linkedEntity is not Item linkedItem || linkedItem.Prefab == null)
                                {
                                    continue;
                                }
                                if (AmmoReservePolicy.IsAnyContainerCompatibleWithPrefab(
                                    linkedItem,
                                    ammoPrefab))
                                {
                                    compatible = true;
                                    linkedLoaderFamily =
                                        NormalizeId(linkedItem.Prefab.Identifier.ToString());
                                    break;
                                }
                            }
                        }
                        catch { }
                    }

                    if (compatible)
                    {
                        semanticConsumerKeys.Add(
                            "turret:" +
                            NormalizeId(turretItem.Prefab.Identifier.ToString()) +
                            "->" + linkedLoaderFamily);
                    }
                }

                // Keep an unlinked compatible loader as one fallback consumer. Once a
                // loader is linked to a compatible turret it must not be counted again,
                // because the turret(s) above already represent the actual fire demand.
                foreach (Item item in installedItems)
                {
                    string id = NormalizeId(item.Prefab.Identifier.ToString());
                    bool loaderLike = ContainsAny(id, "loader", "ammosource");
                    if (!loaderLike || item.GetComponent<Turret>() != null) { continue; }

                    bool compatible = false;
                    try
                    {
                        compatible =
                            AmmoReservePolicy.IsAnyContainerCompatibleWithPrefab(
                                item,
                                ammoPrefab);
                    }
                    catch { }
                    if (!compatible) { continue; }

                    bool feedsCompatibleTurret = false;
                    try
                    {
                        feedsCompatibleTurret = item.linkedTo
                            .OfType<Item>()
                            .Any(linked => linked?.GetComponent<Turret>() != null);
                    }
                    catch { }

                    semanticConsumerKeys.Add("fixed:" + id);
                    if (!feedsCompatibleTurret)
                    {
                        physicalConsumerCount++;
                    }
                }
            }

            foreach (Item item in allLogisticsItems ?? new List<Item>())
            {
                if (item?.Prefab == null) { continue; }
                if (item.GetComponent<RangedWeapon>() == null) { continue; }

                try
                {
                    if (AmmoReservePolicy.IsAnyContainerCompatibleWithPrefab(
                        item,
                        ammoPrefab))
                    {
                        semanticConsumerKeys.Add(
                            "weapon:" + NormalizeId(item.Prefab.Identifier.ToString()));
                        physicalConsumerCount++;
                    }
                }
                catch { }
            }

            if (semanticConsumerKeys.Count == 0 || physicalConsumerCount <= 0)
            {
                return new V192AmmoDemandBinding();
            }

            string key = string.Join(
                "+",
                semanticConsumerKeys
                    .Distinct(StringComparer.OrdinalIgnoreCase)
                    .OrderBy(x => x, StringComparer.OrdinalIgnoreCase));

            return new V192AmmoDemandBinding
            {
                Family = "ammoequip:" + key,
                ConsumerCount = physicalConsumerCount
            };
        }

        private static Dictionary<string, int> GetV192InstalledAmmoFamilyCounts(
            List<Item> allLogisticsItems)
        {
            var result = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

            void Add(string family)
            {
                if (string.IsNullOrWhiteSpace(family)) { return; }
                if (result.TryGetValue(family, out int old)) result[family] = old + 1;
                else result[family] = 1;
            }

            if (Submarine.MainSub != null)
            {
                foreach (Item item in Submarine.MainSub.GetItems(alsoFromConnectedSubs: true))
                {
                    if (item?.Prefab == null || item.ParentInventory != null) { continue; }
                    if (item.GetComponent<Turret>() == null) { continue; }
                    Add(GetV192WeaponAmmoFamily(item.Prefab));
                }
            }

            foreach (Item item in allLogisticsItems ?? new List<Item>())
            {
                if (item?.Prefab == null) { continue; }
                if (item.GetComponent<RangedWeapon>() == null) { continue; }
                Add(GetV192WeaponAmmoFamily(item.Prefab));
            }

            return result;
        }

        private static string GetV192WeaponAmmoFamily(ItemPrefab prefab)
        {
            if (prefab == null) { return ""; }
            string id = NormalizeId(prefab.Identifier.ToString());
            string tags = "";
            try
            {
                tags = string.Join(" ", prefab.Tags.Select(t => NormalizeId(t.ToString())));
            }
            catch { }
            string text = id + " " + tags;

            if (ContainsAny(text, "pulselaser", "pulse_laser")) return "pulselaser";
            if (ContainsAny(text, "depthcharge", "depthchargetube")) return "depthcharge";
            if (ContainsAny(text, "mgturret", "machinegunturret", "sgt_mg")) return "mgturret";
            if (ContainsAny(text, "chaingun")) return "chaingun";
            if (ContainsAny(text, "coilgun")) return "coilgun";
            if (ContainsAny(text, "railgun")) return "railgun";
            if (ContainsAny(text, "scp_python", "357")) return "357";
            if (ContainsAny(text, "scp_meusoc", "scp_ump45", "45cal", "45acp", "45pistol")) return "45";
            if (ContainsAny(text, "scp_smg9", "scp_mp443", "scp_pm", "scp_g17", "scp_cz75", "scp_m92", "9mm", "9x19")) return "9mm";
            if (ContainsAny(text, "shotgun")) return "shotgun";
            if (ContainsAny(text, "smg")) return "smg";
            if (ContainsAny(text, "rifle")) return "rifle";
            if (ContainsAny(text, "revolver")) return "revolver";
            if (ContainsAny(text, "pistol")) return "pistol";
            if (ContainsAny(text, "harpoon")) return "harpoon";
            return "";
        }

        private static int GetV192InstalledReactorCount()
        {
            if (Submarine.MainSub == null) { return 0; }
            return Submarine.MainSub.GetItems(alsoFromConnectedSubs: true)
                .Count(i =>
                    i?.Prefab != null &&
                    i.ParentInventory == null &&
                    NormalizeId(i.Prefab.Identifier.ToString())
                        .IndexOf("reactor", StringComparison.OrdinalIgnoreCase) >= 0);
        }

        private static bool IsV17InstalledEquipmentCompatible(ItemPrefab prefab)
        {
            if (prefab == null || Submarine.MainSub == null) { return false; }

            foreach (Item installed in Submarine.MainSub.GetItems(alsoFromConnectedSubs: true))
            {
                if (installed?.Prefab == null) { continue; }

                try
                {
                    string installedId = NormalizeId(installed.Prefab.Identifier.ToString());
                    bool equipmentLike = ContainsAny(
                        installedId,
                        "turret", "loader", "coilgun", "railgun", "chaingun",
                        "reactor", "battery", "charging", "oxygen", "engine");
                    if (equipmentLike &&
                        AmmoReservePolicy.IsAnyContainerCompatibleWithPrefab(
                            installed,
                            prefab))
                    {
                        return true;
                    }
                }
                catch
                {
                    // Malformed modded containers fail closed.
                }
            }

            return false;
        }

        private static SupplyKind GetV17SupplyKind(ItemPrefab prefab)
        {
            return TradeItemClassifier.Classify(prefab).SupplyKind;
        }

        private static bool IsV17DurablePrefab(ItemPrefab prefab)
        {
            return prefab != null &&
                TradeItemClassifier.Classify(prefab).Disposition == TradeDisposition.DurablePortfolio;
        }

        internal static bool IsV17LikelyDurableId(string id)
        {
            string text = NormalizeId(id);
            return ContainsAny(text,
                "wrench", "screwdriver", "weldingtool", "plasmacutter", "crowbar",
                "toolbelt", "toolbox", "divingsuit", "divingmask", "goggles",
                "uniform", "helmet", "healthscanner", "underwaterscooter",
                "batterycell", "oxygentank", "weldingfueltank",
                "weapon", "gun", "rifle", "pistol", "revolver", "shotgun", "smg",
                "launcher", "stunbaton", "stungun", "melee", "armor", "armour");
        }

        private static string GetV17DurableFamily(ItemPrefab prefab)
        {
            return TradeItemClassifier.GetDurableFamily(prefab);
        }

        private static int GetV17CoverageTarget(string family, int crewCount)
        {
            crewCount = Math.Max(1, crewCount);
            switch (family)
            {
                case "fire_extinguisher": return Math.Max(2, (int)Math.Ceiling(crewCount / 4.0));
                case "repair_tool": return Math.Max(2, (int)Math.Ceiling(crewCount / 3.0));
                case "welding_tool": return Math.Max(2, (int)Math.Ceiling(crewCount / 4.0));
                case "cutting_tool": return Math.Max(2, (int)Math.Ceiling(crewCount / 5.0));
                case "diving_suit": return Math.Max(2, crewCount);
                case "diving_mask": return Math.Max(2, (int)Math.Ceiling(crewCount / 2.0));
                case "armor": return Math.Max(2, (int)Math.Ceiling(crewCount / 2.0));
                case "helmet_optic": return Math.Max(1, (int)Math.Ceiling(crewCount / 6.0));
                case "armor_module_plate": return Math.Max(1, (int)Math.Ceiling(crewCount / 10.0));
                case "armor_module_emfield": return Math.Max(1, (int)Math.Ceiling(crewCount / 10.0));
                case "scanner": return Math.Max(1, (int)Math.Ceiling(crewCount / 5.0));
                case "mobility": return Math.Max(2, (int)Math.Ceiling(crewCount / 4.0));
                case "oxygen_tank": return Math.Max(8, crewCount * 2);
                case "welding_fuel_tank": return Math.Max(6, (int)Math.Ceiling(crewCount * 0.75));
                case "battery_cell": return Math.Max(8, crewCount);
                case "weapon": return Math.Max(2, (int)Math.Ceiling(crewCount / 2.0));
                case "weapon_accessory": return 1;
                case "medical_device": return 1;
                case "prosthetic": return 1;
                case "specialized_storage": return 1;
                case "recipe_unlock": return 1;
                case "training_book": return 1;
                case "genetic_sample": return 2;
                case "utility_tool": return Math.Max(2, (int)Math.Ceiling(crewCount / 4.0));
                default: return 0;
            }
        }

        private static int GetV17FixedSpare(string family, int coverage)
        {
            if (coverage <= 0) { return 0; }
            switch (family)
            {
                case "oxygen_tank": return Math.Min(4, Math.Max(1, coverage / 4));
                case "battery_cell":
                case "welding_fuel_tank": return 2;
                case "specialized_storage":
                case "recipe_unlock":
                case "training_book":
                case "genetic_sample": return 0;
                case "diving_suit":
                case "weapon": return 1;
                default: return 1;
            }
        }

        private static double GetV17Utility(ItemPrefab prefab)
        {
            if (prefab == null) { return 0.0; }
            int price = prefab.DefaultPrice?.Price ?? 0;
            string family = GetV17DurableFamily(prefab);
            double familyBase = family switch
            {
                "diving_suit" => 80.0,
                "weapon" => 70.0,
                "armor" => 65.0,
                "helmet_optic" => 52.0,
                "armor_module_plate" => 50.0,
                "armor_module_emfield" => 58.0,
                "fire_extinguisher" => 50.0,
                "repair_tool" => 55.0,
                "welding_tool" => 55.0,
                "cutting_tool" => 55.0,
                "scanner" => 50.0,
                "mobility" => 48.0,
                "oxygen_tank" => 35.0,
                "welding_fuel_tank" => 30.0,
                "battery_cell" => 30.0,
                "utility_tool" => 40.0,
                "weapon_accessory" => 42.0,
                "medical_device" => 55.0,
                "specialized_storage" => 36.0,
                "recipe_unlock" => 62.0,
                "training_book" => 34.0,
                "genetic_sample" => 44.0,
                "prosthetic" => 45.0,
                _ => 10.0
            };

            return familyBase + Math.Log10(Math.Max(1, price) + 1.0) * 8.0;
        }

        private static double GetV17UtilityConfidence(ItemPrefab prefab)
        {
            return prefab == null ? 0.0 : TradeItemClassifier.Classify(prefab).Confidence;
        }

        private static HashSet<string> GetV17CapabilityTags(ItemPrefab prefab)
        {
            return TradeItemClassifier.GetCapabilityTags(prefab);
        }

        private static string GetV17AmmoFamily(ItemPrefab prefab)
        {
            return TradeItemClassifier.GetAmmoFamily(prefab);
        }

        private static bool IsV17ProtectedItem(Item item)
        {
            if (item?.Prefab == null) { return true; }

            // Never auto-sell a semantically protected prefab.
            if (TradeItemClassifier.Classify(item.Prefab).Disposition == TradeDisposition.ProtectedHold)
            {
                return true;
            }

            // Crew-carried/equipped gear is active equipment, not warehouse surplus.
            try
            {
                if (item.ParentInventory?.Owner is Character) { return true; }
            }
            catch { }

            // A container/tool with contents must be treated as one protected instance.
            // Native SellItems may otherwise remove the outer item together with useful
            // batteries, tanks, ammunition or other nested inventory.
            try
            {
                if (item.OwnInventory?.AllItems?.Any(x => x != null && !x.Removed) == true)
                {
                    return true;
                }
            }
            catch { return true; }

            // Do not race another explicit player action. Use the same
            // authoritative Item.DeconstructItems membership as ammo reserve logic.
            try
            {
                if (AmmoReservePolicy.IsMarkedForDeconstruction(item)) { return true; }
            }
            catch { return true; }

            // Preserve quality-bearing instances. The portfolio scorer currently knows
            // prefab utility + condition but not item-quality modifiers, so selling a
            // high-quality duplicate as if it were ordinary would be unsafe.
            try
            {
                PropertyInfo quality = item.GetType().GetProperty(
                    "Quality",
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                object raw = quality?.GetValue(item);
                if (raw != null &&
                    Convert.ToDouble(raw, System.Globalization.CultureInfo.InvariantCulture) > 0.0)
                {
                    return true;
                }
            }
            catch { return true; }

            return false;
        }

        private static string GetV17SearchText(ItemPrefab prefab)
        {
            if (prefab == null) { return string.Empty; }
            string id = NormalizeId(prefab.Identifier.ToString());
            string name;
            try
            {
                name = NormalizeId(prefab.Name?.ToString());
            }
            catch
            {
                name = string.Empty;
            }
            return id + " " + name;
        }
    }
}


