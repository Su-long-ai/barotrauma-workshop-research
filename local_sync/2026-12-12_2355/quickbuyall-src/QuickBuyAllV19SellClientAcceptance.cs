#if QYZ_V19_SELL_CLIENT_ACCEPTANCE
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Plugins;
using Microsoft.Xna.Framework;
using QYZ.QuickBuyAll.V16;
using QYZ.QuickBuyAll.V17;

namespace QuickBuyAllMod
{
    public sealed partial class QuickBuyAllPlugin
    {
        private bool v19SellAcceptanceActive;
        private int v19SellStage;
        private int v19SellTicks;
        private long v19SellBeforeBalance;
        private int v19SellExpectedValue;
        private string[] v19SellPlannedKeys = Array.Empty<string>();
        private string[] v19SellBeforeKeys = Array.Empty<string>();

        private static readonly string V19SellRequestPath =
            Path.Combine("LocalMods", "QuickBuyAll", "acceptance_v19_sell_request.flag");
        private static readonly string V19SellResultPath =
            Path.Combine("LocalMods", "QuickBuyAll", "acceptance_v19_sell_client_result.json");

        partial void ArmV18ClientAcceptanceIfRequested()
        {
            if (!File.Exists(V19SellRequestPath)) { return; }
            try { File.Delete(V19SellRequestPath); } catch { }

            v19SellAcceptanceActive = true;
            hookService.RegisterHook<PluginOnPreUpdateDelegate>(OnV19SellAcceptanceTick);
            consoleService?.NewMessage(
                "QYZ Logistics v1.9 disposable SELL acceptance armed.",
                Color.Orange);
        }

        private void OnV19SellAcceptanceTick(float deltaTime)
        {
            if (!v19SellAcceptanceActive) { return; }

            try
            {
                v19SellTicks++;
                switch (v19SellStage)
                {
                    case 0:
                        if (!GameMain.Instance.HasLoaded || GameMain.GameSession != null) { return; }
                        LoadV19SellDisposableSave();
                        v19SellStage = 1;
                        v19SellTicks = 0;
                        return;

                    case 1:
                        if (v19SellTicks < 30) { return; }
                        if (!TryBuildV19SellPlan(
                            out EquipmentSalePlan sale,
                            out Location.StoreInfo store,
                            out CargoManager cargo))
                        {
                            return;
                        }

                        if (sale.Lines.Count == 0)
                        {
                            WriteV19SellResult(new
                            {
                                status = "NO_ELIGIBLE_SALE",
                                generated_at = DateTime.Now.ToString("O"),
                                save = "QYZ_B1_CLIENT_ACCEPTANCE.save",
                                saved = false,
                                planned_count = 0,
                                note = "Disposable save currently has no safely redundant durable item."
                            });
                            v19SellAcceptanceActive = false;
                            return;
                        }

                        List<Item> sellable = (cargo.GetSellableItemsFromSub() ?? Enumerable.Empty<Item>())
                            .Where(i => i?.Prefab != null)
                            .ToList();
                        v19SellBeforeKeys = sellable.Select(i => i.ID.ToString()).ToArray();
                        v19SellPlannedKeys = sale.Lines.Select(l => l.InstanceKey)
                            .Distinct(StringComparer.Ordinal)
                            .OrderBy(x => x, StringComparer.Ordinal)
                            .ToArray();

                        bool exactAll = true;
                        int expected = 0;
                        foreach (var group in sale.Lines.GroupBy(
                            l => NormalizeId(l.ItemId),
                            StringComparer.OrdinalIgnoreCase))
                        {
                            List<Item> native = sellable
                                .Where(i => string.Equals(
                                    NormalizeId(i.Prefab.Identifier.ToString()),
                                    group.Key,
                                    StringComparison.OrdinalIgnoreCase))
                                .ToList();

                            string[] nativeKeys = native.Select(i => i.ID.ToString()).ToArray();
                            string[] plannedKeys = group.Select(l => l.InstanceKey).ToArray();
                            exactAll &= SmartTradePolicy.IsExactNativeSalePrefix(nativeKeys, plannedKeys);

                            if (native.Count == 0) { exactAll = false; continue; }
                            var values = cargo.GetSellValuesAtCurrentLocation(
                                store.Identifier,
                                new[] { native[0].Prefab });
                            if (!values.TryGetValue(native[0].Prefab, out int unit) || unit <= 0)
                            {
                                exactAll = false;
                                continue;
                            }
                            expected += unit * plannedKeys.Length;
                        }

                        if (!exactAll || expected <= 0 || expected > store.Balance)
                        {
                            WriteV19SellResult(new
                            {
                                status = "PRECOMMIT_GUARD_FAIL",
                                generated_at = DateTime.Now.ToString("O"),
                                save = "QYZ_B1_CLIENT_ACCEPTANCE.save",
                                saved = false,
                                planned_count = sale.Lines.Count,
                                exact_prefix_all = exactAll,
                                expected_value = expected,
                                merchant_balance = store.Balance
                            });
                            v19SellAcceptanceActive = false;
                            return;
                        }

                        v19SellExpectedValue = expected;
                        v19SellBeforeBalance = GameMain.GameSession.Campaign.GetBalance();
                        ExecuteV17SafeAutoSellCommand();
                        v19SellStage = 2;
                        v19SellTicks = 0;
                        return;

                    case 2:
                        if (v19SellTicks < 40) { return; }
                        CampaignMode campaign = GameMain.GameSession?.Campaign;
                        CargoManager afterCargo = campaign?.CargoManager;
                        if (campaign == null || afterCargo == null) { return; }

                        string[] afterKeys = (afterCargo.GetSellableItemsFromSub() ?? Enumerable.Empty<Item>())
                            .Where(i => i?.Prefab != null)
                            .Select(i => i.ID.ToString())
                            .ToArray();

                        var afterSet = new HashSet<string>(afterKeys, StringComparer.Ordinal);
                        string[] removed = v19SellBeforeKeys
                            .Where(k => !afterSet.Contains(k))
                            .Distinct(StringComparer.Ordinal)
                            .OrderBy(x => x, StringComparer.Ordinal)
                            .ToArray();

                        long gained = campaign.GetBalance() - v19SellBeforeBalance;
                        bool exactRemoved = removed.SequenceEqual(v19SellPlannedKeys, StringComparer.Ordinal);
                        bool valueExact = gained == v19SellExpectedValue;
                        bool passed = exactRemoved && valueExact && v19SellPlannedKeys.Length > 0;

                        WriteV19SellResult(new
                        {
                            status = passed ? "PASS" : "FAIL",
                            generated_at = DateTime.Now.ToString("O"),
                            save = "QYZ_B1_CLIENT_ACCEPTANCE.save",
                            saved = false,
                            planned_keys = v19SellPlannedKeys,
                            removed_keys = removed,
                            exact_removed_instances = exactRemoved,
                            expected_value = v19SellExpectedValue,
                            observed_balance_gain = gained,
                            balance_exact = valueExact,
                            automatic_sell_commit = true
                        });

                        consoleService?.NewMessage(
                            passed
                                ? "QYZ Logistics v1.9 disposable SELL acceptance PASS."
                                : "QYZ Logistics v1.9 disposable SELL acceptance FAIL.",
                            passed ? Color.LightGreen : Color.Orange);
                        v19SellAcceptanceActive = false;
                        return;
                }
            }
            catch (Exception ex)
            {
                WriteV19SellResult(new
                {
                    status = "FAIL",
                    generated_at = DateTime.Now.ToString("O"),
                    saved = false,
                    error = ex.ToString()
                });
                v19SellAcceptanceActive = false;
            }
        }

