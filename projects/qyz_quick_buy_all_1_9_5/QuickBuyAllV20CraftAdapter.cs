using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Items.Components;
using Microsoft.Xna.Framework;
using QYZ.QuickBuyAll.V18;

namespace QuickBuyAllMod
{
    public sealed partial class QuickBuyAllPlugin
    {
        private sealed class V20CraftCandidate
        {
            public Fabricator Fabricator;
            public FabricationRecipe Recipe;
            public Character User;
            public string TargetId;
            public int Current;
            public InventoryBands Bands;
            public List<Item> ChosenIngredients = new List<Item>();
            public double Score;
        }

        private static readonly BindingFlags V20FabricatorFlags =
            BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;

        private static readonly FieldInfo V20RecipesField =
            typeof(Fabricator).GetField("fabricationRecipes", V20FabricatorFlags);
        private static readonly FieldInfo V20AvailableIngredientsField =
            typeof(Fabricator).GetField("availableIngredients", V20FabricatorFlags);
        private static readonly MethodInfo V20RefreshIngredientsMethod =
            typeof(Fabricator).GetMethod("RefreshAvailableIngredients", V20FabricatorFlags);
        private static readonly MethodInfo V20CanFabricateMethod =
            typeof(Fabricator).GetMethod("CanBeFabricated", V20FabricatorFlags);
        private static readonly MethodInfo V20SortIngredientsMethod =
            typeof(Fabricator).GetMethod(
                "SortIngredients",
                V20FabricatorFlags,
                binder: null,
                types: new[] { typeof(IEnumerable<Item>) },
                modifiers: null);
        private static readonly MethodInfo V20StartFabricatingMethod =
            typeof(Fabricator).GetMethod("StartFabricating", V20FabricatorFlags);

        private bool V20CraftReflectionReady =>
            V20RecipesField != null &&
            V20AvailableIngredientsField != null &&
            V20RefreshIngredientsMethod != null &&
            V20CanFabricateMethod != null &&
            V20SortIngredientsMethod != null &&
            V20StartFabricatingMethod != null;

        private Character GetV20CraftUser()
        {
            Character controlled = Character.Controlled;
            if (controlled != null && !controlled.IsDead) { return controlled; }
            return GetV192CrewCharacters().FirstOrDefault();

        }

        private InventoryBands GetV20Bands(ItemPrefab prefab)
        {
            if (prefab == null)
            {
                return new InventoryBands { AutoBuyDisabled = true };
            }

            string id = NormalizeId(prefab.Identifier.ToString());
            LearningRecord learning = GetLearning(id);
            int baseTarget = GetBaseTarget(prefab);
            int adaptiveTarget = ComputeAdaptiveTarget(prefab, learning);
            bool durable = IsV17DurablePrefab(prefab);

            return InventoryBands.Compute(new BandInput
            {
                BaseTarget = baseTarget,
                ExistingTarget = adaptiveTarget,
                ManualTarget = learning?.ManualTarget ?? -1,
                EmaUse = Math.Max(0.0, learning?.EmaUse ?? 0.0),
                PeakUse = Math.Max(0.0, learning?.PeakUse ?? 0.0),
                DurableCoverage = durable ? baseTarget : 0,
                DurableSpare = durable ? Math.Max(0, adaptiveTarget - baseTarget) : 0,
                DurableLossEma = 0.0,
                Durable = durable
            });
        }

