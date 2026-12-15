using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Plugins;
using QYZ.QuickBuyAll.V16;
using QuickBuyAllMod;

[assembly: AssemblyTitle("QYZ Quick Buy All Server Probe")]
[assembly: AssemblyVersion("1.9.6.3")]
[assembly: AssemblyFileVersion("1.9.6.3")]
[assembly: AssemblyCompany("OpenAI")]
[assembly: AssemblyMetadata("Authors", "OpenAI")]
[assembly: AssemblyMetadata("GameVersion", "1.15.38.1")]

namespace QYZ.QuickBuyAll.ServerProbe
{
    public sealed class ServerProbePlugin : IBarotraumaPlugin
    {
        private const string ResultPath = "LocalMods/QYZ_QBA_ServerProbe/qba_server_probe_result.json";
        private ISimpleHookService hooks;
        private float delayedProbeElapsed;
        private bool contentLoaded;
        private bool probeCompleted;
        private int initialPrefabCount;

        public void Init()
        {
            hooks = PluginServiceProvider.GetService<ISimpleHookService>();
            hooks.RegisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate);
        }

        public void OnContentLoaded()
        {
            initialPrefabCount = ItemPrefab.Prefabs.Count(p => p != null);
            delayedProbeElapsed = 0f;
            contentLoaded = true;
        }

        private void OnPreUpdate(float deltaTime)
        {
            if (!contentLoaded || probeCompleted) { return; }
            delayedProbeElapsed += Math.Max(0f, deltaTime);
            if (delayedProbeElapsed < 5.0f) { return; }

            probeCompleted = true;
            ExecuteProbe();
        }

        private static string Signature(TradeItemClassification c)
        {
            string caps = string.Join(",", (c.CapabilityTags ?? new HashSet<string>())
                .OrderBy(x => x, StringComparer.Ordinal));
            return string.Join("|", new[]
            {
                c.Disposition.ToString(),
                c.SupplyKind.ToString(),
                c.DurableFamily ?? "",
                c.BaseTarget.ToString(),
                c.Criticality.ToString("R", System.Globalization.CultureInfo.InvariantCulture),
                c.Confidence.ToString("R", System.Globalization.CultureInfo.InvariantCulture),
                c.Reason ?? "",
                c.AmmoFamily ?? "",
                c.AdaptiveConsumptionLearningEnabled ? "1" : "0",
                c.AutoBuyEnabled ? "1" : "0",
                c.AutoSellCandidate ? "1" : "0",
                caps
            });
        }

