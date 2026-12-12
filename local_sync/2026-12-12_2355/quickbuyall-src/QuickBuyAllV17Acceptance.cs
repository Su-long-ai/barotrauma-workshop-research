#if QYZ_ACCEPTANCE
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Plugins;
using Microsoft.Xna.Framework;

namespace QuickBuyAllMod
{
    public sealed class QuickBuyAllV17AcceptancePlugin : IBarotraumaPlugin
    {
        private ISimpleHookService hooks;
        private IDebugConsole console;
        private bool active;
        private int stage;
        private int ticks;
        private Snapshot before;
        private Snapshot afterFirst;
        private Snapshot afterSecond;
        private Snapshot afterReload;

        private static readonly string ModDir = Path.Combine("LocalMods", "QuickBuyAll");
        private static readonly string RequestPath = Path.Combine(ModDir, "acceptance_request.flag");
        private static readonly string ResultPath = Path.Combine(ModDir, "acceptance_result.json");

        public void Init()
        {
            if (!File.Exists(RequestPath)) { return; }

            try { File.Delete(RequestPath); } catch { }

            active = true;
            hooks = PluginServiceProvider.GetService<ISimpleHookService>();
            console = PluginServiceProvider.GetService<IDebugConsole>();
            hooks.RegisterHook<PluginOnPreUpdateDelegate>(OnTick);
            console?.NewMessage("QYZ QuickBuyAll v1.7 disposable acceptance harness armed.", Color.Orange);
        }

        public void OnContentLoaded() { }
        public void Dispose() { }

