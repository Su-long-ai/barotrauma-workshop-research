using System;
using System.Collections.Generic;
using System.Linq;
using Barotrauma;
using QYZ.QuickBuyAll.V192;
using QYZ.QuickBuyAll.V17;

namespace QuickBuyAllMod
{
    public sealed partial class QuickBuyAllPlugin
    {
        private EquipmentSalePlan AppendV192SurplusCommoditySale(
            CargoManager cargo,
            Location.StoreInfo store,
            List<Item> allSubItems,
            EquipmentSalePlan existing,
            SellCrateReservations manualSellReservations = null)
        {
            EquipmentSalePlan plan = existing ?? new EquipmentSalePlan();
            if (cargo == null || store == null || allSubItems == null) { return plan; }

            int availableMerchantBalance =
                SellCrateReservationPolicy.AvailableMerchantBalance(
                    store.Balance,
                    manualSellReservations);
            int remainingBalance = Math.Max(
                0,
                availableMerchantBalance - Math.Max(0, plan.TotalValue));
            plan.InitialStoreBalance = Math.Max(
                plan.InitialStoreBalance,
                availableMerchantBalance);
            plan.RemainingStoreBalance = remainingBalance;
            if (remainingBalance <= 0) { return plan; }

            List<Item> nativeSellable =
                (cargo.GetSellableItemsFromSub() ?? Enumerable.Empty<Item>())
                    .Where(i => i?.Prefab != null)
                    .ToList();

            var existingIds = new HashSet<string>(
                plan.Lines.Select(l => NormalizeId(l.ItemId)),
                StringComparer.OrdinalIgnoreCase);

            var allCounts = allSubItems
                .Where(i => i?.Prefab != null)
                .GroupBy(i => NormalizeId(i.Prefab.Identifier.ToString()), StringComparer.OrdinalIgnoreCase)
                .ToDictionary(g => g.Key, g => g.Count(), StringComparer.OrdinalIgnoreCase);

            foreach (var group in nativeSellable
                .GroupBy(i => NormalizeId(i.Prefab.Identifier.ToString()), StringComparer.OrdinalIgnoreCase))
            {
                string id = group.Key;
                if (string.IsNullOrWhiteSpace(id) ||
                    existingIds.Contains(id) ||
                    (manualSellReservations?.ContainsItem(id) ?? false))
                {
                    continue;
                }

                List<Item> prefix = group.ToList();
                if (prefix.Count == 0 || prefix[0]?.Prefab == null) { continue; }

                ItemPrefab prefab = prefix[0].Prefab;
                TradeItemClassification classification = TradeItemClassifier.Classify(prefab);
                if (classification.Disposition != TradeDisposition.SurplusCommodity ||
                    !classification.AutoSellCandidate)
                {
                    continue;
                }

                LearningRecord learning = null;
                if (state?.Items != null)
                {
                    state.Items.TryGetValue(id, out learning);
                }

                // Manual target 0 means "do not automate this item", not "liquidate it".
                if (learning?.ManualTarget == 0) { continue; }

                int reserveTarget = classification.BaseTarget;
                if (learning != null)
                {
                    if (learning.ManualTarget > 0)
                    {
                        reserveTarget = learning.ManualTarget;
                    }
                    else
                    {
                        int learned = Math.Max(
                            Math.Max(0, learning.LearnedTarget),
                            (int)Math.Ceiling(
                                Math.Max(0.0, learning.EmaUse) * 2.20 +
                                Math.Max(0.0, learning.PeakUse) * 0.80));
                        reserveTarget = Math.Max(reserveTarget, learned);
                    }
                }

                int owned = allCounts.TryGetValue(id, out int count) ? count : 0;
                Dictionary<ItemPrefab, int> values =
                    cargo.GetSellValuesAtCurrentLocation(store.Identifier, new[] { prefab });
                if (!values.TryGetValue(prefab, out int unitValue) || unitValue <= 0) { continue; }

                int quantity = SurplusCommodityPolicy.ComputeSafeSaleQuantity(
                    owned,
                    reserveTarget,
                    prefix.Count,
                    unitValue,
                    remainingBalance,
                    protectedItem: false);

                if (quantity <= 0) { continue; }

                long value = (long)quantity * unitValue;
                if (value > remainingBalance || value > int.MaxValue) { continue; }

                foreach (Item item in prefix.Take(quantity))
                {
                    plan.Lines.Add(new EquipmentSaleLine
                    {
                        InstanceKey = item.ID.ToString(),
                        ItemId = id,
                        Family = "commodity:" + id,
                        Origin = EquipmentOrigin.Submarine,
                        Value = unitValue,
                        Reason =
                            $"surplus-commodity owned={owned};target={reserveTarget};" +
                            $"reserve={SurplusCommodityPolicy.ComputeHysteresisReserve(reserveTarget)}"
                    });
                }

                plan.TotalValue += (int)value;
                remainingBalance -= (int)value;
                plan.RemainingStoreBalance = remainingBalance;
                existingIds.Add(id);

                plan.Diagnostics.Add(new TradeDiagnosticLine
                {
                    Code = "SELL_SURPLUS_COMMODITY",
                    Family = "commodity:" + id,
                    OfferKey = id,
                    Reason = $"quantity={quantity};unit={unitValue};reserve-target={reserveTarget}"
                });

                if (remainingBalance <= 0) { break; }
            }

            return plan;
        }

        private static int GetV192CommodityTarget(
            TradeItemClassification classification,
            LearningRecord learning)
        {
            int reserve = Math.Max(0, classification?.BaseTarget ?? 0);
            if (learning == null) { return reserve; }
            if (learning.ManualTarget >= 0) { return Math.Max(0, learning.ManualTarget); }

            int learned = Math.Max(
                Math.Max(0, learning.LearnedTarget),
                (int)Math.Ceiling(
                    Math.Max(0.0, learning.EmaUse) * 2.20 +
                    Math.Max(0.0, learning.PeakUse) * 0.80));
            return Math.Max(reserve, learned);
        }
    }
}