        private bool TryGetV20ExactIngredients(
            Fabricator fabricator,
            FabricationRecipe recipe,
            out List<Item> chosen)
        {
            chosen = new List<Item>();
            if (fabricator == null || recipe == null || !V20CraftReflectionReady) { return false; }

            V20RefreshIngredientsMethod.Invoke(fabricator, null);
            object available = V20AvailableIngredientsField.GetValue(fabricator);
            Character user = GetV20CraftUser();
            bool canFabricate = (bool)(V20CanFabricateMethod.Invoke(
                fabricator,
                new[] { recipe, available, user }) ?? false);
            if (!canFabricate) { return false; }

            if (available is not IReadOnlyDictionary<Identifier, List<Item>> availableById)
            {
                return false;
            }

            var suitable = new List<Item>();
            foreach (FabricationRecipe.RequiredItem required in recipe.RequiredItems)
            {
                foreach (ItemPrefab requiredPrefab in required.ItemPrefabs)
                {
                    if (requiredPrefab == null ||
                        !availableById.TryGetValue(requiredPrefab.Identifier, out List<Item> availableItems))
                    {
                        continue;
                    }

                    suitable.AddRange(
                        availableItems.Where(item =>
                            item?.Prefab != null &&
                            required.IsConditionSuitable(item.ConditionPercentage)));
                }
            }

            var sorted = (V20SortIngredientsMethod.Invoke(
                    fabricator,
                    new object[] { suitable }) as IEnumerable<Item>)
                ?.Where(i => i?.Prefab != null)
                .ToList() ?? new List<Item>();

            var selected = new HashSet<Item>();
            foreach (FabricationRecipe.RequiredItem required in recipe.RequiredItems)
            {
                for (int n = 0; n < required.Amount; n++)
                {
                    Item match = sorted.FirstOrDefault(i =>
                        !selected.Contains(i) &&
                        required.MatchesItem(i));
                    if (match == null) { return false; }
                    selected.Add(match);
                    chosen.Add(match);
                }
            }

            return chosen.Count == recipe.RequiredItems.Sum(r => Math.Max(0, r.Amount));
        }

        private bool AreV20IngredientsReserveSafe(
            List<Item> chosen,
            Dictionary<string, int> onboard,
            Dictionary<string, int> pending,
            out string reason)
        {
            reason = "";
            if (chosen == null || chosen.Count == 0)
            {
                reason = "no exact ingredient selection";
                return false;
            }

            var consumption = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            foreach (Item item in chosen)
            {
                if (item?.Prefab == null)
                {
                    reason = "missing ingredient prefab";
                    return false;
                }
                if (IsV17ProtectedItem(item))
                {
                    reason = "protected ingredient";
                    return false;
                }
                if (IsV17DurablePrefab(item.Prefab))
                {
                    reason = "durable ingredient consumption is disabled";
                    return false;
                }

                string id = NormalizeId(item.Prefab.Identifier.ToString());
                LearningRecord learning = GetLearning(id);
                if ((learning?.ManualTarget ?? -1) == 0)
                {
                    reason = "manual-target-0 ingredient";
                    return false;
                }
                Increment(consumption, id, 1);
            }

            foreach (var kv in consumption)
            {
                ItemPrefab prefab = chosen.First(i =>
                    string.Equals(
                        NormalizeId(i.Prefab.Identifier.ToString()),
                        kv.Key,
                        StringComparison.OrdinalIgnoreCase)).Prefab;

                InventoryBands bands = GetV20Bands(prefab);
                int current = GetCount(onboard, kv.Key) + GetCount(pending, kv.Key);
                if (current - kv.Value < bands.Min)
                {
                    reason = kv.Key + " would fall below MIN";
                    return false;
                }
            }

            return true;
        }