        private void ExecuteProbe()
        {
            int total = 0, adaptive = 0, durable = 0, surplus = 0, hold = 0;
            int utility = 0, utilityLearnable = 0;
            int nonUtilityAdaptive = 0, nonUtilityNotLearnable = 0, unaccounted = 0;
            int protectedAutoBuy = 0, protectedAutoSell = 0, surplusAutoBuy = 0;
            int durableNonZeroBaseTarget = 0, utilityNonZeroBaseTarget = 0;
            int blueprintCount = 0, blueprintViolations = 0, hiddenDangerousViolations = 0;
            int steelVariants = 0, steelViolations = 0;
            int classifyExceptions = 0, determinismDrift = 0;
            int utilityWitnesses = 0, materialWitnesses = 0, ammoWitnesses = 0, medicalWitnesses = 0;

            var badUtility = new List<string>();
            var badAdaptive = new List<string>();
            var badSemantic = new List<string>();
            var exceptions = new List<string>();
            var adaptiveIds = new List<string>();
            var durableIds = new List<string>();
            var surplusIds = new List<string>();
            var holdIds = new List<string>();
            var classificationReasons = new SortedDictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            var buyableIds = new List<string>();
            var recipeBackedIds = new List<string>();
            var focusDiagnostics = new List<object>();
            var prefabs = ItemPrefab.Prefabs.Where(p => p != null).ToList();
            var firstSignatures = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            var actualUtilitySignals = new List<StockSignal>();
            var actualBuyableUtilitySignals = new List<StockSignal>();

            bool pomegrenadeMedicalPass = false;
            bool methDiscontinuityPass = false;
            bool methLegacySanitizePass = false;
            bool publicAmmoReservePlannerPass = false;
            bool fullAmmoEquivalentPass = false;
            bool partialAmmoEquivalentPass = false;
            bool spentAmmoExcludedPass = false;
            bool deconstructionAmmoExcludedPass = false;
            bool criticalConditionEquivalentPass = false;
            var scenarioDiagnostics = new List<string>();

            Stopwatch firstPass = Stopwatch.StartNew();
            foreach (ItemPrefab prefab in prefabs)
            {
                total++;
                string id = prefab.Identifier.ToString();
                try
                {
                    TradeItemClassification c = TradeItemClassifier.Classify(prefab);
                    TradeItemDescriptor d = TradeItemDescriptor.FromPrefab(prefab);
                    firstSignatures[id] = Signature(c);
                    if (d?.CanBeBoughtSomewhere == true) { buyableIds.Add(id); }
                    if (d?.RecipeBacked == true) { recipeBackedIds.Add(id); }
                    if (string.Equals(id, "op_sepsandbag", StringComparison.OrdinalIgnoreCase))
                    {
                        focusDiagnostics.Add(new
                        {
                            id,
                            search_text = d?.SearchText ?? "",
                            tags = (d?.Tags ?? new HashSet<string>()).OrderBy(x => x, StringComparer.OrdinalIgnoreCase).ToArray(),
                            components = (d?.ComponentNames ?? new HashSet<string>()).OrderBy(x => x, StringComparer.OrdinalIgnoreCase).ToArray(),
                            max_stack = d?.MaxStackSize ?? 0,
                            recipe_backed = d?.RecipeBacked ?? false,
                            is_modded = d?.IsModded ?? false,
                            hide_in_menus = d?.HideInMenus ?? false,
                            dangerous = d?.IsDangerous ?? false,
                            can_be_bought = d?.CanBeBoughtSomewhere ?? false,
                            disposition = c.Disposition.ToString(),
                            supply_kind = c.SupplyKind.ToString(),
                            reason = c.Reason ?? "",
                            base_target = c.BaseTarget,
                            learning_enabled = c.AdaptiveConsumptionLearningEnabled
                        });
                    }
                    if (!c.Accounted) { unaccounted++; }

                    classificationReasons[id] = c.Disposition + "|" + c.SupplyKind + "|" + c.Reason +
                        "|buyable=" + (d?.CanBeBoughtSomewhere == true ? "1" : "0") +
                        "|stack=" + (d?.MaxStackSize ?? 0) +
                        "|recipe=" + (d?.RecipeBacked == true ? "1" : "0");
                    switch (c.Disposition)
                    {
                        case TradeDisposition.AdaptiveConsumable:
                            adaptive++; adaptiveIds.Add(id); break;
                        case TradeDisposition.DurablePortfolio:
                            durable++; durableIds.Add(id); break;
                        case TradeDisposition.SurplusCommodity:
                            surplus++; surplusIds.Add(id); break;
                        case TradeDisposition.ProtectedHold:
                            hold++; holdIds.Add(id); break;
                    }

                    if (c.Disposition == TradeDisposition.ProtectedHold)
                    {
                        if (c.AutoBuyEnabled) { protectedAutoBuy++; badSemantic.Add(id + ":hold-autobuy"); }
                        if (c.AutoSellCandidate) { protectedAutoSell++; badSemantic.Add(id + ":hold-autosell"); }
                    }
                    if (c.Disposition == TradeDisposition.SurplusCommodity && c.AutoBuyEnabled)
                    {
                        surplusAutoBuy++;
                        badSemantic.Add(id + ":surplus-autobuy");
                    }
                    if (c.Disposition == TradeDisposition.DurablePortfolio && c.BaseTarget != 0)
                    {
                        durableNonZeroBaseTarget++;
                        badSemantic.Add(id + ":durable-base-target=" + c.BaseTarget);
                    }
                    if (c.Disposition == TradeDisposition.AdaptiveConsumable &&
                        c.SupplyKind == SupplyKind.Utility &&
                        c.BaseTarget != 0)
                    {
                        utilityNonZeroBaseTarget++;
                        badSemantic.Add(id + ":utility-base-target=" + c.BaseTarget);
                    }

                    bool looksBlueprint =
                        (d?.SearchText?.IndexOf("blueprint", StringComparison.OrdinalIgnoreCase) ?? -1) >= 0 ||
                        (d?.ComponentNames?.Contains("blueprint") ?? false);
                    bool realRecipeUnlock =
                        d?.UnlockRecipeIds != null &&
                        d.UnlockRecipeIds.Count > 0;

                    if (looksBlueprint || realRecipeUnlock) { blueprintCount++; }

                    if (realRecipeUnlock)
                    {
                        // A real permanent recipe unlock is intentionally a durable
                        // capability item: it may be acquired while a recipe is locked,
                        // but must never become ordinary stock or an auto-sell candidate.
                        bool unlockSemanticOk =
                            c.Disposition == TradeDisposition.DurablePortfolio &&
                            c.SupplyKind == SupplyKind.Tool &&
                            string.Equals(c.DurableFamily, "recipe_unlock", StringComparison.Ordinal) &&
                            c.BaseTarget == 0 &&
                            c.AutoBuyEnabled &&
                            !c.AutoSellCandidate &&
                            c.CapabilityTags.Contains("recipe_unlock");

                        if (!unlockSemanticOk)
                        {
                            blueprintViolations++;
                            badSemantic.Add(id + ":recipe-unlock-semantic");
                        }
                    }
                    else if (looksBlueprint && c.Disposition != TradeDisposition.ProtectedHold)
                    {
                        // A blueprint-looking item with no actual unlock behavior has
                        // no proven logistics value. Fail closed.
                        blueprintViolations++;
                        badSemantic.Add(id + ":raw-blueprint-not-hold");
                    }

                    if (d != null && d.HideInMenus && d.IsDangerous &&
                        !d.CanBeBoughtSomewhere &&
                        c.Disposition != TradeDisposition.ProtectedHold)
                    {
                        hiddenDangerousViolations++;
                        badSemantic.Add(id + ":hidden-dangerous-internal-not-hold");
                    }

                    if (c.Disposition == TradeDisposition.AdaptiveConsumable)
                    {
                        if (c.SupplyKind == SupplyKind.Utility)
                        {
                            utility++;
                            utilityWitnesses++;
                            var runtimeUtilitySignal = new StockSignal
                            {
                                ItemId = id,
                                Kind = SupplyKind.Utility,
                                Behavior = StockBehavior.Consumable,
                                Owned = 0,
                                InCart = 0,
                                ExistingTarget = 0,
                                Available = 100,
                                UnitPrice = 1,
                                RegularPrice = 1,
                                DemandFamily = "utility:" + id,
                                FamilyOwned = 0,
                                FamilyTarget = 0,
                                DemandPriorityBonus = -30.0,
                                IsNovelType = false,
                                IsManualTarget = false
                            };
                            actualUtilitySignals.Add(runtimeUtilitySignal);
                            if (d?.CanBeBoughtSomewhere == true)
                            {
                                actualBuyableUtilitySignals.Add(runtimeUtilitySignal);
                            }
                            if (c.AdaptiveConsumptionLearningEnabled)
                            {
                                utilityLearnable++;
                                badUtility.Add(id);
                            }
                        }
                        else
                        {
                            nonUtilityAdaptive++;
                            if (!c.AdaptiveConsumptionLearningEnabled)
                            {
                                nonUtilityNotLearnable++;
                                badAdaptive.Add(id);
                            }
                            if (c.SupplyKind == SupplyKind.Material) { materialWitnesses++; }
                            if (c.SupplyKind == SupplyKind.Ammo) { ammoWitnesses++; }
                            if (c.SupplyKind == SupplyKind.Medical) { medicalWitnesses++; }
                        }
                    }

                    if (string.Equals(id, "steel", StringComparison.OrdinalIgnoreCase))
                    {
                        steelVariants++;
                        bool steelOk =
                            c.Disposition == TradeDisposition.AdaptiveConsumable &&
                            c.SupplyKind == SupplyKind.Material &&
                            c.BaseTarget == 32 &&
                            c.AdaptiveConsumptionLearningEnabled &&
                            c.AutoBuyEnabled &&
                            !c.AutoSellCandidate;
                        if (!steelOk)
                        {
                            steelViolations++;
                            badSemantic.Add(id + ":steel-runtime-policy");
                        }
                    }
                }
                catch (Exception ex)
                {
                    classifyExceptions++;
                    exceptions.Add(id + ":" + ex.GetType().Name + ":" + ex.Message);
                }
            }
            firstPass.Stop();

            // 1.9.6.2 live-incident regressions, executed against the real
            // DedicatedServer prefab registry and the exact production policies.
            try
            {
                ItemPrefab pome = prefabs.FirstOrDefault(p =>
                    string.Equals(p.Identifier.ToString(), "pomegrenadeextract", StringComparison.OrdinalIgnoreCase));
                if (pome != null)
                {
                    TradeItemClassification c = TradeItemClassifier.Classify(pome);
                    pomegrenadeMedicalPass =
                        c.Disposition == TradeDisposition.AdaptiveConsumable &&
                        c.SupplyKind == SupplyKind.Medical;
                    scenarioDiagnostics.Add(
                        "pomegrenadeextract=" + c.Disposition + "/" + c.SupplyKind + "/" + c.Reason);
                }
                else
                {
                    scenarioDiagnostics.Add("pomegrenadeextract=missing");
                }

                ItemPrefab meth = prefabs.FirstOrDefault(p =>
                    string.Equals(p.Identifier.ToString(), "meth", StringComparison.OrdinalIgnoreCase));
                if (meth != null)
                {
                    TradeItemClassification methClass = TradeItemClassifier.Classify(meth);
                    ConsumptionObservationDecision cliff = ConsumptionObservationPolicy.Evaluate(
                        methClass,
                        previousCount: 106,
                        currentCount: 10,
                        crewCount: 10);
                    methDiscontinuityPass =
                        cliff.Quarantined &&
                        cliff.AcceptedUse == 0 &&
                        cliff.RawDrop == 96;

                    LearningSanitizeResult clean = AdaptiveLearningStatePolicy.Evaluate(
                        methClass,
                        manualTarget: -1,
                        maxManualTarget: 2500,
                        learnedTarget: 201,
                        emaUse: 39.744,
                        peakUse: 86.4,
                        depletionScore: 0.85,
                        totalObservedUse: 96,
                        observations: 34,
                        lastEffectiveCount: 10);
                    methLegacySanitizePass =
                        clean.Applies &&
                        clean.Changed &&
                        clean.EmaUse == 0 &&
                        clean.PeakUse == 0 &&
                        clean.TotalObservedUse == 0 &&
                        clean.Observations == 0 &&
                        clean.LastEffectiveCount == -1;

                    scenarioDiagnostics.Add(
                        "meth_cliff=raw:" + cliff.RawDrop +
                        ",limit:" + cliff.CredibleLimit +
                        ",quarantined:" + cliff.Quarantined +
                        "; sanitize_target:" + clean.LearnedTarget);
                }
                else
                {
                    scenarioDiagnostics.Add("meth=missing");
                }

                PurchasePlan ammoPlan = SmartBuyPolicy.BuildPlan(
                    new SmartBuyContext
                    {
                        Profile = SupplyProfile.Standard,
                        Balance = 100000,
                        CrewCount = 10,
                        ManagedOwnedTotal = 100,
                        AllowNewNovelTypes = false
                    },
                    new[]
                    {
                        new StockSignal
                        {
                            ItemId = "revolverround",
                            Kind = SupplyKind.Ammo,
                            Behavior = StockBehavior.Consumable,
                            Owned = 30,
                            InCart = 0,
                            ExistingTarget = 16,
                            Available = 13,
                            UnitPrice = 100,
                            RegularPrice = 100,
                            EquipmentCompatible = true,
                            DemandFamily = "ammoequip:weapon:revolver",
                            FamilyOwned = 0,
                            FamilyTarget = 12,
                            IsNovelType = true
                        }
                    });
                publicAmmoReservePlannerPass =
                    ammoPlan.Lines.Count == 1 &&
                    string.Equals(ammoPlan.Lines[0].ItemId, "revolverround", StringComparison.OrdinalIgnoreCase) &&
                    ammoPlan.Lines[0].Quantity == 12;
                scenarioDiagnostics.Add(
                    "public_ammo_plan=" +
                    (ammoPlan.Lines.Count == 0
                        ? "none"
                        : ammoPlan.Lines[0].ItemId + "x" + ammoPlan.Lines[0].Quantity));

                ItemPrefab reserveAmmoPrefab = prefabs.FirstOrDefault(p =>
                    string.Equals(p.Identifier.ToString(), "revolverround", StringComparison.OrdinalIgnoreCase));
                if (reserveAmmoPrefab != null)
                {
                    var probeItems = new List<Item>();
                    try
                    {
                        Item full = CreateProbeItem(reserveAmmoPrefab); probeItems.Add(full);
                        Item half = CreateProbeItem(reserveAmmoPrefab); probeItems.Add(half);
                        Item onePercent = CreateProbeItem(reserveAmmoPrefab); probeItems.Add(onePercent);
                        Item spent = CreateProbeItem(reserveAmmoPrefab); probeItems.Add(spent);
                        Item marked = CreateProbeItem(reserveAmmoPrefab); probeItems.Add(marked);

                        bool setFull = TrySetConditionPercentage(full, 100.0);
                        bool setHalf = TrySetConditionPercentage(half, 50.0);
                        bool setOne = TrySetConditionPercentage(onePercent, 1.0);
                        bool setSpent = TrySetConditionPercentage(spent, 0.0);
                        bool setMarkedCondition = TrySetConditionPercentage(marked, 100.0);
                        bool setMarked = TrySetMarkedForDeconstruction(marked, true);

                        double fullEq = AmmoReservePolicy.GetPublicSpareEquivalent(full);
                        double halfEq = AmmoReservePolicy.GetPublicSpareEquivalent(half);
                        double oneEq = AmmoReservePolicy.GetPublicSpareEquivalent(onePercent);
                        double spentEq = AmmoReservePolicy.GetPublicSpareEquivalent(spent);
                        double markedEq = AmmoReservePolicy.GetPublicSpareEquivalent(marked);

                        fullAmmoEquivalentPass =
                            setFull && Math.Abs(fullEq - 1.0) < 0.02;
                        partialAmmoEquivalentPass =
                            setHalf && setOne &&
                            Math.Abs(halfEq - 0.50) < 0.03 &&
                            Math.Abs(oneEq - 0.01) < 0.02;
                        spentAmmoExcludedPass =
                            setSpent &&
                            spentEq <= 0.0001 &&
                            !AmmoReservePolicy.IsPublicSpareAmmoItem(spent);
                        deconstructionAmmoExcludedPass =
                            setMarkedCondition && setMarked &&
                            markedEq <= 0.0001 &&
                            !AmmoReservePolicy.IsPublicSpareAmmoItem(marked);

                        scenarioDiagnostics.Add(
                            "ammo_condition_equivalents=" +
                            "full:" + fullEq.ToString("0.000") +
                            ",half:" + halfEq.ToString("0.000") +
                            ",onepct:" + oneEq.ToString("0.000") +
                            ",spent:" + spentEq.ToString("0.000") +
                            ",marked:" + markedEq.ToString("0.000") +
                            "; setters=" + setFull + "/" + setHalf + "/" + setOne + "/" + setSpent + "/" + setMarked);
                    }
                    finally
                    {
                        foreach (Item item in probeItems)
                        {
                            try { item?.Remove(); } catch { }
                        }
                    }
                }
                else
                {
                    scenarioDiagnostics.Add("revolverround=missing-for-condition-probe");
                }

                ItemPrefab fuelRodPrefab = prefabs.FirstOrDefault(p =>
                    string.Equals(p.Identifier.ToString(), "fuelrod", StringComparison.OrdinalIgnoreCase));
                if (fuelRodPrefab != null)
                {
                    var criticalItems = new List<Item>();
                    try
                    {
                        Item fullFuel = CreateProbeItem(fuelRodPrefab); criticalItems.Add(fullFuel);
                        Item halfFuel = CreateProbeItem(fuelRodPrefab); criticalItems.Add(halfFuel);
                        Item spentFuel = CreateProbeItem(fuelRodPrefab); criticalItems.Add(spentFuel);
                        Item markedFuel = CreateProbeItem(fuelRodPrefab); criticalItems.Add(markedFuel);

                        bool fullSet = TrySetConditionPercentage(fullFuel, 100.0);
                        bool halfSet = TrySetConditionPercentage(halfFuel, 50.0);
                        bool spentSet = TrySetConditionPercentage(spentFuel, 0.0);
                        bool markedCondSet = TrySetConditionPercentage(markedFuel, 100.0);
                        bool markedSet = TrySetMarkedForDeconstruction(markedFuel, true);

                        double fullEq = AmmoReservePolicy.GetConditionBasedCriticalEquivalent(fullFuel);
                        double halfEq = AmmoReservePolicy.GetConditionBasedCriticalEquivalent(halfFuel);
                        double spentEq = AmmoReservePolicy.GetConditionBasedCriticalEquivalent(spentFuel);
                        double markedEq = AmmoReservePolicy.GetConditionBasedCriticalEquivalent(markedFuel);

                        criticalConditionEquivalentPass =
                            fullSet && halfSet && spentSet && markedCondSet && markedSet &&
                            Math.Abs(fullEq - 1.0) < 0.02 &&
                            Math.Abs(halfEq - 0.50) < 0.03 &&
                            spentEq <= 0.0001 &&
                            markedEq <= 0.0001;

                        scenarioDiagnostics.Add(
                            "critical_condition_equivalents=" +
                            "fuelrod_full:" + fullEq.ToString("0.000") +
                            ",half:" + halfEq.ToString("0.000") +
                            ",spent:" + spentEq.ToString("0.000") +
                            ",marked:" + markedEq.ToString("0.000"));
                    }
                    finally
                    {
                        foreach (Item item in criticalItems)
                        {
                            try
                            {
                                TrySetMarkedForDeconstruction(item, false);
                                item?.Remove();
                            }
                            catch { }
                        }
                    }
                }
                else
                {
                    scenarioDiagnostics.Add("fuelrod=missing-for-condition-probe");
                }
            }
            catch (Exception scenarioEx)
            {
                scenarioDiagnostics.Add(
                    "scenario_exception=" + scenarioEx.GetType().Name + ":" + scenarioEx.Message);
            }

            // Reclassify the entire runtime registry repeatedly. This catches mutable
            // classifier state, order dependence and pathological performance regressions.
            const int repeatPasses = 40;
            Stopwatch repeated = Stopwatch.StartNew();
            for (int passNo = 0; passNo < repeatPasses; passNo++)
            {
                foreach (ItemPrefab prefab in prefabs)
                {
                    string id = prefab.Identifier.ToString();
                    try
                    {
                        string current = Signature(TradeItemClassifier.Classify(prefab));
                        if (!firstSignatures.TryGetValue(id, out string first) ||
                            !string.Equals(first, current, StringComparison.Ordinal))
                        {
                            determinismDrift++;
                            if (badSemantic.Count < 100) { badSemantic.Add(id + ":determinism-drift"); }
                        }
                    }
                    catch (Exception ex)
                    {
                        classifyExceptions++;
                        if (exceptions.Count < 100)
                        {
                            exceptions.Add(id + ":repeat:" + ex.GetType().Name + ":" + ex.Message);
                        }
                    }
                }
            }
            repeated.Stop();

            var utilityPolicyContext = new SmartBuyContext
            {
                Profile = SupplyProfile.Standard,
                Balance = 1000000,
                CrewCount = 12,
                ShipScale = 2.0,
                ManagedOwnedTotal = 0,
                DelegateDurableExecutionToTradePolicy = true,
                AllowNewNovelTypes = true,
                CashReserveOverride = 0
            };
            List<StockSignal> orderedUtilitySignals = actualBuyableUtilitySignals
                .OrderBy(x => x.ItemId, StringComparer.Ordinal)
                .ToList();
            PurchasePlan runtimeUtilityAutoPlan =
                SmartBuyPolicy.BuildPlan(utilityPolicyContext, orderedUtilitySignals);
            int runtimeUtilityAutoBuyQuantity =
                runtimeUtilityAutoPlan.Lines.Sum(x => x.Quantity);

            int runtimeUtilityManualBuyQuantity = -1;
            string runtimeUtilityManualWitness = "";
            if (orderedUtilitySignals.Count > 0)
            {
                StockSignal source = orderedUtilitySignals[0];
                runtimeUtilityManualWitness = source.ItemId;
                var manual = new StockSignal
                {
                    ItemId = source.ItemId,
                    Kind = SupplyKind.Utility,
                    Behavior = StockBehavior.Consumable,
                    Owned = 0,
                    InCart = 0,
                    ExistingTarget = 7,
                    Available = 100,
                    UnitPrice = 1,
                    RegularPrice = 1,
                    DemandFamily = source.DemandFamily,
                    FamilyOwned = 0,
                    FamilyTarget = 0,
                    DemandPriorityBonus = -30.0,
                    IsNovelType = false,
                    IsManualTarget = true
                };
                runtimeUtilityManualBuyQuantity =
                    SmartBuyPolicy.BuildPlan(utilityPolicyContext, new[] { manual })
                        .Lines.Sum(x => x.Quantity);
            }

            var enabledPackageNames = ContentPackageManager.EnabledPackages.All
                .Where(p => p != null)
                .Select(p => p.Name ?? "")
                .OrderBy(x => x, StringComparer.OrdinalIgnoreCase)
                .ToArray();

            bool pass =
                utilityLearnable == 0 &&
                nonUtilityNotLearnable == 0 &&
                unaccounted == 0 &&
                protectedAutoBuy == 0 &&
                protectedAutoSell == 0 &&
                surplusAutoBuy == 0 &&
                durableNonZeroBaseTarget == 0 &&
                utilityNonZeroBaseTarget == 0 &&
                blueprintViolations == 0 &&
                hiddenDangerousViolations == 0 &&
                classifyExceptions == 0 &&
                determinismDrift == 0 &&
                utilityWitnesses > 0 &&
                materialWitnesses > 0 &&
                ammoWitnesses > 0 &&
                medicalWitnesses > 0 &&
                blueprintCount > 0 &&
                steelVariants > 0 &&
                steelViolations == 0 &&
                actualBuyableUtilitySignals.Count > 0 &&
                runtimeUtilityAutoBuyQuantity == 0 &&
                runtimeUtilityManualBuyQuantity == 7 &&
                pomegrenadeMedicalPass &&
                methDiscontinuityPass &&
                methLegacySanitizePass &&
                publicAmmoReservePlannerPass &&
                fullAmmoEquivalentPass &&
                partialAmmoEquivalentPass &&
                spentAmmoExcludedPass &&
                deconstructionAmmoExcludedPass &&
                criticalConditionEquivalentPass &&
                repeated.ElapsedMilliseconds < 15000;

            Directory.CreateDirectory(Path.GetDirectoryName(ResultPath) ?? ".");
            File.WriteAllText(ResultPath, JsonSerializer.Serialize(new
            {
                status = pass ? "PASS" : "FAIL",
                initial_prefabs = initialPrefabCount,
                delayed_prefabs = total,
                delayed_probe_seconds = delayedProbeElapsed,
                total_prefabs = total,
                adaptive_prefabs = adaptive,
                durable_prefabs = durable,
                surplus_prefabs = surplus,
                hold_prefabs = hold,
                utility_prefabs = utility,
                utility_learnable = utilityLearnable,
                nonutility_adaptive_prefabs = nonUtilityAdaptive,
                nonutility_not_learnable = nonUtilityNotLearnable,
                unaccounted,
                protected_autobuy = protectedAutoBuy,
                protected_autosell = protectedAutoSell,
                surplus_autobuy = surplusAutoBuy,
                durable_nonzero_base_target = durableNonZeroBaseTarget,
                utility_nonzero_base_target = utilityNonZeroBaseTarget,
                blueprint_count = blueprintCount,
                blueprint_violations = blueprintViolations,
                steel_variants = steelVariants,
                steel_violations = steelViolations,
                hidden_dangerous_violations = hiddenDangerousViolations,
                classify_exceptions = classifyExceptions,
                determinism_drift = determinismDrift,
                utility_witnesses = utilityWitnesses,
                material_witnesses = materialWitnesses,
                ammo_witnesses = ammoWitnesses,
                medical_witnesses = medicalWitnesses,
                first_pass_ms = firstPass.ElapsedMilliseconds,
                repeat_passes = repeatPasses,
                repeat_classifications = (long)repeatPasses * prefabs.Count,
                repeated_ms = repeated.ElapsedMilliseconds,
                runtime_utility_signal_count = actualUtilitySignals.Count,
                runtime_buyable_utility_signal_count = actualBuyableUtilitySignals.Count,
                runtime_utility_auto_buy_quantity = runtimeUtilityAutoBuyQuantity,
                runtime_utility_manual_buy_quantity = runtimeUtilityManualBuyQuantity,
                runtime_utility_manual_witness = runtimeUtilityManualWitness,
                pomegrenade_medical_pass = pomegrenadeMedicalPass,
                meth_discontinuity_pass = methDiscontinuityPass,
                meth_legacy_sanitize_pass = methLegacySanitizePass,
                public_ammo_reserve_planner_pass = publicAmmoReservePlannerPass,
                full_ammo_equivalent_pass = fullAmmoEquivalentPass,
                partial_ammo_equivalent_pass = partialAmmoEquivalentPass,
                spent_ammo_excluded_pass = spentAmmoExcludedPass,
                deconstruction_ammo_excluded_pass = deconstructionAmmoExcludedPass,
                critical_condition_equivalent_pass = criticalConditionEquivalentPass,
                scenario_diagnostics = scenarioDiagnostics,
                enabled_package_count = enabledPackageNames.Length,
                enabled_package_names = enabledPackageNames,
                bad_utility = badUtility.Take(50).ToArray(),
                bad_adaptive = badAdaptive.Take(50).ToArray(),
                bad_semantic = badSemantic.Take(100).ToArray(),
                exceptions = exceptions.Take(100).ToArray(),
                adaptive_ids = adaptiveIds.OrderBy(x => x, StringComparer.Ordinal).ToArray(),
                durable_ids = durableIds.OrderBy(x => x, StringComparer.Ordinal).ToArray(),
                surplus_ids = surplusIds.OrderBy(x => x, StringComparer.Ordinal).ToArray(),
                hold_ids = holdIds.OrderBy(x => x, StringComparer.Ordinal).ToArray(),
                classification_reasons = classificationReasons,
                buyable_ids = buyableIds.OrderBy(x => x, StringComparer.OrdinalIgnoreCase).ToArray(),
                recipe_backed_ids = recipeBackedIds.OrderBy(x => x, StringComparer.OrdinalIgnoreCase).ToArray(),
                focus_diagnostics = focusDiagnostics
            }, new JsonSerializerOptions { WriteIndented = true }));

            if (!pass)
            {
                throw new InvalidOperationException(
                    "QYZ QBA server probe failed; see qba_server_probe_result.json");
            }
        }