        private static void LoadV19SellDisposableSave()
        {
            string root = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Daedalic Entertainment GmbH",
                "Barotrauma");
            string save = Path.Combine(root, "QYZ_B1_CLIENT_ACCEPTANCE.save");
            if (!File.Exists(save))
            {
                throw new FileNotFoundException("Disposable v1.9 sell acceptance save not found.", save);
            }
            SaveUtil.LoadGame(CampaignDataPath.CreateRegular(save));
        }

        private bool TryBuildV19SellPlan(
            out EquipmentSalePlan sale,
            out Location.StoreInfo store,
            out CargoManager cargo)
        {
            sale = null;
            store = null;
            cargo = null;

            CampaignMode campaign = GameMain.GameSession?.Campaign;
            Location location = campaign?.Map?.CurrentLocation;
            cargo = campaign?.CargoManager;
            if (campaign == null || location?.Stores == null || location.Stores.Count == 0 ||
                cargo == null || Submarine.MainSub == null)
            {
                return false;
            }

            Dictionary<string, int> onboard = GetCurrentSubCounts(
                out int totalItems,
                out int managedItems);
            Dictionary<string, int> pending = GetPendingCounts(location, cargo, out int pendingItems);
            List<Need> needs = BuildNeeds(location, cargo, onboard, pending, onlyStore: null);
            List<Item> allSubItems = Submarine.MainSub.GetItems(alsoFromConnectedSubs: true)
                .Where(i => i?.Prefab != null)
                .ToList();
            int crewCount = Math.Max(
                1,
                Character.CharacterList.Count(c =>
                    c != null && !c.IsDead && c.TeamID == CharacterTeamType.Team1));

            List<StockSignal> signals = needs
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
            store = SelectPreviewStore(location, null);
            if (store == null) { return false; }

            SmartTradeContext tradeContext = SmartTradePolicy.ContextFromSharedBudget(
                buyContext,
                balance,
                store.Balance,
                location.MapIndex);
            List<EquipmentAsset> assets = BuildOwnedDurableAssets(
                cargo,
                allSubItems,
                store,
                needs,
                pending);
            sale = SmartTradePolicy.BuildSalePlan(tradeContext, assets, requirements);
            return true;
        }

        private static void WriteV19SellResult(object payload)
        {
            try
            {
                File.WriteAllText(
                    V19SellResultPath,
                    JsonSerializer.Serialize(payload, new JsonSerializerOptions { WriteIndented = true }));
            }
            catch { }
        }
    }
}
#endif
