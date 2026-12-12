#if QYZ_V18_CLIENT_ACCEPTANCE
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Plugins;
using Microsoft.Xna.Framework;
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

        private static readonly string ModDir = Path.Combine("LocalMods", "QuickBuyAll");
        private static readonly string RequestPath = Path.Combine(ModDir, "acceptance_v18_request.flag");
        private static readonly string ResultPath = Path.Combine(ModDir, "acceptance_v18_client_result.json");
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
                switch (stage)
                {
                    case 0:
                        if (!GameMain.Instance.HasLoaded || GameMain.GameSession != null) { return; }
                        if (capacityDiagnostic) { LoadCapacityDiagnosticSave(); }
                        else { LoadDisposableSave(); }
                        stage = 1; ticks = 0; return;

                    case 1:
                        if (!TrySnapshot(out beforePreview)) { return; }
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
                        SaveUtil.SaveGame(GameMain.GameSession.DataPath);
                        var reloadPath = GameMain.GameSession.DataPath;
                        SaveUtil.LoadGame(reloadPath);
                        stage = 5; ticks = 0; return;

                    case 5:
                        if (ticks < 30 || !TrySnapshot(out afterReload)) { return; }
                        ExecuteConsoleCommand("buyallstation");
                        stage = 6; ticks = 0; return;

                    case 6:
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
                physical_entities = snapshot.OnboardTotal,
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
            var allSubItems = sub.GetItems(alsoFromConnectedSubs: true)
                .Where(item => item?.Prefab != null)
                .ToList();
            int onboardTotal = 0;
            foreach (var item in allSubItems)
            {
                string id = item.Prefab.Identifier.ToString();
                onboardById.TryGetValue(id, out int old);
                onboardById[id] = old + 1;
                onboardTotal++;
            }

            EntityBudgetProfile budget = BuildV18EntityBudgetProfile(
                allSubItems,
                onboardTotal);

            snapshot = new Snapshot
            {
                Balance = campaign.GetBalance(),
                PendingTotal = pendingTotal,
                OnboardTotal = onboardTotal,
                StoreCount = location.Stores.Count,
                BudgetSoft = budget.Soft,
                BudgetWarning = budget.Warning,
                BudgetHard = budget.Hard,
                StructuralBaseline = budget.StructuralBaseline,
                FixedStorageSlots = budget.FixedStorageSlots,
                FixedStorageContainers = budget.FixedStorageContainers,
                PendingById = pendingById,
                OnboardById = onboardById
            };
            return true;
        }

        private void WriteResult(Snapshot afterReloadSecond)
        {
            bool previewNoMutation =
                afterPreview.Balance == beforePreview.Balance &&
                afterPreview.PendingTotal == beforePreview.PendingTotal &&
                afterPreview.OnboardTotal == beforePreview.OnboardTotal;

            int firstPendingDelta = afterFirst.PendingTotal - afterPreview.PendingTotal;
            int secondPendingDelta = afterSecond.PendingTotal - afterFirst.PendingTotal;
            int postReloadPendingDelta = afterReloadSecond.PendingTotal - afterReload.PendingTotal;

            bool immediateNoDuplicate =
                secondPendingDelta == 0 &&
                afterSecond.Balance == afterFirst.Balance;

            HashSet<string> firstPurchaseIds = GetPositivePendingDeltaIds(
                beforePreview,
                afterSecond);
            HashSet<string> postReloadPurchaseIds = GetPositivePendingDeltaIds(
                afterReload,
                afterReloadSecond);
            bool postReloadNoDuplicate =
                !firstPurchaseIds.Overlaps(postReloadPurchaseIds);

            bool reloadPreservedPurchasedItems = PurchasedItemsSurvivedReload();
            bool balanceNeverIncreasedDuringBuy =
                afterFirst.Balance <= afterPreview.Balance &&
                afterSecond.Balance <= afterFirst.Balance &&
                afterReloadSecond.Balance <= afterReload.Balance;

            bool passed =
                previewNoMutation &&
                firstPendingDelta >= 0 &&
                immediateNoDuplicate &&
                postReloadNoDuplicate &&
                reloadPreservedPurchasedItems &&
                balanceNeverIncreasedDuringBuy;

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
                first_purchase_pending_delta = firstPendingDelta,
                second_immediate_pending_delta = secondPendingDelta,
                post_reload_new_shortage_pending_delta = postReloadPendingDelta,
                first_purchase_ids = firstPurchaseIds.OrderBy(x => x).ToArray(),
                post_reload_purchase_ids = postReloadPurchaseIds.OrderBy(x => x).ToArray(),
                no_duplicate_immediate = immediateNoDuplicate,
                no_same_item_repurchase_after_reload = postReloadNoDuplicate,
                reload_preserved_purchased_items = reloadPreservedPurchasedItems,
                balance_never_increased_during_buy = balanceNeverIncreasedDuringBuy,
                automatic_sell_commit = false
            }, new JsonSerializerOptions { WriteIndented = true }));

            consoleService?.NewMessage(
                passed ? "QYZ QuickBuyAll v1.8.1 disposable client acceptance PASS."
                       : "QYZ QuickBuyAll v1.8.1 disposable client acceptance FAIL.",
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

        private bool PurchasedItemsSurvivedReload()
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
                    Get(afterReload.OnboardById, id) +
                    Get(afterReload.PendingById, id);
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
            public int StoreCount { get; set; }
            public int BudgetSoft { get; set; }
            public int BudgetWarning { get; set; }
            public int BudgetHard { get; set; }
            public int StructuralBaseline { get; set; }
            public int FixedStorageSlots { get; set; }
            public int FixedStorageContainers { get; set; }
            public SortedDictionary<string, int> PendingById { get; set; }
            public SortedDictionary<string, int> OnboardById { get; set; }
        }
    }
}
#endif
