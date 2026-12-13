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
            if (manualTarget > 0) { return true; }
            if (manualTarget == 0) { return false; }

            TradeItemClassification classification = TradeItemClassifier.Classify(need.Prefab);

            if (string.Equals(classification.DurableFamily, "recipe_unlock", StringComparison.Ordinal))
            {
                GameSession session = GameMain.GameSession;
                Character controlled = Character.Controlled;
                if (session == null || controlled == null) { return false; }

                try
                {
                    return TradeItemClassifier.HasLockedRecipe(
                        TradeItemClassifier.GetUnlockRecipeIds(need.Prefab),
                        recipeId => session.HasUnlockedRecipe(controlled, new Identifier(recipeId)));
                }
                catch
                {
                    // Recipe state is authoritative live session state. If it is not
                    // available, fail closed instead of buying another blueprint.
                    return false;
                }
            }

            if (string.Equals(classification.DurableFamily, "training_book", StringComparison.Ordinal))
            {
                try
                {
                    List<Character> crew = GetV192CrewCharacters();
                    HashSet<string> skills = TradeItemClassifier.GetTrainingSkillIds(need.Prefab);
                    if (crew.Count == 0 || skills.Count == 0) { return false; }

                    return TradeItemClassifier.HasTeamSkillGap(
                        skills,
                        skillId =>
                        {
                            Identifier id = new Identifier(skillId);
                            float best = 0f;
                            foreach (Character character in crew)
                            {
                                if (character == null || character.IsDead) { continue; }
                                best = Math.Max(best, character.GetSkillLevel(id));
                            }
                            return best;
                        },
                        threshold: 40f);
                }
                catch
                {
                    // Training is optional. Missing/ambiguous crew skill state must
                    // never turn a book into an automatic purchase.
                    return false;
                }
            }

            if (string.Equals(classification.DurableFamily, "genetic_sample", StringComparison.Ordinal))
            {
                try
                {
                    // Genes are useful only when the crew has the equipment to apply
                    // them. This avoids buying rare samples as speculative collectibles.
                    return GetV192LogisticsInventoryItems()
                        .Any(item =>
                        {
                            string id = NormalizeId(item?.Prefab?.Identifier.ToString());
                            return !string.IsNullOrWhiteSpace(id) &&
                                   id.IndexOf("genesplicer", StringComparison.OrdinalIgnoreCase) >= 0 &&
                                   id.IndexOf("blueprint", StringComparison.OrdinalIgnoreCase) < 0;
                        });
                }
                catch
                {
                    return false;
                }
            }

            return classification.AutoBuyEnabled;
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
                string path = Path.Combine("LocalMods", "QuickBuyAll", "trade_coverage_v192.json");
                Directory.CreateDirectory(Path.GetDirectoryName(path) ?? ".");
                using (var buffer = new MemoryStream())
                {
                    using (var writer = new Utf8JsonWriter(
                        buffer,
                        new JsonWriterOptions { Indented = true }))
                    {
                        writer.WriteStartObject();
                        writer.WriteString("schema", "qyz-quickbuyall-trade-coverage-v192");
                        writer.WriteString("generated_at", DateTime.Now.ToString("O"));
                        writer.WriteNumber("station_map_index", location.MapIndex);
                        writer.WriteNumber("unique_trade_prefabs", rows.Count);
                        writer.WriteNumber("buyable_prefabs", buyableIds.Count);
                        writer.WriteNumber("sellable_prefabs", sellableIds.Count);
                        writer.WriteNumber("adaptive_consumables", adaptive);
                        writer.WriteNumber("durable_portfolio", durable);
                        writer.WriteNumber("surplus_commodity", commodity);
                        writer.WriteNumber("explicit_hold", holds);
                        writer.WriteNumber("unaccounted", unaccounted);
                        writer.WriteBoolean("gate_pass", unaccounted == 0);
                        writer.WritePropertyName("hold_reason_counts");
                        writer.WriteStartObject();
                        foreach (KeyValuePair<string, int> group in holdReasonCounts)
                        {
                            writer.WriteNumber(group.Key, group.Value);
                        }
                        writer.WriteEndObject();
                        writer.WriteNumber("detail_limit", DetailLimit);
                        writer.WriteNumber("detail_truncated", Math.Max(0, rows.Count - DetailLimit));
                        writer.WritePropertyName("items");
                        writer.WriteStartArray();
                        foreach (V192CoverageItem row in rows.Take(DetailLimit))
                        {
                            writer.WriteStartObject();
                            writer.WriteString("Id", row.Id);
                            writer.WriteBoolean("Buyable", row.Buyable);
                            writer.WriteBoolean("Sellable", row.Sellable);
                            writer.WriteString("Disposition", row.Disposition.ToString());
                            writer.WriteString("SupplyKind", row.SupplyKind);
                            writer.WriteString("DurableFamily", row.DurableFamily);
                            writer.WriteNumber("BaseTarget", row.BaseTarget);
                            writer.WriteNumber("Confidence", row.Confidence);
                            writer.WriteString("Reason", row.Reason);
                            writer.WritePropertyName("CapabilityTags");
                            writer.WriteStartArray();
                            foreach (string tag in row.CapabilityTags) { writer.WriteStringValue(tag); }
                            writer.WriteEndArray();
                            writer.WriteEndObject();
                        }
                        writer.WriteEndArray();
                        writer.WriteEndObject();
                    }
                    File.WriteAllBytes(path, buffer.ToArray());
                }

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