        private void OnTick(float deltaTime)
        {
            if (!active) { return; }

            try
            {
                ticks++;

                switch (stage)
                {
                    case 0:
                        if (!GameMain.Instance.HasLoaded || GameMain.GameSession != null) { return; }
                        LoadDisposableSave();
                        stage = 1;
                        ticks = 0;
                        return;

                    case 1:
                        if (!TrySnapshot(out before)) { return; }
                        ExecuteConsoleCommand("buyallstation");
                        stage = 2;
                        ticks = 0;
                        return;

                    case 2:
                        if (ticks < 20 || !TrySnapshot(out afterFirst)) { return; }
                        ExecuteConsoleCommand("buyallstation");
                        stage = 3;
                        ticks = 0;
                        return;

                    case 3:
                        if (ticks < 20 || !TrySnapshot(out afterSecond)) { return; }
                        ExecuteConsoleCommand("buysellpreview");
                        SaveUtil.SaveGame(GameMain.GameSession.DataPath);
                        var reloadPath = GameMain.GameSession.DataPath;
                        SaveUtil.LoadGame(reloadPath);
                        stage = 4;
                        ticks = 0;
                        return;

                    case 4:
                        if (ticks < 30 || !TrySnapshot(out afterReload)) { return; }
                        ExecuteConsoleCommand("buyallstation");
                        stage = 5;
                        ticks = 0;
                        return;

                    case 5:
                        if (ticks < 20 || !TrySnapshot(out var afterReloadSecond)) { return; }
                        WriteResult(afterReloadSecond);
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
            if (method == null)
            {
                throw new MissingMethodException("Barotrauma.DebugConsole.ExecuteCommand(string)");
            }
            method.Invoke(null, new object[] { command });
        }

        private static void LoadDisposableSave()
        {
            string root = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Daedalic Entertainment GmbH",
                "Barotrauma");
            string save = Path.Combine(root, "QYZ_QBA_V17_ACCEPTANCE.save");

            if (!File.Exists(save))
            {
                throw new FileNotFoundException("Disposable acceptance save not found.", save);
            }

            SaveUtil.LoadGame(CampaignDataPath.CreateRegular(save));
        }

        private static bool TrySnapshot(out Snapshot snapshot)
        {
            snapshot = null;

            var campaign = GameMain.GameSession?.Campaign;
            var location = campaign?.Map?.CurrentLocation;
            var cargo = campaign?.CargoManager;
            var sub = Submarine.MainSub;

            if (campaign == null || location?.Stores == null || location.Stores.Count == 0 ||
                cargo == null || sub == null)
            {
                return false;
            }

            var pendingById = new SortedDictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            int pendingTotal = 0;

            foreach (var store in location.Stores.Values)
            {
                if (store == null) { continue; }
                foreach (var stockItem in store.Stock)
                {
                    var prefab = stockItem?.ItemPrefab;
                    if (prefab == null) { continue; }
                    int count = cargo.GetPurchasedItemCount(store, prefab);
                    if (count <= 0) { continue; }
                    string id = prefab.Identifier.ToString();
                    pendingById.TryGetValue(id, out int old);
                    pendingById[id] = old + count;
                    pendingTotal += count;
                }
            }

            var onboardById = new SortedDictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            int onboardTotal = 0;
            foreach (var item in sub.GetItems(alsoFromConnectedSubs: true))
            {
                if (item?.Prefab == null) { continue; }
                string id = item.Prefab.Identifier.ToString();
                onboardById.TryGetValue(id, out int old);
                onboardById[id] = old + 1;
                onboardTotal++;
            }

            snapshot = new Snapshot
            {
                Balance = campaign.GetBalance(),
                PendingTotal = pendingTotal,
                OnboardTotal = onboardTotal,
                StoreCount = location.Stores.Count,
                PendingById = pendingById,
                OnboardById = onboardById
            };
            return true;
        }

        private void WriteResult(Snapshot afterReloadSecond)
        {
            int firstPendingDelta = afterFirst.PendingTotal - before.PendingTotal;
            int secondPendingDelta = afterSecond.PendingTotal - afterFirst.PendingTotal;
            int postReloadPendingDelta = afterReloadSecond.PendingTotal - afterReload.PendingTotal;

            bool immediateNoDuplicate =
                secondPendingDelta == 0 &&
                afterSecond.Balance == afterFirst.Balance;

            bool postReloadNoDuplicate =
                postReloadPendingDelta == 0 &&
                afterReloadSecond.Balance == afterReload.Balance;

            bool reloadPreservedPurchasedItems = PurchasedItemsSurvivedReload();

            bool balanceNeverIncreasedDuringBuy =
                afterFirst.Balance <= before.Balance &&
                afterSecond.Balance <= afterFirst.Balance &&
                afterReloadSecond.Balance <= afterReload.Balance;

            bool passed =
                firstPendingDelta >= 0 &&
                immediateNoDuplicate &&
                postReloadNoDuplicate &&
                reloadPreservedPurchasedItems &&
                balanceNeverIncreasedDuringBuy;

            var result = new
            {
                status = passed ? "PASS" : "FAIL",
                generated_at = DateTime.Now.ToString("O"),
                save = "QYZ_QBA_V17_ACCEPTANCE.save",
                before,
                after_first = afterFirst,
                after_second = afterSecond,
                after_reload = afterReload,
                after_reload_second = afterReloadSecond,
                first_purchase_pending_delta = firstPendingDelta,
                second_immediate_pending_delta = secondPendingDelta,
                post_reload_repeat_pending_delta = postReloadPendingDelta,
                no_duplicate_immediate = immediateNoDuplicate,
                no_duplicate_after_reload = postReloadNoDuplicate,
                reload_preserved_purchased_items = reloadPreservedPurchasedItems,
                balance_never_increased_during_buy = balanceNeverIncreasedDuringBuy,
                automatic_sell_commit = false,
                notes = "Sell preview command executed; production adapter intentionally has no SellItems commit."
            };

            Directory.CreateDirectory(ModDir);
            File.WriteAllText(ResultPath, JsonSerializer.Serialize(result, new JsonSerializerOptions { WriteIndented = true }));
            console?.NewMessage(
                passed
                    ? "QYZ QuickBuyAll v1.7 disposable acceptance PASS."
                    : "QYZ QuickBuyAll v1.7 disposable acceptance FAIL.",
                passed ? Color.LightGreen : Color.Orange);
        }

        private bool PurchasedItemsSurvivedReload()
        {
            var ids = new HashSet<string>(
                before.PendingById.Keys
                    .Concat(afterSecond.PendingById.Keys),
                StringComparer.OrdinalIgnoreCase);

            foreach (string id in ids)
            {
                int beforeOnboard = Get(before.OnboardById, id);
                int beforePending = Get(before.PendingById, id);
                int afterSecondPending = Get(afterSecond.PendingById, id);
                int purchasedThisRun = Math.Max(0, afterSecondPending - beforePending);
                if (purchasedThisRun <= 0) { continue; }

                int expectedMinimum = beforeOnboard + beforePending + purchasedThisRun;
                int actualAfterReload =
                    Get(afterReload.OnboardById, id) +
                    Get(afterReload.PendingById, id);

                if (actualAfterReload < expectedMinimum)
                {
                    return false;
                }
            }
            return true;
        }

        private static int Get(SortedDictionary<string, int> counts, string id)
        {
            return counts != null && counts.TryGetValue(id, out int value) ? value : 0;
        }

        private static void WriteFailure(Exception ex)
        {
            try
            {
                Directory.CreateDirectory(ModDir);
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
            public int StoreCount { get; set; }
            public SortedDictionary<string, int> PendingById { get; set; }
            public SortedDictionary<string, int> OnboardById { get; set; }
        }
    }
}
#endif