        private static Item CreateProbeItem(ItemPrefab prefab)
        {
            if (prefab == null) { throw new ArgumentNullException(nameof(prefab)); }

            ConstructorInfo ctor = typeof(Item)
                .GetConstructors(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .FirstOrDefault(c =>
                {
                    ParameterInfo[] p = c.GetParameters();
                    return p.Length == 5 && p[0].ParameterType == typeof(ItemPrefab);
                });
            if (ctor == null)
            {
                throw new MissingMethodException("Item(ItemPrefab, Vector2, Submarine, ushort, bool)");
            }

            ParameterInfo[] args = ctor.GetParameters();
            object zeroVector = Activator.CreateInstance(args[1].ParameterType);
            ushort id = checked((ushort)Entity.FindFreeIdBlock(1));
            return (Item)ctor.Invoke(new object[]
            {
                prefab,
                zeroVector,
                Submarine.MainSub,
                id,
                false
            });
        }

        private static bool TrySetConditionPercentage(Item item, double percentage)
        {
            if (item == null) { return false; }
            percentage = Math.Clamp(percentage, 0.0, 100.0);
            const BindingFlags flags =
                BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
            try
            {
                PropertyInfo percentageProperty =
                    item.GetType().GetProperty("ConditionPercentage", flags);
                if (percentageProperty?.CanWrite == true)
                {
                    object converted = Convert.ChangeType(
                        percentage,
                        percentageProperty.PropertyType,
                        System.Globalization.CultureInfo.InvariantCulture);
                    percentageProperty.SetValue(item, converted);
                    return true;
                }

                PropertyInfo maxProperty = item.GetType().GetProperty("MaxCondition", flags);
                PropertyInfo conditionProperty = item.GetType().GetProperty("Condition", flags);
                if (maxProperty != null && conditionProperty?.CanWrite == true)
                {
                    double max = Convert.ToDouble(
                        maxProperty.GetValue(item),
                        System.Globalization.CultureInfo.InvariantCulture);
                    object converted = Convert.ChangeType(
                        max * percentage / 100.0,
                        conditionProperty.PropertyType,
                        System.Globalization.CultureInfo.InvariantCulture);
                    conditionProperty.SetValue(item, converted);
                    return true;
                }
            }
            catch { }
            return false;
        }

        private static bool TrySetMarkedForDeconstruction(Item item, bool value)
        {
            if (item == null) { return false; }
            const BindingFlags staticFlags =
                BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
            try
            {
                object list = item.GetType().GetProperty(
                    "DeconstructItems", staticFlags)?.GetValue(null);
                list ??= item.GetType().GetField(
                    "DeconstructItems", staticFlags)?.GetValue(null);
                if (list == null) { return false; }

                BindingFlags methodFlags =
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                MethodInfo mutate = list.GetType().GetMethods(methodFlags)
                    .FirstOrDefault(m =>
                        string.Equals(m.Name, value ? "Add" : "Remove", StringComparison.Ordinal) &&
                        m.GetParameters().Length == 1);
                MethodInfo contains = list.GetType().GetMethods(methodFlags)
                    .FirstOrDefault(m =>
                        string.Equals(m.Name, "Contains", StringComparison.Ordinal) &&
                        m.GetParameters().Length == 1);
                if (mutate == null || contains == null) { return false; }

                mutate.Invoke(list, new object[] { item });
                bool now = contains.Invoke(list, new object[] { item }) is bool b && b;
                return now == value;
            }
            catch
            {
                return false;
            }
        }

        public void Dispose()
        {
            try { hooks?.DeregisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate); } catch { }
        }
    }
}