        private V20CraftCandidate BuildV20CraftCandidate(out string rejectionSummary)
        {
            rejectionSummary = "";
            if (!GameMain.IsSingleplayer)
            {
                rejectionSummary = "single-player only";
                return null;
            }
            if (!V20CraftReflectionReady)
            {
                rejectionSummary = "fabricator reflection binding mismatch";
                return null;
            }

            CampaignMode campaign = GameMain.GameSession?.Campaign;
            Submarine mainSub = Submarine.MainSub;
            Character user = GetV20CraftUser();
            if (campaign == null || mainSub == null || user == null)
            {
                rejectionSummary = "campaign/submarine/crew not ready";
                return null;
            }

            Dictionary<string, int> onboard = GetCurrentSubCounts(
                out int totalItems,
                out int managedItems,
                out IOStorageVirtualStockSnapshot virtualStock);
            if (VirtualStockPlanningPolicy.ShouldDeferAutoMutation(
                    virtualStock.Detected,
                    virtualStock.Complete))
            {
                rejectionSummary = "IO Storage virtual-stock snapshot is incomplete";
                return null;
            }
            Dictionary<string, int> pending = campaign.CargoManager != null &&
                                              campaign.Map?.CurrentLocation != null
                ? GetPendingCounts(
                    campaign.Map.CurrentLocation,
                    campaign.CargoManager,
                    out int pendingCount)
                : new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

            List<Item> allSubItems = mainSub.GetItems(alsoFromConnectedSubs: true)
                .Where(i => i?.Prefab != null)
                .ToList();
            EntityBudgetProfile entityBudget = BuildV18EntityBudgetProfile(allSubItems, totalItems);
            if (totalItems >= entityBudget.Warning)
            {
                rejectionSummary = "entity pressure is WARNING/HARD; craft executor stays closed";
                return null;
            }

            var fabricators = allSubItems
                .Select(i => i.GetComponent<Fabricator>())
                .Where(f => f != null && !f.IsActive)
                .Distinct()
                .ToList();

            V20CraftCandidate best = null;
            foreach (Fabricator fabricator in fabricators)
            {
                if (V20RecipesField.GetValue(fabricator) is not IReadOnlyDictionary<uint, FabricationRecipe> recipes)
                {
                    continue;
                }

                foreach (FabricationRecipe recipe in recipes.Values)
                {
                    ItemPrefab target = recipe?.TargetItem;
                    if (target == null || IsV17DurablePrefab(target)) { continue; }
                    if (recipe.RequiredMoney > 0) { continue; }

                    string targetId = NormalizeId(target.Identifier.ToString());
                    InventoryBands bands = GetV20Bands(target);
                    if (bands.AutoBuyDisabled) { continue; }

                    int current = GetCount(onboard, targetId) + GetCount(pending, targetId);
                    int outputAmount = Math.Max(1, recipe.Amount);
                    if (current >= bands.Min || current + outputAmount > bands.Max) { continue; }

                    if (!TryGetV20ExactIngredients(fabricator, recipe, out List<Item> ingredients))
                    {
                        continue;
                    }
                    if (!AreV20IngredientsReserveSafe(
                        ingredients,
                        onboard,
                        pending,
                        out string ingredientReason))
                    {
                        rejectionSummary = ingredientReason;
                        continue;
                    }

                    double shortageRatio =
                        (bands.Target - current) / (double)Math.Max(1, bands.Target);
                    double score = GetCriticality(target) * 10.0 + shortageRatio * 8.0;

                    var candidate = new V20CraftCandidate
                    {
                        Fabricator = fabricator,
                        Recipe = recipe,
                        User = user,
                        TargetId = targetId,
                        Current = current,
                        Bands = bands,
                        ChosenIngredients = ingredients,
                        Score = score
                    };

                    if (best == null ||
                        candidate.Score > best.Score ||
                        (Math.Abs(candidate.Score - best.Score) < 0.0001 &&
                         string.CompareOrdinal(candidate.TargetId, best.TargetId) < 0))
                    {
                        best = candidate;
                    }
                }
            }

            if (best == null && string.IsNullOrWhiteSpace(rejectionSummary))
            {
                rejectionSummary = "no below-MIN craftable consumable has reserve-safe exact ingredients";
            }
            return best;
        }

        private void ShowV20CraftPreview()
        {
            SmartState stateSnapshot = null;
            try
            {
                stateSnapshot = CloneState(state);
                V20CraftCandidate candidate = BuildV20CraftCandidate(out string reason);
                if (candidate == null)
                {
                    consoleService?.NewMessage(
                        "Safe craft preview: HOLD — " + reason,
                        Color.LightGray);
                    return;
                }

                consoleService?.NewMessage(
                    $"Safe craft preview: {candidate.TargetId} x{Math.Max(1, candidate.Recipe.Amount)}; " +
                    $"stock {candidate.Current}/{candidate.Bands.Min}/{candidate.Bands.Target}/{candidate.Bands.Max}; " +
                    $"exact ingredients {candidate.ChosenIngredients.Count}.",
                    Color.LightBlue);
            }
            catch (Exception ex)
            {
                consoleService?.AddWarning("Safe craft preview failed closed: " + ex.Message);
            }
            finally
            {
                RestoreV20StateSnapshot(stateSnapshot);
            }
        }

