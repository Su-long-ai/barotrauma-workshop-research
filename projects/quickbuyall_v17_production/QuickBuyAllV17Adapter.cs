using System;
using System.Collections.Generic;
using System.Linq;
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
                out int totalItems,
                out int managedItems,
                out int pendingItems,
                out int headroom))
            {
                return;
            }

            try
            {
                var needs = BuildNeeds(location, cargo, onboard, pending, onlyStore);
                var allSubItems = Submarine.MainSub?.GetItems(alsoFromConnectedSubs: true)
                    .Where(i => i?.Prefab != null)
                    .ToList() ?? new List<Item>();
                int crewCount = Math.Max(
                    1,
                    Character.CharacterList.Count(c =>
                        c != null &&
                        !c.IsDead &&
                        c.TeamID == CharacterTeamType.Team1));

                var signals = needs
                    .Select(n => BuildV16Signal(n, allSubItems, crewCount))
                    .ToList();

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
                    ManagedOwnedTotal = Math.Max(0, managedItems + pendingItems),
                    DelegateDurableExecutionToTradePolicy = true
                };

                int stationIndex = location.GetHashCode();
                var cycle = new StationTradeCycle(stationIndex);

                var durableRequirements = BuildDurableRequirements(
                    signals, needs, allSubItems, crewCount, buyContext.InventoryPressure);
                var previewStore = SelectPreviewStore(location, onlyStore);
                var preTradeContext = SmartTradePolicy.ContextFromSharedBudget(
                    buyContext,
                    startingBalance,
                    previewStore?.Balance ?? 0,
                    stationIndex);
                var ownedAssets = BuildOwnedDurableAssets(
                    cargo, allSubItems, previewStore, needs, pending);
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
                long consumableBudgetStart = consumableBudget;
                int consumableBought = ExecuteConsumablePlan(
                    cargo,
                    consumablePlan,
                    needs,
                    ref headroom,
                    ref consumableBudget,
                    planned);

                long consumableSpent = consumableBudgetStart - consumableBudget;
                int balanceAfterConsumables = (int)Math.Max(
                    0,
                    Math.Min(int.MaxValue, startingBalanceLong - consumableSpent));

                SmartTradeContext tradeContext = cycle.OpenDurablePurchase(
                    balanceAfterConsumables,
                    previewStore?.Balance ?? 0);

                var offerBindings = BuildDurableOffers(needs);
                var durableOffers = offerBindings.Values
                    .Select(b => BuildEquipmentOffer(b))
                    .ToList();

                EquipmentAcquisitionPlan durablePlan = SmartTradePolicy.BuildAcquisitionPlan(
                    tradeContext,
                    ownedAssets,
                    durableOffers,
                    durableRequirements);

                long durableBudget = tradeContext.SpendableBudget;
                long durableBudgetStart = durableBudget;
                int durableBought = ExecuteDurablePlan(
                    cargo,
                    durablePlan,
                    offerBindings,
                    ref headroom,
                    ref durableBudget,
                    planned);

                long durableSpent = durableBudgetStart - durableBudget;

                cycle.OpenPostPurchaseSale();
                cycle.CompleteWithoutFinalReplan();

                CommitExpectedCounts(
                    onboard,
                    pending,
                    planned,
                    totalItems,
                    managedItems,
                    pendingItems);

                int totalBought = consumableBought + durableBought;
                long totalSpent = consumableSpent + durableSpent;

                consoleService.NewMessage(
                    $"Quick Buy All v1.7: bought {totalBought:N0} items " +
                    $"({consumableBought:N0} consumable, {durableBought:N0} durable), " +
                    $"{totalSpent:N0} Mk; used {startingHeadroom - headroom:N0}/{startingHeadroom:N0} item headroom. " +
                    $"Cash reserve {pinnedBuyContext.CashReserveAmount:N0} Mk. " +
                    "Selling is preview-only until exact-instance runtime acceptance.",
                    Color.LightGreen);

                ReportAcquisitionDiagnostics(durablePlan);
            }
            catch (Exception ex)
            {
                consoleService?.AddWarning(
                    "Quick Buy All v1.7 adapter failed closed; falling back to proven v1.5 buying only: " +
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
            if (plan == null || plan.Lines.Count == 0 || headroom <= 0 || moneyBudget <= 0)
            {
                return 0;
            }

            var byId = needs.ToDictionary(n => n.Id, StringComparer.OrdinalIgnoreCase);
            var buckets = new Dictionary<Location.StoreInfo, PurchaseBucket>();
            int bought = 0;

            foreach (PurchasePlanLine line in plan.Lines)
            {
                if (!byId.TryGetValue(line.ItemId, out var need)) { continue; }
                int allocated = AllocateNeed(
                    need,
                    line.Quantity,
                    buckets,
                    ref headroom,
                    ref moneyBudget,
                    planned);
                bought += allocated;
                if (headroom <= 0 || moneyBudget <= 0) { break; }
            }

            SubmitPurchaseBuckets(cargo, buckets);
            return bought;
        }

        private int ExecuteDurablePlan(
            CargoManager cargo,
            EquipmentAcquisitionPlan plan,
            Dictionary<string, V17OfferBinding> bindings,
            ref int headroom,
            ref long moneyBudget,
            Dictionary<string, int> planned)
        {
            if (plan == null || plan.Lines.Count == 0 || headroom <= 0 || moneyBudget <= 0)
            {
                return 0;
            }

            var buckets = new Dictionary<Location.StoreInfo, PurchaseBucket>();
            int bought = 0;

            foreach (EquipmentBuyLine line in plan.Lines)
            {
                if (!bindings.TryGetValue(line.OfferKey, out var binding)) { continue; }
                int price = Math.Max(0, binding.Offer.UnitPrice);
                if (price <= 0) { continue; }

                int affordable = (int)Math.Min(int.MaxValue, moneyBudget / price);
                int quantity = Math.Min(
                    line.Quantity,
                    Math.Min(binding.Offer.Available, Math.Min(headroom, affordable)));

                if (quantity <= 0) { continue; }

                AddPurchase(buckets, binding.Offer.Store, binding.Offer.Prefab, quantity);
                binding.Offer.Available -= quantity;
                headroom -= quantity;
                moneyBudget -= (long)price * quantity;
                bought += quantity;
                Increment(planned, binding.Need.Id, quantity);
            }

            SubmitPurchaseBuckets(cargo, buckets);
            return bought;
        }

        private static void SubmitPurchaseBuckets(
            CargoManager cargo,
            Dictionary<Location.StoreInfo, PurchaseBucket> buckets)
        {
            foreach (PurchaseBucket bucket in buckets.Values)
            {
                var purchased = bucket.Quantities
                    .Where(p => p.Value > 0)
                    .Select(p => new PurchasedItem(p.Key, p.Value) { DeliverImmediately = false })
                    .ToList();

                if (purchased.Count > 0)
                {
                    cargo.PurchaseItems(bucket.Store.Identifier, purchased, removeFromCrate: true);
                }
            }

            if (buckets.Count > 0)
            {
                GameMain.Client?.SendCampaignState();
            }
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
                IsNovelType = need.Current <= 0 && need.Learning.Observations <= 0,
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
                    if (offer.Available <= 0 || offer.UnitPrice <= 0) { continue; }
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

        private List<EquipmentAsset> BuildOwnedDurableAssets(
            CargoManager cargo,
            List<Item> allSubItems,
            Location.StoreInfo previewStore,
            List<Need> needs,
            Dictionary<string, int> pending)
        {
            var nativeSellable = new HashSet<Item>(
                cargo.GetSellableItemsFromSub() ?? Enumerable.Empty<Item>());

            Dictionary<ItemPrefab, int> sellValues = previewStore == null
                ? new Dictionary<ItemPrefab, int>()
                : cargo.GetSellValuesAtCurrentLocation(
                    previewStore.Identifier,
                    allSubItems.Select(i => i.Prefab).Distinct());

            var result = new List<EquipmentAsset>();
            foreach (Item item in allSubItems)
            {
                if (item?.Prefab == null || !IsV17DurablePrefab(item.Prefab)) { continue; }
                string family = GetV17DurableFamily(item.Prefab);
                if (string.IsNullOrWhiteSpace(family)) { continue; }

                string itemId = NormalizeId(item.Prefab.Identifier.ToString());
                sellValues.TryGetValue(item.Prefab, out int sellValue);
                bool manualBuyDisabled =
                    state?.Items != null &&
                    state.Items.TryGetValue(itemId, out var learning) &&
                    learning != null &&
                    learning.ManualTarget == 0;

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
                    Protected = IsV17ProtectedItem(item) || manualBuyDisabled,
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
                    out int totalItems,
                    out int managedItems,
                    out int pendingItems,
                    out int headroom))
                {
                    return;
                }

                var needs = BuildNeeds(location, cargo, onboard, pending, onlyStore: null);
                var allSubItems = Submarine.MainSub?.GetItems(alsoFromConnectedSubs: true)
                    .Where(i => i?.Prefab != null)
                    .ToList() ?? new List<Item>();
                int crewCount = Math.Max(
                    1,
                    Character.CharacterList.Count(c =>
                        c != null && !c.IsDead && c.TeamID == CharacterTeamType.Team1));

                var signals = needs.Select(n => BuildV16Signal(n, allSubItems, crewCount)).ToList();
                int balance = (int)Math.Max(0, Math.Min(int.MaxValue, campaign.GetBalance()));
                var buyContext = new SmartBuyContext
                {
                    Profile = V17Profile,
                    Balance = balance,
                    CrewCount = crewCount,
                    ManagedOwnedTotal = managedItems + pendingItems,
                    DepartureEnvironmentRisk = EstimateV17EnvironmentRisk(location),
                    DelegateDurableExecutionToTradePolicy = true
                };

                var requirements = BuildDurableRequirements(
                    signals, needs, allSubItems, crewCount, buyContext.InventoryPressure);
                Location.StoreInfo store = SelectPreviewStore(location, null);
                var tradeContext = SmartTradePolicy.ContextFromSharedBudget(
                    buyContext,
                    balance,
                    store?.Balance ?? 0,
                    location.GetHashCode());
                var assets = BuildOwnedDurableAssets(
                    cargo, allSubItems, store, needs, pending);
                var sale = SmartTradePolicy.BuildSalePlan(tradeContext, assets, requirements);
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

        private static bool IsV17InstalledEquipmentCompatible(ItemPrefab prefab)
        {
            if (prefab == null || Submarine.MainSub == null) { return false; }

            foreach (Item installed in Submarine.MainSub.GetItems(alsoFromConnectedSubs: true))
            {
                ItemContainer container = installed?.GetComponent<ItemContainer>();
                if (container == null) { continue; }

                try
                {
                    string installedId = NormalizeId(installed.Prefab?.Identifier.ToString());
                    bool equipmentLike = ContainsAny(
                        installedId,
                        "turret", "loader", "coilgun", "railgun", "chaingun",
                        "reactor", "battery", "charging", "oxygen", "engine");
                    if (equipmentLike && container.CanBeContained(prefab))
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
            string text = GetV17SearchText(prefab);
            if (ContainsAny(text,
                "morphine", "opium", "saline", "bloodpack", "stabilozine", "antibiotic",
                "antidama", "calyxanide", "antibleeding", "medicine", "medical", "drug"))
            {
                return SupplyKind.Medical;
            }
            if (ContainsAny(text,
                "ammo", "round", "shell", "bullet", "bolt", "harpoon", "magazine"))
            {
                return SupplyKind.Ammo;
            }
            if (ContainsAny(text,
                "fuelrod", "reactorfuel", "oxygen", "weldingfuel"))
            {
                return SupplyKind.Critical;
            }
            if (ContainsAny(text,
                "wrench", "screwdriver", "weldingtool", "plasmacutter", "crowbar",
                "tool", "divingsuit", "divingmask", "scanner", "scooter"))
            {
                return SupplyKind.Tool;
            }
            if (BulkMaterials.Any(m => text.IndexOf(m, StringComparison.OrdinalIgnoreCase) >= 0) ||
                ContainsAny(text, "material", "crafting"))
            {
                return SupplyKind.Material;
            }
            if (ContainsAny(text, "wire", "component", "relay", "detector"))
            {
                return SupplyKind.Utility;
            }
            return SupplyKind.Other;
        }

        private static bool IsV17DurablePrefab(ItemPrefab prefab)
        {
            if (prefab == null) { return false; }
            string text = GetV17SearchText(prefab);

            if (ContainsAny(text,
                "morphine", "opium", "saline", "bloodpack", "stabilozine", "antibiotic",
                "antidama", "calyxanide", "antibleeding", "medicine", "medical", "drug",
                "ammo", "round", "shell", "bullet", "bolt", "magazine",
                "fuelrod", "reactorfuel", "material", "crafting") ||
                BulkMaterials.Any(m => text.IndexOf(m, StringComparison.OrdinalIgnoreCase) >= 0))
            {
                return false;
            }

            if (ContainsAny(text,
                "wrench", "screwdriver", "weldingtool", "plasmacutter", "crowbar",
                "toolbelt", "toolbox", "divingsuit", "divingmask", "goggles",
                "uniform", "helmet", "healthscanner", "scanner", "underwaterscooter", "scooter",
                "batterycell", "oxygentank", "weldingfueltank",
                "weapon", "gun", "rifle", "pistol", "revolver", "shotgun", "smg",
                "launcher", "stunbaton", "stungun", "melee", "armor", "armour"))
            {
                return true;
            }

            // Unknown modded goods fail closed as durable-with-no-coverage instead of
            // entering consumable learning and being stockpiled indefinitely.
            return GetV17SupplyKind(prefab) == SupplyKind.Other;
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
            string text = GetV17SearchText(prefab);
            if (ContainsAny(text, "wrench", "screwdriver")) { return "repair_tool"; }
            if (ContainsAny(text, "weldingtool")) { return "welding_tool"; }
            if (ContainsAny(text, "plasmacutter")) { return "cutting_tool"; }
            if (ContainsAny(text, "divingsuit")) { return "diving_suit"; }
            if (ContainsAny(text, "divingmask")) { return "diving_mask"; }
            if (ContainsAny(text, "helmet", "armor", "armour", "uniform")) { return "armor"; }
            if (ContainsAny(text, "healthscanner", "scanner")) { return "scanner"; }
            if (ContainsAny(text, "underwaterscooter", "scooter")) { return "mobility"; }
            if (ContainsAny(text, "oxygentank")) { return "oxygen_tank"; }
            if (ContainsAny(text, "weldingfueltank")) { return "welding_fuel_tank"; }
            if (ContainsAny(text, "batterycell")) { return "battery_cell"; }
            if (ContainsAny(text, "weapon", "gun", "rifle", "pistol", "revolver", "shotgun",
                "smg", "launcher", "stunbaton", "stungun", "melee"))
            {
                return "weapon";
            }
            if (ContainsAny(text, "toolbelt", "toolbox", "crowbar")) { return "utility_tool"; }
            return "unknown_durable:" + NormalizeId(prefab.Identifier.ToString());
        }

        private static int GetV17CoverageTarget(string family, int crewCount)
        {
            crewCount = Math.Max(1, crewCount);
            switch (family)
            {
                case "repair_tool": return Math.Max(2, (int)Math.Ceiling(crewCount / 3.0));
                case "welding_tool": return Math.Max(2, (int)Math.Ceiling(crewCount / 4.0));
                case "cutting_tool": return Math.Max(2, (int)Math.Ceiling(crewCount / 5.0));
                case "diving_suit": return Math.Max(2, crewCount);
                case "diving_mask": return Math.Max(2, (int)Math.Ceiling(crewCount / 2.0));
                case "armor": return Math.Max(2, (int)Math.Ceiling(crewCount / 2.0));
                case "scanner": return Math.Max(1, (int)Math.Ceiling(crewCount / 5.0));
                case "mobility": return Math.Max(2, (int)Math.Ceiling(crewCount / 4.0));
                case "oxygen_tank": return Math.Max(8, crewCount * 2);
                case "welding_fuel_tank": return Math.Max(6, (int)Math.Ceiling(crewCount * 0.75));
                case "battery_cell": return Math.Max(8, crewCount);
                case "weapon": return Math.Max(2, (int)Math.Ceiling(crewCount / 2.0));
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
                "repair_tool" => 55.0,
                "welding_tool" => 55.0,
                "cutting_tool" => 55.0,
                "scanner" => 50.0,
                "mobility" => 48.0,
                "oxygen_tank" => 35.0,
                "welding_fuel_tank" => 30.0,
                "battery_cell" => 30.0,
                "utility_tool" => 40.0,
                _ => 10.0
            };

            return familyBase + Math.Log10(Math.Max(1, price) + 1.0) * 8.0;
        }

        private static double GetV17UtilityConfidence(ItemPrefab prefab)
        {
            string family = GetV17DurableFamily(prefab);
            if (family.StartsWith("unknown_durable:", StringComparison.Ordinal)) { return 0.35; }
            string text = GetV17SearchText(prefab);
            bool specialist = ContainsAny(text, "stun", "armor", "armour", "diving", "scanner");
            return specialist ? 0.78 : 0.72;
        }

        private static HashSet<string> GetV17CapabilityTags(ItemPrefab prefab)
        {
            string text = GetV17SearchText(prefab);
            var caps = new HashSet<string>(StringComparer.Ordinal);
            if (ContainsAny(text, "wrench", "screwdriver", "repair")) caps.Add("repair");
            if (ContainsAny(text, "welding")) caps.Add("welding");
            if (ContainsAny(text, "plasmacutter", "cutting", "cutter")) caps.Add("cutting");
            if (ContainsAny(text, "diving", "pressure")) caps.Add("diving");
            if (ContainsAny(text, "oxygen")) caps.Add("oxygen");
            if (ContainsAny(text, "scooter", "mobility")) caps.Add("mobility");
            if (ContainsAny(text, "stun", "shock", "electric")) caps.Add("stun");
            if (ContainsAny(text, "armor", "armour", "ballistic")) caps.Add("armor");
            if (ContainsAny(text, "scanner")) caps.Add("scanner");
            if (ContainsAny(text, "explosive", "grenade", "launcher")) caps.Add("explosive");
            if (ContainsAny(text, "rifle", "pistol", "revolver", "shotgun", "smg", "gun", "weapon"))
                caps.Add("ranged");
            if (ContainsAny(text, "melee", "crowbar", "knife")) caps.Add("melee");
            return caps;
        }

        private static string GetV17AmmoFamily(ItemPrefab prefab)
        {
            string text = GetV17SearchText(prefab);
            foreach (string family in new[]
            {
                "shotgun", "smg", "rifle", "revolver", "pistol",
                "harpoon", "coilgun", "railgun", "chaingun"
            })
            {
                if (text.IndexOf(family, StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    return family;
                }
            }
            return string.Empty;
        }

        private static bool IsV17ProtectedItem(Item item)
        {
            if (item?.Prefab == null) { return true; }
            string text = GetV17SearchText(item.Prefab);
            if (ContainsAny(text,
                "mission", "quest", "unique", "artifact", "idcard", "captainid",
                "keycard", "objective"))
            {
                return true;
            }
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
