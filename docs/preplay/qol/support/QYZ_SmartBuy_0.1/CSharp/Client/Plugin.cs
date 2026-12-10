using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Barotrauma;
using Barotrauma.LuaCs;
using Barotrauma.LuaCs.Events;
using Barotrauma.Items.Components;
using HarmonyLib;
using Microsoft.Xna.Framework;

namespace QYZ.SmartBuy;

public sealed class Plugin : IAssemblyPlugin, IEventPluginPreInitialize,
    IEvent<IEventPluginPreInitialize>, IEvent,
    IEventPluginInitialize, IEvent<IEventPluginInitialize>,
    IEventPluginLoadCompleted, IEvent<IEventPluginLoadCompleted>
{
    private enum Profile { Quick, Standard, Combat }
    private enum Kind { Critical, Medical, Ammo, Tool, Material, Utility, Other }

    private sealed class PlanLine
    {
        public readonly ItemPrefab Prefab;
        public readonly PurchasedItem Stock;
        public readonly int Owned;
        public readonly int InCart;
        public readonly int Target;
        public readonly int Need;
        public readonly int UnitPrice;
        public readonly double Score;
        public readonly Kind Kind;

        public PlanLine(ItemPrefab prefab, PurchasedItem stock, int owned, int inCart, int target, int need, int unitPrice, double score, Kind kind)
        {
            Prefab = prefab;
            Stock = stock;
            Owned = owned;
            InCart = inCart;
            Target = target;
            Need = need;
            UnitPrice = unitPrice;
            Score = score;
            Kind = kind;
        }
    }

    private Harmony? harmony;

    private static readonly FieldInfo? ConfirmButtonField = AccessTools.Field(typeof(Store), "confirmButton");
    private static readonly PropertyInfo? ActiveStoreProperty = AccessTools.Property(typeof(Store), "ActiveStore");
    private static readonly PropertyInfo? CargoManagerProperty = AccessTools.Property(typeof(Store), "CargoManager");
    private static readonly PropertyInfo? BalanceProperty = AccessTools.Property(typeof(Store), "Balance");
    private static readonly PropertyInfo? OwnedItemsProperty = AccessTools.Property(typeof(Store), "OwnedItems");
    private static readonly FieldInfo? ActiveTabField = AccessTools.Field(typeof(Store), "activeTab");
    private static readonly MethodInfo? UpdateOwnedItemsMethod = AccessTools.Method(typeof(Store), "UpdateOwnedItems");
    private static readonly MethodInfo? ModifyBuyQuantityMethod = AccessTools.Method(typeof(Store), "ModifyBuyQuantity");
    private static readonly MethodInfo? RefreshBuyingMethod = AccessTools.Method(typeof(Store), "RefreshBuying", new[] { typeof(bool) });

    private static readonly Dictionary<string, double> UsagePressure = new(StringComparer.OrdinalIgnoreCase);
    private static readonly Dictionary<string, int> LastOwned = new(StringComparer.OrdinalIgnoreCase);

    public IEventService? EventService { get; set; }

    public static string LastStatus { get; private set; } = "not-run";
    public static int LastPlanCount { get; private set; }
    public static int LastPlanCost { get; private set; }

    public void PreInitPatching() => Install();
    public void Initialize() => Install();
    public void OnLoadCompleted() => Install();

    private void Install()
    {
        if (harmony != null) return;

        MethodInfo? createUi = AccessTools.Method(typeof(Store), "CreateUI");
        if (createUi == null ||
            ConfirmButtonField == null || ActiveStoreProperty == null || CargoManagerProperty == null ||
            BalanceProperty == null || OwnedItemsProperty == null || ActiveTabField == null ||
            UpdateOwnedItemsMethod == null || ModifyBuyQuantityMethod == null || RefreshBuyingMethod == null)
        {
            LastStatus = "api-drift";
            return;
        }

        harmony = new Harmony("local.qyz.smartbuy");
        harmony.Patch(createUi, postfix: new HarmonyMethod(typeof(Plugin), nameof(AfterStoreCreateUi)));
        LastStatus = "installed";
    }

    private static void AfterStoreCreateUi(Store __instance)
    {
        try
        {
            if (ConfirmButtonField?.GetValue(__instance) is not GUIButton confirmButton) return;
            RectTransform? buttonContainer = confirmButton.RectTransform.Parent;
            if (buttonContainer == null) return;

            AddButton(__instance, buttonContainer, "急需", Profile.Quick,
                "只补生存、维修、燃料等缺口；保留较多现金。");
            AddButton(__instance, buttonContainer, "标准", Profile.Standard,
                "按全船库存、船员人数、船体规模、近期消耗和价格智能补给。");
            AddButton(__instance, buttonContainer, "战备", Profile.Combat,
                "提高医疗、弹药和维修安全库存；仍有预算和库存硬上限。");
        }
        catch (Exception ex)
        {
            LastStatus = "ui-error: " + ex.Message;
        }
    }

    private static void AddButton(Store store, RectTransform parent, string text, Profile profile, string tooltip)
    {
        string key = "qyz-smartbuy-" + profile.ToString().ToLowerInvariant();
        if (parent.Children.Any(c => string.Equals(c.GUIComponent?.UserData as string, key, StringComparison.Ordinal))) return;

        var button = new GUIButton(new RectTransform(new Vector2(0.095f, 1.0f), parent), text, style: "GUIButtonSmall")
        {
            UserData = key,
            ClickSound = GUISoundType.Cart,
            ForceUpperCase = ForceUpperCase.No,
            ToolTip = tooltip,
            OnClicked = (_, _) =>
            {
                Apply(store, profile);
                return true;
            }
        };
    }

    private static void Apply(Store store, Profile profile)
    {
        try
        {
            if (!string.Equals(ActiveTabField?.GetValue(store)?.ToString(), "Buy", StringComparison.Ordinal))
            {
                LastStatus = "switch-to-buy-tab";
                return;
            }

            if (ActiveStoreProperty?.GetValue(store) is not Location.StoreInfo activeStore ||
                CargoManagerProperty?.GetValue(store) is not CargoManager cargo)
            {
                LastStatus = "no-active-store";
                return;
            }

            UpdateOwnedItemsMethod?.Invoke(store, null);
            Dictionary<ItemPrefab, int> owned = ReadOwned(store);
            UpdateUsagePressure(owned);
            HashSet<ItemPrefab> equipmentDemand = BuildEquipmentDemand(activeStore);

            int crew = Math.Max(1, GameMain.GameSession?.CrewManager?.GetCharacters()?.Count() ?? 1);
            int subItems = Submarine.MainSub?.GetItems(true)?.Count ?? 0;
            int ownedTotal = owned.Values.Sum();
            double shipScale = Math.Min(2.75, Math.Max(1.0, 1.0 + Math.Sqrt(Math.Max(0, subItems - 450)) / 80.0));
            double missionRisk = ComputeMissionRisk();
            double inventoryPressure = ownedTotal <= 700 ? 0.0 : Math.Min(0.60, (ownedTotal - 700) / 1800.0);
            int balance = (int)(BalanceProperty?.GetValue(store) ?? 0);
            double reserveFraction = profile switch
            {
                Profile.Quick => 0.60,
                Profile.Standard => 0.30,
                Profile.Combat => 0.10,
                _ => 0.30
            };
            int remainingBudget = Math.Max(0, (int)Math.Floor(balance * (1.0 - reserveFraction)));

            List<PlanLine> lines = new();
            foreach (PurchasedItem stock in activeStore.Stock)
            {
                ItemPrefab? prefab = stock?.ItemPrefab;
                if (prefab == null || stock.Quantity <= 0) continue;
                if (!prefab.CanBeBoughtFrom(activeStore, out PriceInfo? priceInfo) || priceInfo == null) continue;
                if (prefab.DefaultPrice.RequiresUnlock && !CargoManager.HasUnlockedStoreItem(prefab)) continue;

                int current = owned.TryGetValue(prefab, out int c) ? c : 0;
                int inCart = cargo.GetBuyCrateItem(activeStore, prefab)?.Quantity ?? 0;
                Kind kind = Classify(prefab);
                int target = ComputeTarget(prefab, kind, crew, shipScale, profile, current, missionRisk, inventoryPressure);
                int need = Math.Max(0, target - current - inCart);
                if (need <= 0) continue;

                int available = Math.Max(0,
                    stock.Quantity - cargo.GetPurchasedItemCount(activeStore, prefab) - inCart);
                need = Math.Min(need, available);
                need = Math.Min(need, PerItemHardCap(kind, profile));
                if (need <= 0) continue;

                int price = activeStore.GetAdjustedItemBuyPrice(prefab, priceInfo);
                if (price <= 0) continue;

                double score = Priority(kind, profile, missionRisk, inventoryPressure);
                if (current > 0) score += 24.0;
                if (equipmentDemand.Contains(prefab)) score += 34.0;
                score += Math.Min(35.0, Pressure(prefab) * 35.0);
                score += Math.Min(20.0, need * 2.0);
                int regular = activeStore.GetAdjustedItemBuyPrice(prefab, priceInfo, considerDailySpecials: false);
                if (regular > price)
                {
                    score += Math.Min(18.0, 18.0 * (regular - price) / Math.Max(1.0, regular));
                }

                lines.Add(new PlanLine(prefab, stock, current, inCart, target, need, price, score, kind));
            }

            // Avoid buying every exotic modded ammo/material type. Prefer items already used on the ship.
            lines = PruneNovelVariety(lines, profile, inventoryPressure, equipmentDemand);

            int totalCost = 0;
            int addedLines = 0;
            foreach (PlanLine line in lines.OrderByDescending(l => l.Score).ThenBy(l => l.UnitPrice))
            {
                if (remainingBudget < line.UnitPrice) continue;
                int affordable = remainingBudget / line.UnitPrice;
                int qty = Math.Min(line.Need, affordable);
                if (qty <= 0) continue;

                bool ok = (bool)(ModifyBuyQuantityMethod?.Invoke(store, new object[] { line.Stock, qty }) ?? false);
                if (!ok) continue;

                int cost = qty * line.UnitPrice;
                remainingBudget -= cost;
                totalCost += cost;
                addedLines++;
            }

            RefreshBuyingMethod?.Invoke(store, new object[] { false });
            LastPlanCount = addedLines;
            LastPlanCost = totalCost;
            LastStatus = $"ok:{profile};lines={addedLines};cost={totalCost};crew={crew};shipItems={subItems};owned={ownedTotal};missionRisk={missionRisk:0.00};pressure={inventoryPressure:0.00}";
        }
        catch (Exception ex)
        {
            LastStatus = "apply-error: " + ex.GetBaseException().Message;
        }
    }

    private static Dictionary<ItemPrefab, int> ReadOwned(Store store)
    {
        Dictionary<ItemPrefab, int> result = new();
        if (OwnedItemsProperty?.GetValue(store) is not IDictionary dict) return result;

        foreach (DictionaryEntry entry in dict)
        {
            if (entry.Key is not ItemPrefab prefab || entry.Value == null) continue;
            PropertyInfo? totalProp = entry.Value.GetType().GetProperty("Total", BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
            if (totalProp?.GetValue(entry.Value) is int total) result[prefab] = total;
        }
        return result;
    }

    private static HashSet<ItemPrefab> BuildEquipmentDemand(Location.StoreInfo activeStore)
    {
        var demand = new HashSet<ItemPrefab>();
        if (Submarine.MainSub == null) return demand;

        List<ItemContainer> restrictiveContainers = Submarine.MainSub.GetItems(true)
            .Select(i => i.GetComponent<ItemContainer>())
            .OfType<ItemContainer>()
            .Where(c => c.ContainableItemIdentifiers.Any())
            .ToList();

        if (restrictiveContainers.Count == 0) return demand;

        foreach (PurchasedItem stock in activeStore.Stock)
        {
            ItemPrefab prefab = stock.ItemPrefab;
            if (prefab == null) continue;
            if (restrictiveContainers.Any(c => c.CanBeContained(prefab)))
            {
                demand.Add(prefab);
            }
        }
        return demand;
    }

    private static void UpdateUsagePressure(Dictionary<ItemPrefab, int> owned)
    {
        HashSet<string> seen = new(StringComparer.OrdinalIgnoreCase);
        foreach ((ItemPrefab prefab, int current) in owned)
        {
            string id = prefab.Identifier.ToString();
            seen.Add(id);
            int previous = LastOwned.TryGetValue(id, out int p) ? p : current;
            double old = UsagePressure.TryGetValue(id, out double u) ? u : 0.0;
            int consumed = Math.Max(0, previous - current);
            double signal = Math.Min(1.0, consumed / Math.Max(2.0, previous * 0.5));
            UsagePressure[id] = old * 0.72 + signal * 0.28;
            LastOwned[id] = current;
        }

        foreach (string id in LastOwned.Keys.Where(k => !seen.Contains(k)).ToList())
        {
            UsagePressure[id] = (UsagePressure.TryGetValue(id, out double u) ? u : 0.0) * 0.72;
            LastOwned[id] = 0;
        }
    }

    private static double Pressure(ItemPrefab prefab) =>
        UsagePressure.TryGetValue(prefab.Identifier.ToString(), out double p) ? p : 0.0;

    private static List<PlanLine> PruneNovelVariety(List<PlanLine> lines, Profile profile, double inventoryPressure, HashSet<ItemPrefab> equipmentDemand)
    {
        int novelAmmoLimit = profile switch { Profile.Quick => 0, Profile.Standard => 3, Profile.Combat => 6, _ => 3 };
        int novelMaterialLimit = profile switch { Profile.Quick => 0, Profile.Standard => 4, Profile.Combat => 6, _ => 4 };
        if (inventoryPressure >= 0.25)
        {
            novelAmmoLimit = Math.Min(novelAmmoLimit, 1);
            novelMaterialLimit = 0;
        }

        HashSet<ItemPrefab> keep = new(lines.Where(l => l.Owned > 0 || l.Kind is Kind.Critical or Kind.Medical or Kind.Tool or Kind.Utility)
            .Select(l => l.Prefab));

        IEnumerable<PlanLine> novelAmmo = lines.Where(l => l.Owned == 0 && l.Kind == Kind.Ammo);
        List<PlanLine> equipmentAmmo = novelAmmo.Where(l => equipmentDemand.Contains(l.Prefab))
            .OrderByDescending(l => l.Score).ToList();
        IEnumerable<PlanLine> chosenAmmo = equipmentAmmo.Count > 0
            ? equipmentAmmo.Take(novelAmmoLimit)
            : novelAmmo.OrderByDescending(l => l.Score).Take(Math.Min(1, novelAmmoLimit));
        foreach (PlanLine l in chosenAmmo) keep.Add(l.Prefab);
        foreach (PlanLine l in lines.Where(l => l.Owned == 0 && l.Kind == Kind.Material)
                     .OrderByDescending(l => l.Score).Take(novelMaterialLimit)) keep.Add(l.Prefab);

        return lines.Where(l => keep.Contains(l.Prefab)).ToList();
    }

    private static int ComputeTarget(ItemPrefab prefab, Kind kind, int crew, double shipScale, Profile profile, int current, double missionRisk, double inventoryPressure)
    {
        string token = Token(prefab);
        double mode = profile switch { Profile.Quick => 0.65, Profile.Standard => 1.0, Profile.Combat => 1.55, _ => 1.0 };

        double raw =
            HasAny(token, "reactorfuel", "fuelrod", "fuel rod") ? 6 + crew * 0.75 :
            HasAny(token, "oxygen", "oxygentank", "oxygen tank") ? crew * 2.0 + 4 :
            HasAny(token, "weldingfuel", "welding fuel") ? 4 + crew * 0.9 :
            HasAny(token, "divingsuit", "diving suit") ? crew + 2 :
            kind switch
            {
                Kind.Critical => 6 + crew * 1.2,
                Kind.Medical => 8 + crew * 2.0,
                Kind.Ammo => 12 + crew * 3.5,
                Kind.Tool => 2 + Math.Ceiling(crew / 3.0),
                Kind.Material => 5 + crew * 0.5,
                Kind.Utility => 4 + crew * 0.5,
                _ => current > 0 ? current : 0
            };

        double pressureBoost = 1.0 + Pressure(prefab) * 0.8;
        double missionBoost = kind switch
        {
            Kind.Medical => 1.0 + missionRisk * 0.55,
            Kind.Ammo => 1.0 + missionRisk * 0.75,
            Kind.Critical => 1.0 + missionRisk * 0.20,
            _ => 1.0
        };
        double bloatMultiplier = kind is Kind.Critical or Kind.Medical
            ? 1.0
            : Math.Max(0.35, 1.0 - inventoryPressure);
        int target = (int)Math.Ceiling(raw * shipScale * mode * pressureBoost * missionBoost * bloatMultiplier);
        return Math.Min(target, PerItemHardCap(kind, profile) + current);
    }

    private static int PerItemHardCap(Kind kind, Profile profile)
    {
        int mode = profile switch { Profile.Quick => 1, Profile.Standard => 2, Profile.Combat => 3, _ => 2 };
        return kind switch
        {
            Kind.Critical => 8 * mode,
            Kind.Medical => 10 * mode,
            Kind.Ammo => 16 * mode,
            Kind.Tool => 3 * mode,
            Kind.Material => 8 * mode,
            Kind.Utility => 5 * mode,
            _ => 2 * mode
        };
    }

    private static double Priority(Kind kind, Profile profile, double missionRisk, double inventoryPressure)
    {
        double baseScore = kind switch
        {
            Kind.Critical => 120,
            Kind.Medical => 100,
            Kind.Tool => 86,
            Kind.Ammo => 82,
            Kind.Utility => 70,
            Kind.Material => 55,
            _ => 15
        };
        if (profile == Profile.Quick && kind is Kind.Ammo or Kind.Material or Kind.Other) baseScore -= 80;
        if (profile == Profile.Combat && kind is Kind.Ammo or Kind.Medical) baseScore += 35;
        if (kind == Kind.Ammo) baseScore += missionRisk * 30.0;
        if (kind == Kind.Medical) baseScore += missionRisk * 24.0;
        if (kind is Kind.Material or Kind.Utility or Kind.Other) baseScore -= inventoryPressure * 60.0;
        return baseScore;
    }

    private static double ComputeMissionRisk()
    {
        if (GameMain.GameSession == null) return 0.0;

        double risk = 0.0;
        foreach (Mission mission in GameMain.GameSession.Missions)
        {
            string token = (mission.GetType().Name + " " + mission.Prefab.Identifier.ToString()).ToLowerInvariant();
            if (HasAny(token, "combat", "monster", "kill", "pirate", "xeno", "alien", "nest", "boss")) risk = Math.Max(risk, 1.0);
            else if (HasAny(token, "ruin", "salvage", "wreck", "beacon", "escort")) risk = Math.Max(risk, 0.55);
            else risk = Math.Max(risk, 0.20);
        }
        return risk;
    }

    private static Kind Classify(ItemPrefab prefab)
    {
        string t = Token(prefab);
        if (HasAny(t, "reactorfuel", "fuelrod", "oxygen", "oxygentank", "weldingfuel", "divingsuit")) return Kind.Critical;
        if (HasAny(t, "medical", "medicine", "bandage", "morphine", "saline", "bloodpack", "antidote", "antibiotic")) return Kind.Medical;
        if (HasAny(t, "ammo", "ammunition", "magazine", "shell", "cartridge", "bullet", "railgun", "coilgun", "chaingun", "depthcharge", "torpedo")) return Kind.Ammo;
        if (HasAny(t, "tool", "wrench", "screwdriver", "welder", "weldingtool", "scooter", "battery")) return Kind.Tool;
        if (HasAny(t, "material", "mineral", "ore", "ingot", "craft", "chemical", "rubber", "steel", "titanium", "aluminium", "aluminum")) return Kind.Material;
        if (HasAny(t, "utility", "equipment", "electrical", "mechanical")) return Kind.Utility;
        return Kind.Other;
    }

    private static string Token(ItemPrefab prefab)
    {
        string tags = string.Join(" ", prefab.Tags.Select(t => t.ToString()));
        return (prefab.Identifier.ToString() + " " + prefab.Name.ToString() + " " + tags + " " + prefab.Category).ToLowerInvariant();
    }

    private static bool HasAny(string token, params string[] needles) => needles.Any(token.Contains);

    public void Dispose()
    {
        if (harmony != null) harmony.UnpatchAll(harmony.Id);
        harmony = null;
        LastStatus = "disposed";
    }
}