        private bool ExecuteV20SafeCraft(out string targetId, out int expectedOutput)
        {
            targetId = "";
            expectedOutput = 0;
            SmartState stateSnapshot = null;

            try
            {
                stateSnapshot = CloneState(state);
                V20CraftCandidate candidate = BuildV20CraftCandidate(out string reason);
                if (candidate == null)
                {
                    consoleService?.NewMessage(
                        "Safe craft: HOLD — " + reason,
                        Color.LightGray);
                    return false;
                }

                // Re-read exact ingredients immediately before starting. StartFabricating
                // then moves those native-selected ingredients into the locked input inventory.
                if (!TryGetV20ExactIngredients(
                    candidate.Fabricator,
                    candidate.Recipe,
                    out List<Item> liveIngredients))
                {
                    consoleService?.AddWarning("Safe craft aborted: ingredients changed before commit.");
                    return false;
                }

                Dictionary<string, int> onboard = GetCurrentSubCounts(
                    out int totalItems,
                    out int managedItems,
                    out IOStorageVirtualStockSnapshot virtualStock);
                if (VirtualStockPlanningPolicy.ShouldDeferAutoMutation(
                        virtualStock.Detected,
                        virtualStock.Complete))
                {
                    consoleService?.AddWarning(
                        "Safe craft aborted: IO Storage virtual-stock snapshot became incomplete.");
                    return false;
                }
                CampaignMode campaign = GameMain.GameSession?.Campaign;
                Dictionary<string, int> pending = campaign?.CargoManager != null &&
                                                  campaign.Map?.CurrentLocation != null
                    ? GetPendingCounts(
                        campaign.Map.CurrentLocation,
                        campaign.CargoManager,
                        out int pendingCount)
                    : new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

                if (!AreV20IngredientsReserveSafe(
                    liveIngredients,
                    onboard,
                    pending,
                    out string reserveReason))
                {
                    consoleService?.AddWarning(
                        "Safe craft aborted: " + reserveReason + ".");
                    return false;
                }

                candidate.Fabricator.AmountToFabricate = 1;
                V20StartFabricatingMethod.Invoke(
                    candidate.Fabricator,
                    new object[] { candidate.Recipe, candidate.User, false });

                if (!candidate.Fabricator.IsActive)
                {
                    consoleService?.AddWarning(
                        "Safe craft failed closed: fabricator did not enter active state.");
                    return false;
                }

                targetId = candidate.TargetId;
                expectedOutput = Math.Max(1, candidate.Recipe.Amount);
                consoleService?.NewMessage(
                    $"Safe craft started: {targetId} x{expectedOutput}; " +
                    $"{liveIngredients.Count} exact ingredients locked in fabricator input.",
                    Color.LightGreen);
                return true;
            }
            catch (TargetInvocationException ex)
            {
                consoleService?.AddWarning(
                    "Safe craft reflection call failed closed: " +
                    (ex.InnerException?.Message ?? ex.Message));
                return false;
            }
            catch (Exception ex)
            {
                consoleService?.AddWarning("Safe craft failed closed: " + ex.Message);
                return false;
            }
            finally
            {
                RestoreV20StateSnapshot(stateSnapshot);
            }
        }

        private void RestoreV20StateSnapshot(SmartState snapshot)
        {
            if (snapshot != null) { state = snapshot; }
        }

        private void ExecuteV20SafeCraftCommand()
        {
            ExecuteV20SafeCraft(out _, out _);
        }
    }
}

