using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Barotrauma;
using Microsoft.Xna.Framework;

namespace QuickBuyAllMod
{
    public sealed partial class QuickBuyAllPlugin
    {
        private sealed class V192CoverageItem
        {
            public string Id { get; set; } = "";
            public bool Buyable { get; set; }
            public bool Sellable { get; set; }
            public TradeDisposition Disposition { get; set; }
            public string SupplyKind { get; set; } = "";
            public string DurableFamily { get; set; } = "";
            public int BaseTarget { get; set; }
            public double Confidence { get; set; }
            public string Reason { get; set; } = "";
            public string[] CapabilityTags { get; set; } = Array.Empty<string>();
        }

        private static bool IsV192AutoManagedNeed(Need need)
        {
            if (need?.Prefab == null) { return false; }
            int manualTarget = need.Learning?.ManualTarget ?? -1;
            return TradeItemClassifier.IsAutoManaged(need.Prefab, manualTarget);
        }

        private void ShowV192TradeCoverage()
        {
            try
            {
                CampaignMode campaign = GameMain.GameSession?.Campaign;
                Location location = campaign?.Map?.CurrentLocation;
                CargoManager cargo = campaign?.CargoManager;
                if (campaign == null || location == null || cargo == null)
                {
                    consoleService?.AddWarning("QYZ coverage: no active campaign location.");
                    return;
                }

                var prefabs = new Dictionary<string, ItemPrefab>(StringComparer.OrdinalIgnoreCase);
                var buyableIds = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                var sellableIds = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

                if (location.Stores != null)
                {
                    foreach (Location.StoreInfo store in location.Stores.Values.Where(s => s != null))
                    {
                        foreach (var stockItem in store.Stock)
                        {
                            ItemPrefab prefab = stockItem?.ItemPrefab;
                            if (prefab == null || stockItem.Quantity <= 0) { continue; }
                            if (!IsPurchasable(store, prefab, out _)) { continue; }

                            string id = NormalizeId(prefab.Identifier.ToString());
                            if (string.IsNullOrWhiteSpace(id)) { continue; }
                            prefabs[id] = prefab;
                            buyableIds.Add(id);
                        }
                    }
                }

                foreach (Item item in cargo.GetSellableItemsFromSub() ?? Enumerable.Empty<Item>())
                {
                    ItemPrefab prefab = item?.Prefab;
                    if (prefab == null) { continue; }

                    string id = NormalizeId(prefab.Identifier.ToString());
                    if (string.IsNullOrWhiteSpace(id)) { continue; }
                    prefabs[id] = prefab;
                    sellableIds.Add(id);
                }

                List<V192CoverageItem> rows = prefabs
                    .OrderBy(kv => kv.Key, StringComparer.OrdinalIgnoreCase)
                    .Select(kv =>
                    {
                        TradeItemClassification c = TradeItemClassifier.Classify(kv.Value);
                        return new V192CoverageItem
                        {
                            Id = kv.Key,
                            Buyable = buyableIds.Contains(kv.Key),
                            Sellable = sellableIds.Contains(kv.Key),
                            Disposition = c.Disposition,
                            SupplyKind = c.SupplyKind.ToString(),
                            DurableFamily = c.DurableFamily ?? "",
                            BaseTarget = c.BaseTarget,
                            Confidence = Math.Round(c.Confidence, 3),
                            Reason = c.Reason ?? "",
                            CapabilityTags = c.CapabilityTags.OrderBy(x => x, StringComparer.Ordinal).ToArray()
                        };
                    })
                    .ToList();

                int adaptive = rows.Count(r => r.Disposition == TradeDisposition.AdaptiveConsumable);
                int durable = rows.Count(r => r.Disposition == TradeDisposition.DurablePortfolio);
                int commodity = rows.Count(r => r.Disposition == TradeDisposition.SurplusCommodity);
                int holds = rows.Count(r => r.Disposition == TradeDisposition.ProtectedHold);
                int unaccounted = rows.Count(r => string.IsNullOrWhiteSpace(r.Reason));

                var holdReasonCounts = rows
                    .Where(r => r.Disposition == TradeDisposition.ProtectedHold)
                    .GroupBy(r => r.Reason ?? "", StringComparer.Ordinal)
                    .OrderByDescending(g => g.Count())
                    .ThenBy(g => g.Key, StringComparer.Ordinal)
                    .ToDictionary(g => g.Key, g => g.Count(), StringComparer.Ordinal);

                const int DetailLimit = 1000;
                var payload = new
                {
                    schema = "qyz-quickbuyall-trade-coverage-v192",
                    generated_at = DateTime.Now.ToString("O"),
                    station_map_index = location.MapIndex,
                    unique_trade_prefabs = rows.Count,
                    buyable_prefabs = buyableIds.Count,
                    sellable_prefabs = sellableIds.Count,
                    adaptive_consumables = adaptive,
                    durable_portfolio = durable,
                    surplus_commodity = commodity,
                    explicit_hold = holds,
                    unaccounted = unaccounted,
                    gate_pass = unaccounted == 0,
                    hold_reason_counts = holdReasonCounts,
                    detail_limit = DetailLimit,
                    detail_truncated = Math.Max(0, rows.Count - DetailLimit),
                    items = rows.Take(DetailLimit).ToArray()
                };

                string path = Path.Combine("LocalMods", "QuickBuyAll", "trade_coverage_v192.json");
                Directory.CreateDirectory(Path.GetDirectoryName(path) ?? ".");
                File.WriteAllText(path, JsonSerializer.Serialize(payload, JsonOptions));

                consoleService?.NewMessage(
                    $"QYZ trade coverage v1.9.4: {rows.Count:N0} unique trade prefabs; " +
                    $"BUY={buyableIds.Count:N0}, SELL={sellableIds.Count:N0}; " +
                    $"adaptive={adaptive:N0}, durable={durable:N0}, commodity={commodity:N0}, explicit HOLD={holds:N0}, " +
                    $"unaccounted={unaccounted:N0}. Evidence: {path}",
                    unaccounted == 0 ? Color.LightGreen : Color.OrangeRed);

                foreach (var group in holdReasonCounts.Take(8))
                {
                    consoleService?.NewMessage(
                        $"  HOLD {group.Key}: {group.Value:N0}",
                        Color.LightGray);
                }
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("QYZ trade coverage v1.9.4 audit failed.", ex);
            }
        }
    }
}
