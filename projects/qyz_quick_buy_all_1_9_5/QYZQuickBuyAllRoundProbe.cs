using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using QYZ.QuickBuyAll.V16;
using QuickBuyAllMod;
using Barotrauma;
using Barotrauma.Plugins;
using Barotrauma.Items.Components;

[assembly: System.Reflection.AssemblyTitle("QYZ QBA Round Lifecycle Probe")]
[assembly: System.Reflection.AssemblyVersion("1.9.6.2")]
[assembly: System.Reflection.AssemblyCompany("OpenAI")]
[assembly: System.Reflection.AssemblyMetadata("Authors", "OpenAI")]
[assembly: System.Reflection.AssemblyMetadata("GameVersion", "1.15.38.1")]

public sealed class QyzQbaRoundLifecycleProbe : IBarotraumaPlugin
{
    private const string PathName = "LocalMods/QYZ_QBA_RoundProbe/round_lifecycle.json";

    private enum DriverState
    {
        WaitingForLobby,
        WaitingForRound,
        InRound,
        WaitingForLobbyAfterEnd,
        Passed,
        Failed
    }

    private ISimpleHookService hooks;
    private bool? lastInRound;
    private readonly List<object> events = new();
    private DriverState driverState = DriverState.WaitingForLobby;
    private float stateTime;
    private string failure = "";
    private int targetCycles = 2;
    private int startedCycles;
    private int completedCycles;
    private float dwellSeconds = 12.0f;
    private bool enableClassificationDigest = true;
    private bool requireExtendedAmmoScenarios;
    private string requestedSubName = "";
    private string selectedSubName = "";

    private sealed class LiveScenarioResult
    {
        public string Status { get; set; } = "NOT_RUN";
        public bool ExtendedAmmoRequired { get; set; }
        public bool Ea45Present { get; set; }
        public bool Ea45FamilyPass { get; set; }
        public bool Ea45StaticCompatibilityPass { get; set; }
        public bool Ea45LoosePublicSparePass { get; set; }
        public bool Ea45LoadedNotPublicSparePass { get; set; }
        public bool Ea45LoadedStillCompatiblePass { get; set; }
        public bool RevolverPresent { get; set; }
        public bool RevolverStaticCompatibilityPass { get; set; }
        public bool HarpoonPresent { get; set; }
        public bool HarpoonStaticCompatibilityPass { get; set; }
        public bool MgTurretScenarioPresent { get; set; }
        public bool MgTurretComponentPass { get; set; }
        public bool MgTurretLoaderCompatibilityPass { get; set; }
        public bool MgTurretLoosePublicSparePass { get; set; }
        public bool MgTurretLoadedNotPublicSparePass { get; set; }
        public bool MgTurretSpentExcludedPass { get; set; }
        public bool MgTurretHalfEquivalentPass { get; set; }
        public bool MgTurretConditionCurvePass { get; set; }
        public bool MgTurretDeconstructionExcludedPass { get; set; }
        public bool MgTurretInactiveSwapAmmoExcludedPass { get; set; }
        public bool MgTurretSharedLoaderConsumerCountPass { get; set; }
        public bool AmmoCompatibilityMatrixPass { get; set; }
        public int AmmoCompatibilityConsumerPrefabs { get; set; }
        public int AmmoCompatibilityPairs { get; set; }
        public int AmmoCompatibilityMisclassified { get; set; }
        public int AmmoCompatibilityCreationFailures { get; set; }
        public bool SemanticSafetyMatrixPass { get; set; }
        public int SemanticSafetyCheckedPrefabs { get; set; }
        public int SemanticSafetyViolations { get; set; }
        public string[] Diagnostics { get; set; } = Array.Empty<string>();
    }

    private bool liveScenariosCompleted;
    private LiveScenarioResult liveScenarioResult = new LiveScenarioResult();

    public void Init()
    {
        if (int.TryParse(Environment.GetEnvironmentVariable("QYZ_QBA_ROUND_CYCLES"), out int cycles))
        {
            targetCycles = Math.Clamp(cycles, 1, 20);
        }
        if (float.TryParse(
            Environment.GetEnvironmentVariable("QYZ_QBA_ROUND_DWELL_SECONDS"),
            System.Globalization.NumberStyles.Float,
            System.Globalization.CultureInfo.InvariantCulture,
            out float dwell))
        {
            dwellSeconds = Math.Clamp(dwell, 3.0f, 120.0f);
        }

        requestedSubName = (Environment.GetEnvironmentVariable("QYZ_QBA_SUB_NAME") ?? "").Trim();
        string digestSetting = (Environment.GetEnvironmentVariable("QYZ_QBA_ENABLE_DIGEST") ?? "1").Trim();
        enableClassificationDigest =
            !string.Equals(digestSetting, "0", StringComparison.OrdinalIgnoreCase) &&
            !string.Equals(digestSetting, "false", StringComparison.OrdinalIgnoreCase) &&
            !string.Equals(digestSetting, "off", StringComparison.OrdinalIgnoreCase);

        string extendedScenarioSetting =
            (Environment.GetEnvironmentVariable("QYZ_QBA_REQUIRE_EXTENDED_AMMO_SCENARIOS") ?? "0").Trim();
        requireExtendedAmmoScenarios =
            string.Equals(extendedScenarioSetting, "1", StringComparison.OrdinalIgnoreCase) ||
            string.Equals(extendedScenarioSetting, "true", StringComparison.OrdinalIgnoreCase) ||
            string.Equals(extendedScenarioSetting, "on", StringComparison.OrdinalIgnoreCase);

        hooks = PluginServiceProvider.GetService<ISimpleHookService>();
        hooks.RegisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate);
        Record("init", false);
    }

    public void OnContentLoaded()
    {
        Record("content_loaded", IsInRound());
    }

    private static bool IsInRound()
    {
        try { return Screen.Selected == GameMain.GameScreen; }
        catch { return false; }
    }

    private static bool IsLobby()
    {
        try { return Screen.Selected == GameMain.NetLobbyScreen; }
        catch { return false; }
    }

    private void SetState(DriverState next, string eventName, bool inRound)
    {
        driverState = next;
        stateTime = 0.0f;
        Record(eventName, inRound);
    }

    private void Fail(string reason)
    {
        if (driverState == DriverState.Failed || driverState == DriverState.Passed) { return; }
        failure = reason ?? "unknown";
        driverState = DriverState.Failed;
        stateTime = 0.0f;
        Record("driver_failed", IsInRound());
    }

    private void StartNextRound()
    {
        if (!string.IsNullOrWhiteSpace(requestedSubName))
        {
            SubmarineInfo match = SubmarineInfo.SavedSubmarines.FirstOrDefault(info =>
                info != null &&
                (string.Equals(info.Name, requestedSubName, StringComparison.OrdinalIgnoreCase) ||
                 info.Name.IndexOf(requestedSubName, StringComparison.OrdinalIgnoreCase) >= 0));
            if (match == null)
            {
                string sample = string.Join(", ",
                    SubmarineInfo.SavedSubmarines
                        .Where(info => info != null)
                        .Select(info => info.Name)
                        .Where(name => !string.IsNullOrWhiteSpace(name))
                        .OrderBy(name => name, StringComparer.OrdinalIgnoreCase)
                        .Take(40));
                Fail("requested submarine not found: " + requestedSubName +
                     "; available sample: " + sample);
                return;
            }
            GameMain.NetLobbyScreen.SelectedSub = match;
            selectedSubName = match.Name;
        }
        else
        {
            selectedSubName = GameMain.NetLobbyScreen?.SelectedSub?.Name ?? selectedSubName;
        }

        GameMain.Server.TryStartGame();
        startedCycles++;
        SetState(DriverState.WaitingForRound, "driver_start_" + startedCycles, false);
    }

    private void OnPreUpdate(float deltaTime)
    {
        bool now = IsInRound();
        if (!lastInRound.HasValue || lastInRound.Value != now)
        {
            lastInRound = now;
            if (now && !liveScenariosCompleted)
            {
                RunLiveScenarios();
            }
            Record(now ? "round_enter" : "round_exit", now);
        }

        if (driverState == DriverState.Passed || driverState == DriverState.Failed) { return; }

        stateTime += Math.Max(0.0f, deltaTime);

        try
        {
            switch (driverState)
            {
                case DriverState.WaitingForLobby:
                    if (GameMain.Server != null && IsLobby() && stateTime >= 3.0f)
                    {
                        StartNextRound();
                    }
                    else if (stateTime > 60.0f)
                    {
                        Fail("initial lobby not reached");
                    }
                    break;

                case DriverState.WaitingForRound:
                    if (now)
                    {
                        SetState(DriverState.InRound, "driver_round_ready_" + startedCycles, true);
                    }
                    else if (stateTime > 150.0f)
                    {
                        Fail("round " + startedCycles + " did not start");
                    }
                    break;

                case DriverState.InRound:
                    if (stateTime >= dwellSeconds)
                    {
                        GameMain.Server.EndGame(wasSaved: false);
                        SetState(
                            DriverState.WaitingForLobbyAfterEnd,
                            "driver_end_" + startedCycles,
                            true);
                    }
                    break;

                case DriverState.WaitingForLobbyAfterEnd:
                    if (!now && IsLobby() && stateTime >= 2.0f)
                    {
                        completedCycles = startedCycles;
                        Record("driver_cycle_complete_" + completedCycles, false);
                        if (completedCycles >= targetCycles)
                        {
                            driverState = DriverState.Passed;
                            stateTime = 0.0f;
                            Record("driver_passed", false);
                        }
                        else
                        {
                            stateTime = 0.0f;
                            StartNextRound();
                        }
                    }
                    else if (stateTime > 120.0f)
                    {
                        Fail("lobby after round " + startedCycles + " not reached");
                    }
                    break;
            }
        }
        catch (Exception ex)
        {
            Fail(ex.GetBaseException().GetType().Name + ": " + ex.GetBaseException().Message);
        }
    }

    private void RunLiveScenarios()
    {
        liveScenariosCompleted = true;
        var diagnostics = new List<string>();
        var result = new LiveScenarioResult
        {
            ExtendedAmmoRequired = requireExtendedAmmoScenarios
        };

        try
        {
            result.Ea45Present =
                TryRunAmmoPairScenario(
                    "ea45",
                    "scp_meusoc",
                    "scp_45mag",
                    expectedAmmoFamily: "45",
                    diagnostics,
                    out bool eaFamily,
                    out bool eaCompat,
                    out bool eaLoosePublic,
                    out bool eaLoadedPrivate,
                    out bool eaLoadedCompat);
            result.Ea45FamilyPass = eaFamily;
            result.Ea45StaticCompatibilityPass = eaCompat;
            result.Ea45LoosePublicSparePass = eaLoosePublic;
            result.Ea45LoadedNotPublicSparePass = eaLoadedPrivate;
            result.Ea45LoadedStillCompatiblePass = eaLoadedCompat;
            diagnostics.Add("extended_required=" + requireExtendedAmmoScenarios);

            result.RevolverPresent =
                TryRunAmmoPairScenario(
                    "revolver",
                    "revolver",
                    "revolverround",
                    expectedAmmoFamily: "revolver",
                    diagnostics,
                    out _,
                    out bool revolverCompat,
                    out _,
                    out _,
                    out _);
            result.RevolverStaticCompatibilityPass = revolverCompat;

            string harpoonAmmoId =
                ItemPrefab.Prefabs.Any(p =>
                    p != null &&
                    string.Equals(p.Identifier.ToString(), "spearwithoutrope", StringComparison.OrdinalIgnoreCase))
                ? "spearwithoutrope"
                : "spear";

            result.HarpoonPresent =
                TryRunAmmoPairScenario(
                    "harpoon",
                    "harpoongun",
                    harpoonAmmoId,
                    expectedAmmoFamily: "harpoon",
                    diagnostics,
                    out _,
                    out bool harpoonCompat,
                    out _,
                    out _,
                    out _);
            result.HarpoonStaticCompatibilityPass = harpoonCompat;

            result.MgTurretScenarioPresent =
                TryRunExternalLoaderScenario(
                    "mg_turret",
                    "sgt_mgturretgatling",
                    "scp_machinegunturretloader",
                    "scp_mgturretfmjbox",
                    diagnostics,
                    out bool mgTurretComponent,
                    out bool mgLoaderCompat,
                    out bool mgLoosePublic,
                    out bool mgLoadedPrivate,
                    out bool mgSpentExcluded,
                    out bool mgHalfEquivalent,
                    out bool mgConditionCurve,
                    out bool mgDeconstructionExcluded,
                    out bool mgInactiveSwapExcluded,
                    out bool mgSharedLoaderCount);
            result.MgTurretComponentPass = mgTurretComponent;
            result.MgTurretLoaderCompatibilityPass = mgLoaderCompat;
            result.MgTurretLoosePublicSparePass = mgLoosePublic;
            result.MgTurretLoadedNotPublicSparePass = mgLoadedPrivate;
            result.MgTurretSpentExcludedPass = mgSpentExcluded;
            result.MgTurretHalfEquivalentPass = mgHalfEquivalent;
            result.MgTurretConditionCurvePass = mgConditionCurve;
            result.MgTurretDeconstructionExcludedPass = mgDeconstructionExcluded;
            result.MgTurretInactiveSwapAmmoExcludedPass = mgInactiveSwapExcluded;
            result.MgTurretSharedLoaderConsumerCountPass = mgSharedLoaderCount;

            result.AmmoCompatibilityMatrixPass =
                RunAmmoCompatibilityMatrix(
                    diagnostics,
                    out int matrixConsumers,
                    out int matrixPairs,
                    out int matrixMisclassified,
                    out int matrixCreationFailures);
            result.AmmoCompatibilityConsumerPrefabs = matrixConsumers;
            result.AmmoCompatibilityPairs = matrixPairs;
            result.AmmoCompatibilityMisclassified = matrixMisclassified;
            result.AmmoCompatibilityCreationFailures = matrixCreationFailures;

            result.SemanticSafetyMatrixPass =
                RunSemanticSafetyMatrix(
                    diagnostics,
                    out int semanticChecked,
                    out int semanticViolations);
            result.SemanticSafetyCheckedPrefabs = semanticChecked;
            result.SemanticSafetyViolations = semanticViolations;

            bool eaPass =
                result.Ea45Present &&
                result.Ea45FamilyPass &&
                result.Ea45StaticCompatibilityPass &&
                result.Ea45LoosePublicSparePass &&
                result.Ea45LoadedNotPublicSparePass &&
                result.Ea45LoadedStillCompatiblePass;

            bool mgTurretPass =
                result.MgTurretScenarioPresent &&
                result.MgTurretComponentPass &&
                result.MgTurretLoaderCompatibilityPass &&
                result.MgTurretLoosePublicSparePass &&
                result.MgTurretLoadedNotPublicSparePass &&
                result.MgTurretSpentExcludedPass &&
                result.MgTurretHalfEquivalentPass &&
                result.MgTurretConditionCurvePass &&
                result.MgTurretDeconstructionExcludedPass &&
                result.MgTurretInactiveSwapAmmoExcludedPass &&
                result.MgTurretSharedLoaderConsumerCountPass;

            bool pass =
                (!requireExtendedAmmoScenarios ||
                    (eaPass &&
                     mgTurretPass &&
                     result.AmmoCompatibilityMatrixPass &&
                     result.SemanticSafetyMatrixPass)) &&
                result.RevolverPresent &&
                result.RevolverStaticCompatibilityPass &&
                result.HarpoonPresent &&
                result.HarpoonStaticCompatibilityPass;

            result.Status = pass ? "PASS" : "FAIL";
        }
        catch (Exception ex)
        {
            result.Status = "FAIL";
            diagnostics.Add("live_scenario_exception=" +
                ex.GetBaseException().GetType().Name + ":" +
                ex.GetBaseException().Message);
        }

        result.Diagnostics = diagnostics.ToArray();
        liveScenarioResult = result;

        if (!string.Equals(result.Status, "PASS", StringComparison.Ordinal))
        {
            Fail("R20 live ammo scenario failed: " + string.Join("; ", result.Diagnostics));
        }
    }

    private static bool TryRunAmmoPairScenario(
        string label,
        string weaponId,
        string ammoId,
        string expectedAmmoFamily,
        List<string> diagnostics,
        out bool familyPass,
        out bool staticCompatibilityPass,
        out bool loosePublicSparePass,
        out bool loadedNotPublicSparePass,
        out bool loadedStillCompatiblePass)
    {
        familyPass = false;
        staticCompatibilityPass = false;
        loosePublicSparePass = false;
        loadedNotPublicSparePass = false;
        loadedStillCompatiblePass = false;

        ItemPrefab weaponPrefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
            p != null &&
            string.Equals(p.Identifier.ToString(), weaponId, StringComparison.OrdinalIgnoreCase));
        ItemPrefab ammoPrefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
            p != null &&
            string.Equals(p.Identifier.ToString(), ammoId, StringComparison.OrdinalIgnoreCase));

        if (weaponPrefab == null || ammoPrefab == null)
        {
            diagnostics.Add(
                label + "=missing weapon:" + (weaponPrefab == null ? "1" : "0") +
                ",ammo:" + (ammoPrefab == null ? "1" : "0"));
            return false;
        }

        TradeItemClassification ammoClass = TradeItemClassifier.Classify(ammoPrefab);
        familyPass =
            ammoClass.SupplyKind == SupplyKind.Ammo &&
            string.Equals(
                TradeItemClassifier.GetAmmoFamily(ammoPrefab),
                expectedAmmoFamily,
                StringComparison.OrdinalIgnoreCase);

        Item weapon = null;
        Item ammo = null;
        try
        {
            weapon = CreateProbeItem(weaponPrefab);
            ammo = CreateProbeItem(ammoPrefab);

            ItemContainer container = weapon?.GetComponent<ItemContainer>();
            staticCompatibilityPass =
                container != null &&
                AmmoReservePolicy.IsContainerCompatibleWithPrefab(container, ammoPrefab);

            loosePublicSparePass =
                ammo != null &&
                AmmoReservePolicy.IsPublicSpareAmmoItem(ammo);

            bool inserted = false;
            if (container?.Inventory != null && ammo != null)
            {
                MethodInfo put = container.Inventory.GetType()
                    .GetMethods(BindingFlags.Public | BindingFlags.Instance)
                    .FirstOrDefault(m =>
                    {
                        if (!string.Equals(m.Name, "TryPutItem", StringComparison.Ordinal)) { return false; }
                        ParameterInfo[] p = m.GetParameters();
                        return p.Length == 10 &&
                               p[0].ParameterType == typeof(Item) &&
                               p[1].ParameterType == typeof(int);
                    });

                if (put != null)
                {
                    object value = put.Invoke(
                        container.Inventory,
                        new object[]
                        {
                            ammo, 0, true, false, null,
                            false, false, false, false, false
                        });
                    inserted = value is bool ok && ok;
                }
            }

            loadedNotPublicSparePass =
                inserted &&
                !AmmoReservePolicy.IsPublicSpareAmmoItem(ammo);
            loadedStillCompatiblePass =
                inserted &&
                AmmoReservePolicy.IsContainerCompatibleWithPrefab(container, ammoPrefab);

            diagnostics.Add(
                label +
                "=family:" + familyPass +
                ",static:" + staticCompatibilityPass +
                ",loosePublic:" + loosePublicSparePass +
                ",inserted:" + inserted +
                ",loadedPrivate:" + loadedNotPublicSparePass +
                ",loadedStillCompat:" + loadedStillCompatiblePass);
        }
        finally
        {
            try { ammo?.Remove(); } catch { }
            try { weapon?.Remove(); } catch { }
        }

        return true;
    }

    private static bool RunSemanticSafetyMatrix(
        List<string> diagnostics,
        out int checkedPrefabs,
        out int violationCount)
    {
        checkedPrefabs = 0;
        violationCount = 0;
        int violations = 0;
        var bad = new List<string>();

        foreach (ItemPrefab prefab in ItemPrefab.Prefabs.Where(p => p != null))
        {
            TradeItemDescriptor d;
            TradeItemClassification c;
            try
            {
                d = TradeItemDescriptor.FromPrefab(prefab);
                c = TradeItemClassifier.Classify(prefab);
            }
            catch (Exception ex)
            {
                violations++;
                if (bad.Count < 24)
                {
                    bad.Add(
                        TradeItemClassifier.NormalizeToken(prefab.Identifier.ToString()) +
                        ":classifier-exception:" +
                        ex.GetBaseException().GetType().Name);
                }
                continue;
            }

            if (d == null) { continue; }
            checkedPrefabs++;

            string id = TradeItemClassifier.NormalizeToken(d.ItemId);
            HashSet<string> tags = d.Tags ??
                new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            HashSet<string> components = d.ComponentNames ??
                new HashSet<string>(StringComparer.OrdinalIgnoreCase);

            void Violate(string reason)
            {
                violations++;
                if (bad.Count < 24)
                {
                    bad.Add(id + ":" + reason + ":" + c.Disposition + "/" + c.SupplyKind);
                }
            }

            // Generic safety invariants apply to every loaded vanilla/modded prefab.
            if (!c.Accounted)
            {
                Violate("unaccounted");
            }
            if (c.Disposition == TradeDisposition.ProtectedHold &&
                (c.AutoBuyEnabled || c.AutoSellCandidate || c.BaseTarget != 0))
            {
                Violate(
                    "protected-action-leak-buy=" + c.AutoBuyEnabled +
                    "-sell=" + c.AutoSellCandidate +
                    "-base=" + c.BaseTarget);
            }
            if (c.Disposition == TradeDisposition.SurplusCommodity && c.AutoBuyEnabled)
            {
                Violate("surplus-autobuy");
            }
            if (c.Disposition == TradeDisposition.DurablePortfolio && c.BaseTarget != 0)
            {
                Violate("durable-nonzero-baseline=" + c.BaseTarget);
            }
            if (c.Disposition == TradeDisposition.AdaptiveConsumable)
            {
                if (c.SupplyKind == SupplyKind.Utility && c.AdaptiveConsumptionLearningEnabled)
                {
                    Violate("utility-consumption-learning-enabled");
                }
                if (c.SupplyKind != SupplyKind.Utility && !c.AdaptiveConsumptionLearningEnabled)
                {
                    Violate("adaptive-consumption-learning-disabled");
                }
            }

            bool harmfulBiological =
                id.IndexOf("infectionsyringe", StringComparison.OrdinalIgnoreCase) >= 0 ||
                id.IndexOf("embryo", StringComparison.OrdinalIgnoreCase) >= 0 ||
                id.IndexOf("huskegg", StringComparison.OrdinalIgnoreCase) >= 0 ||
                id.IndexOf("royaljelly", StringComparison.OrdinalIgnoreCase) >= 0;
            if (harmfulBiological &&
                c.Disposition != TradeDisposition.ProtectedHold)
            {
                Violate("harmful-biological-not-hold");
            }

            bool oxygenPlant =
                tags.Any(tag =>
                    string.Equals(
                        TradeItemClassifier.NormalizeToken(tag),
                        "oxygenplant",
                        StringComparison.Ordinal));
            if (oxygenPlant && c.SupplyKind == SupplyKind.Critical)
            {
                Violate("oxygen-plant-false-critical");
            }

            bool geneticMaterial =
                id.StartsWith("geneticmaterial", StringComparison.OrdinalIgnoreCase) ||
                tags.Contains("geneticmaterial") ||
                components.Contains("geneticmaterial");
            bool sellOnlyTrophyHead =
                !d.CanBeBoughtSomewhere &&
                !geneticMaterial &&
                id.EndsWith("head", StringComparison.OrdinalIgnoreCase) &&
                components.Contains("holdable") &&
                !components.Contains("wearable") &&
                !components.Contains("rangedweapon") &&
                !components.Contains("meleeweapon");
            if (sellOnlyTrophyHead &&
                c.Disposition == TradeDisposition.DurablePortfolio)
            {
                Violate("sell-only-trophy-false-durable");
            }

            if (string.Equals(
                    id,
                    "fulguriumbatterycell",
                    StringComparison.OrdinalIgnoreCase) &&
                (c.Disposition != TradeDisposition.DurablePortfolio ||
                 !string.Equals(
                     c.DurableFamily,
                     "battery_cell",
                     StringComparison.OrdinalIgnoreCase)))
            {
                Violate("rechargeable-battery-not-durable");
            }

            bool primaryAmmoEvidence =
                id.IndexOf("ammobox", StringComparison.OrdinalIgnoreCase) >= 0 ||
                tags.Any(raw =>
                {
                    string tag = TradeItemClassifier.NormalizeToken(raw);
                    return tag == "ammobox" ||
                           tag == "handheldammo" ||
                           (tag.EndsWith("ammo", StringComparison.OrdinalIgnoreCase) &&
                            tag != "scrapcannonammo");
                });
            bool recipeUnlock =
                d.UnlockRecipeIds != null &&
                d.UnlockRecipeIds.Count > 0;
            if (d.CanBeBoughtSomewhere &&
                primaryAmmoEvidence &&
                !recipeUnlock &&
                c.SupplyKind != SupplyKind.Ammo)
            {
                Violate("primary-ammo-product-not-ammo");
            }
        }

        violationCount = violations;

        diagnostics.Add(
            "semantic_safety_matrix=checked:" + checkedPrefabs +
            ",violations:" + violationCount +
            (bad.Count > 0 ? ",bad:" + string.Join("|", bad) : ""));

        return checkedPrefabs > 0 && violationCount == 0;
    }

    private static bool RunAmmoCompatibilityMatrix(
        List<string> diagnostics,
        out int consumerPrefabCount,
        out int compatibilityPairCount,
        out int misclassifiedCount,
        out int creationFailureCount)
    {
        consumerPrefabCount = 0;
        compatibilityPairCount = 0;
        misclassifiedCount = 0;
        creationFailureCount = 0;
        int helperMismatchCount = 0;
        int fixedAmmoStoragePairs = 0;
        int fixedAmmoStorageContainmentFailures = 0;

        List<ItemPrefab> prefabs = ItemPrefab.Prefabs
            .Where(p => p != null)
            .ToList();

        bool HasPrimaryAmmoEvidence(ItemPrefab prefab)
        {
            TradeItemDescriptor d = TradeItemDescriptor.FromPrefab(prefab);
            if (d == null || !d.CanBeBoughtSomewhere) { return false; }

            string id = TradeItemClassifier.NormalizeToken(d.ItemId);
            if (id.IndexOf("ammobox", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                return true;
            }

            foreach (string rawTag in d.Tags ?? new HashSet<string>())
            {
                string tag = TradeItemClassifier.NormalizeToken(rawTag);
                if (tag == "ammobox" || tag == "handheldammo") { return true; }
                if (tag.EndsWith("ammo", StringComparison.OrdinalIgnoreCase) &&
                    !string.Equals(tag, "scrapcannonammo", StringComparison.OrdinalIgnoreCase))
                {
                    return true;
                }
            }
            return false;
        }

        List<ItemPrefab> ammoEvidence = prefabs
            .Where(HasPrimaryAmmoEvidence)
            .ToList();

        List<ItemPrefab> consumerPrefabs = prefabs
            .Where(prefab =>
            {
                TradeItemDescriptor d = TradeItemDescriptor.FromPrefab(prefab);
                if (d == null || !d.ComponentNames.Contains("itemcontainer")) { return false; }

                TradeItemClassification classification = TradeItemClassifier.Classify(prefab);
                if (classification.SupplyKind == SupplyKind.Ammo) { return false; }

                string id = TradeItemClassifier.NormalizeToken(d.ItemId);
                bool componentConsumer =
                    d.ComponentNames.Contains("rangedweapon") ||
                    d.ComponentNames.Contains("turret");
                bool lexicalConsumer =
                    id.IndexOf("loader", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    id.IndexOf("ammosource", StringComparison.OrdinalIgnoreCase) >= 0;
                bool taggedConsumer = (d.Tags ?? new HashSet<string>())
                    .Any(raw =>
                    {
                        string tag = TradeItemClassifier.NormalizeToken(raw);
                        return tag.IndexOf("equipment", StringComparison.OrdinalIgnoreCase) >= 0 ||
                               tag.IndexOf("ammosource", StringComparison.OrdinalIgnoreCase) >= 0;
                    });

                return componentConsumer || lexicalConsumer || taggedConsumer;
            })
            .ToList();

        var bad = new List<string>();

        foreach (ItemPrefab consumerPrefab in consumerPrefabs)
        {
            Item consumer = null;
            try
            {
                consumer = CreateProbeItem(consumerPrefab);
                ItemContainer[] containers = consumer?
                    .GetComponents<ItemContainer>()?
                    .Where(c => c != null)
                    .ToArray() ?? Array.Empty<ItemContainer>();
                if (containers.Length == 0) { continue; }

                consumerPrefabCount++;

                foreach (ItemPrefab candidate in ammoEvidence)
                {
                    bool compatible = false;
                    foreach (ItemContainer container in containers)
                    {
                        if (AmmoReservePolicy.IsContainerCompatibleWithPrefab(container, candidate))
                        {
                            compatible = true;
                            break;
                        }
                    }

                    bool helperCompatible =
                        AmmoReservePolicy.IsAnyContainerCompatibleWithPrefab(
                            consumer,
                            candidate);
                    if (helperCompatible != compatible)
                    {
                        helperMismatchCount++;
                        if (bad.Count < 24)
                        {
                            bad.Add(
                                "helper:" +
                                TradeItemClassifier.NormalizeToken(
                                    consumerPrefab.Identifier.ToString()) +
                                "<-" +
                                TradeItemClassifier.NormalizeToken(
                                    candidate.Identifier.ToString()) +
                                ":expected=" + compatible +
                                ",actual=" + helperCompatible);
                        }
                    }

                    if (!compatible) { continue; }

                    compatibilityPairCount++;
                    TradeItemClassification classification = TradeItemClassifier.Classify(candidate);
                    if (classification.SupplyKind != SupplyKind.Ammo)
                    {
                        misclassifiedCount++;
                        if (bad.Count < 24)
                        {
                            bad.Add(
                                TradeItemClassifier.NormalizeToken(
                                    consumerPrefab.Identifier.ToString()) +
                                "<-" +
                                TradeItemClassifier.NormalizeToken(candidate.Identifier.ToString()) +
                                ":" + classification.SupplyKind);
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                creationFailureCount++;
                if (creationFailureCount <= 8)
                {
                    diagnostics.Add(
                        "ammo_matrix_create_failure=" +
                        TradeItemClassifier.NormalizeToken(
                            consumerPrefab.Identifier.ToString()) +
                        ":" + ex.GetBaseException().GetType().Name);
                }
            }
            finally
            {
                try { consumer?.Remove(); } catch { }
            }
        }

        // Audit the exact false-positive class this hardening targets:
        // fixed containers whose prefab is broadly classified as Ammo. Their
        // contained compatible ammo is public spare stock, unlike projectile
        // payload nested inside a portable ammo box/magazine.
        foreach (ItemPrefab storagePrefab in prefabs.Where(prefab =>
        {
            TradeItemDescriptor d = TradeItemDescriptor.FromPrefab(prefab);
            return d != null &&
                   d.ComponentNames.Contains("itemcontainer") &&
                   TradeItemClassifier.Classify(prefab).SupplyKind == SupplyKind.Ammo;
        }))
        {
            Item storage = null;
            Item nestedAmmo = null;
            try
            {
                storage = CreateProbeItem(storagePrefab);
                if (storage == null ||
                    AmmoReservePolicy.IsPortableAmmoAggregate(storage) ||
                    storage.GetComponent<Turret>() != null ||
                    storage.GetComponent<RangedWeapon>() != null)
                {
                    continue;
                }

                string storageId =
                    TradeItemClassifier.NormalizeToken(storagePrefab.Identifier.ToString());
                if (storageId.IndexOf("loader", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    storageId.IndexOf("ammosource", StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    continue;
                }

                ItemContainer[] containers = storage
                    .GetComponents<ItemContainer>()?
                    .Where(x => x?.Inventory != null)
                    .ToArray() ?? Array.Empty<ItemContainer>();

                foreach (ItemPrefab ammoPrefab in ammoEvidence)
                {
                    ItemContainer compatibleContainer = containers.FirstOrDefault(container =>
                        AmmoReservePolicy.IsContainerCompatibleWithPrefab(
                            container,
                            ammoPrefab));
                    if (compatibleContainer == null) { continue; }

                    nestedAmmo = CreateProbeItem(ammoPrefab);
                    MethodInfo put = compatibleContainer.Inventory.GetType()
                        .GetMethods(BindingFlags.Public | BindingFlags.Instance)
                        .FirstOrDefault(m =>
                        {
                            if (!string.Equals(m.Name, "TryPutItem", StringComparison.Ordinal))
                            {
                                return false;
                            }
                            ParameterInfo[] parameters = m.GetParameters();
                            return parameters.Length == 10 &&
                                   parameters[0].ParameterType == typeof(Item) &&
                                   parameters[1].ParameterType == typeof(int);
                        });

                    bool inserted = false;
                    if (put != null && nestedAmmo != null)
                    {
                        object value = put.Invoke(
                            compatibleContainer.Inventory,
                            new object[]
                            {
                                nestedAmmo, 0, true, false, null,
                                false, false, false, false, false
                            });
                        inserted = value is bool ok && ok;
                    }

                    if (!inserted) { continue; }

                    fixedAmmoStoragePairs++;
                    if (!AmmoReservePolicy.IsPublicSpareAmmoItem(nestedAmmo))
                    {
                        fixedAmmoStorageContainmentFailures++;
                        if (bad.Count < 24)
                        {
                            bad.Add(
                                "fixedStorage:" + storageId + "<-" +
                                TradeItemClassifier.NormalizeToken(
                                    ammoPrefab.Identifier.ToString()) +
                                ":nested-spare-excluded");
                        }
                    }

                    try { nestedAmmo?.Remove(); } catch { }
                    nestedAmmo = null;
                    break;
                }
            }
            catch (Exception ex)
            {
                fixedAmmoStorageContainmentFailures++;
                if (bad.Count < 24)
                {
                    bad.Add(
                        "fixedStorageCreate:" +
                        TradeItemClassifier.NormalizeToken(
                            storagePrefab.Identifier.ToString()) +
                        ":" + ex.GetBaseException().GetType().Name);
                }
            }
            finally
            {
                try { nestedAmmo?.Remove(); } catch { }
                try { storage?.Remove(); } catch { }
            }
        }

        int ammoContainerPrefabs = 0;
        int ammoContainerPhysicalPayloadPrefabs = 0;
        int ammoContainerEmptyPrefabs = 0;
        int ammoContainerOtherContainedPrefabs = 0;
        var ammoContainerSamples = new List<string>();

        foreach (ItemPrefab ammoPrefab in ammoEvidence)
        {
            Item ammoItem = null;
            try
            {
                ammoItem = CreateProbeItem(ammoPrefab);
                ItemContainer[] containers = ammoItem?
                    .GetComponents<ItemContainer>()?
                    .Where(x => x != null)
                    .ToArray() ?? Array.Empty<ItemContainer>();
                if (containers.Length == 0) { continue; }

                ammoContainerPrefabs++;

                int capacity = containers.Sum(x => Math.Max(0, x.Capacity));
                List<Item> contained = containers
                    .SelectMany(x => x.Item?.ContainedItems ?? Enumerable.Empty<Item>())
                    .Where(x => x != null)
                    .Distinct()
                    .ToList();
                int projectilePayload = contained.Count(payload =>
                    payload.GetComponent<Projectile>() != null ||
                    payload.ContainedItems.Any(nested =>
                        nested?.GetComponent<Projectile>() != null));

                string shape;
                if (projectilePayload > 0)
                {
                    ammoContainerPhysicalPayloadPrefabs++;
                    shape = "physical";
                }
                else if (contained.Count == 0)
                {
                    ammoContainerEmptyPrefabs++;
                    shape = "empty";
                }
                else
                {
                    ammoContainerOtherContainedPrefabs++;
                    shape = "other";
                }

                if (ammoContainerSamples.Count < 32)
                {
                    ammoContainerSamples.Add(
                        TradeItemClassifier.NormalizeToken(
                            ammoPrefab.Identifier.ToString()) +
                        ":shape=" + shape +
                        ",containers=" + containers.Length +
                        ",capacity=" + capacity +
                        ",contained=" + contained.Count +
                        ",projectiles=" + projectilePayload +
                        ",condition=" + Math.Round(ammoItem.ConditionPercentage, 2));
                }
            }
            catch (Exception ex)
            {
                if (ammoContainerSamples.Count < 32)
                {
                    ammoContainerSamples.Add(
                        TradeItemClassifier.NormalizeToken(
                            ammoPrefab.Identifier.ToString()) +
                        ":shape-error=" + ex.GetBaseException().GetType().Name);
                }
            }
            finally
            {
                try { ammoItem?.Remove(); } catch { }
            }
        }

        List<string> criticalPowerContainers = prefabs
            .Where(prefab =>
            {
                TradeItemDescriptor d = TradeItemDescriptor.FromPrefab(prefab);
                return d != null &&
                       d.ComponentNames.Contains("powercontainer") &&
                       TradeItemClassifier.Classify(prefab).SupplyKind == SupplyKind.Critical;
            })
            .Select(prefab =>
                TradeItemClassifier.NormalizeToken(prefab.Identifier.ToString()))
            .OrderBy(x => x, StringComparer.Ordinal)
            .ToList();

        List<string> durablePowerContainers = prefabs
            .Where(prefab =>
            {
                TradeItemDescriptor d = TradeItemDescriptor.FromPrefab(prefab);
                return d != null &&
                       d.ComponentNames.Contains("powercontainer") &&
                       TradeItemClassifier.Classify(prefab).Disposition ==
                           TradeDisposition.DurablePortfolio;
            })
            .Select(prefab =>
                TradeItemClassifier.NormalizeToken(prefab.Identifier.ToString()))
            .OrderBy(x => x, StringComparer.Ordinal)
            .ToList();

        diagnostics.Add(
            "powercontainer_classification=critical:" +
            criticalPowerContainers.Count +
            ",durable:" + durablePowerContainers.Count +
            (criticalPowerContainers.Count > 0
                ? ",criticalIds:" +
                  string.Join("|", criticalPowerContainers.Take(32))
                : "") +
            (durablePowerContainers.Count > 0
                ? ",durableIds:" +
                  string.Join("|", durablePowerContainers.Take(32))
                : ""));

        diagnostics.Add(
            "ammo_container_shapes=containerPrefabs:" + ammoContainerPrefabs +
            ",physicalPayload:" + ammoContainerPhysicalPayloadPrefabs +
            ",empty:" + ammoContainerEmptyPrefabs +
            ",otherContained:" + ammoContainerOtherContainedPrefabs +
            (ammoContainerSamples.Count > 0
                ? ",samples:" + string.Join("|", ammoContainerSamples)
                : ""));

        diagnostics.Add(
            "ammo_compat_matrix=consumers:" + consumerPrefabCount +
            ",pairs:" + compatibilityPairCount +
            ",misclassified:" + misclassifiedCount +
            ",helperMismatches:" + helperMismatchCount +
            ",fixedStoragePairs:" + fixedAmmoStoragePairs +
            ",fixedStorageFailures:" + fixedAmmoStorageContainmentFailures +
            ",createFailures:" + creationFailureCount +
            (bad.Count > 0 ? ",bad:" + string.Join("|", bad) : ""));

        return consumerPrefabCount > 0 &&
               compatibilityPairCount > 0 &&
               misclassifiedCount == 0 &&
               helperMismatchCount == 0 &&
               fixedAmmoStorageContainmentFailures == 0 &&
               creationFailureCount == 0;
    }

    private static bool TryRunExternalLoaderScenario(
        string label,
        string turretId,
        string loaderId,
        string ammoId,
        List<string> diagnostics,
        out bool turretComponentPass,
        out bool loaderCompatibilityPass,
        out bool loosePublicSparePass,
        out bool loadedNotPublicSparePass,
        out bool spentExcludedPass,
        out bool halfEquivalentPass,
        out bool conditionCurvePass,
        out bool deconstructionExcludedPass,
        out bool inactiveSwapAmmoExcludedPass,
        out bool sharedLoaderConsumerCountPass)
    {
        turretComponentPass = false;
        loaderCompatibilityPass = false;
        loosePublicSparePass = false;
        loadedNotPublicSparePass = false;
        spentExcludedPass = false;
        halfEquivalentPass = false;
        conditionCurvePass = false;
        deconstructionExcludedPass = false;
        inactiveSwapAmmoExcludedPass = false;
        sharedLoaderConsumerCountPass = false;

        ItemPrefab turretPrefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
            p != null && string.Equals(p.Identifier.ToString(), turretId, StringComparison.OrdinalIgnoreCase));
        ItemPrefab loaderPrefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
            p != null && string.Equals(p.Identifier.ToString(), loaderId, StringComparison.OrdinalIgnoreCase));
        ItemPrefab ammoPrefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
            p != null && string.Equals(p.Identifier.ToString(), ammoId, StringComparison.OrdinalIgnoreCase));
        ItemPrefab inactiveSwapAmmoPrefab = ItemPrefab.Prefabs.FirstOrDefault(p =>
            p != null && string.Equals(
                p.Identifier.ToString(),
                "coilgunammobox",
                StringComparison.OrdinalIgnoreCase));

        if (turretPrefab == null || loaderPrefab == null || ammoPrefab == null ||
            inactiveSwapAmmoPrefab == null)
        {
            diagnostics.Add(
                label + "=missing turret:" + (turretPrefab == null ? "1" : "0") +
                ",loader:" + (loaderPrefab == null ? "1" : "0") +
                ",ammo:" + (ammoPrefab == null ? "1" : "0") +
                ",inactiveSwapAmmo:" + (inactiveSwapAmmoPrefab == null ? "1" : "0"));
            return false;
        }

        Item turret = null;
        Item turret2 = null;
        Item loader = null;
        Item loose = null;
        Item spent = null;
        Item half = null;
        Item deconstruction = null;
        try
        {
            turret = CreateProbeItem(turretPrefab);
            turret2 = CreateProbeItem(turretPrefab);
            loader = CreateProbeItem(loaderPrefab);
            loose = CreateProbeItem(ammoPrefab);
            spent = CreateProbeItem(ammoPrefab);
            half = CreateProbeItem(ammoPrefab);
            deconstruction = CreateProbeItem(ammoPrefab);

            turretComponentPass =
                turret?.GetComponent<Turret>() != null &&
                turret2?.GetComponent<Turret>() != null;
            ItemContainer container = loader?.GetComponent<ItemContainer>();
            loaderCompatibilityPass =
                container != null &&
                AmmoReservePolicy.IsContainerCompatibleWithPrefab(container, ammoPrefab);

            // Mirror the user's real Little_Launch topology: two MG turrets share one
            // external loader, with reciprocal linkedTo edges.
            if (turret != null && turret2 != null && loader != null)
            {
                if (!turret.linkedTo.Contains(loader)) { turret.linkedTo.Add(loader); }
                if (!turret2.linkedTo.Contains(loader)) { turret2.linkedTo.Add(loader); }
                if (!loader.linkedTo.Contains(turret)) { loader.linkedTo.Add(turret); }
                if (!loader.linkedTo.Contains(turret2)) { loader.linkedTo.Add(turret2); }

                int actualConsumers = AmmoReservePolicy.CountInstalledTurretConsumers(
                    ammoPrefab,
                    new[] { turret, turret2, loader });
                sharedLoaderConsumerCountPass = actualConsumers == 2;

                int staleSwapConsumers = AmmoReservePolicy.CountInstalledTurretConsumers(
                    inactiveSwapAmmoPrefab,
                    new[] { turret, turret2, loader });
                inactiveSwapAmmoExcludedPass = staleSwapConsumers == 0;
            }

            loosePublicSparePass =
                loose != null &&
                AmmoReservePolicy.IsPublicSpareAmmoItem(loose);

            bool inserted = false;
            if (container?.Inventory != null && loose != null)
            {
                MethodInfo put = container.Inventory.GetType()
                    .GetMethods(BindingFlags.Public | BindingFlags.Instance)
                    .FirstOrDefault(m =>
                    {
                        if (!string.Equals(m.Name, "TryPutItem", StringComparison.Ordinal)) { return false; }
                        ParameterInfo[] p = m.GetParameters();
                        return p.Length == 10 &&
                               p[0].ParameterType == typeof(Item) &&
                               p[1].ParameterType == typeof(int);
                    });
                if (put != null)
                {
                    object value = put.Invoke(
                        container.Inventory,
                        new object[]
                        {
                            loose, 0, true, false, null,
                            false, false, false, false, false
                        });
                    inserted = value is bool ok && ok;
                }
            }

            loadedNotPublicSparePass =
                inserted &&
                !AmmoReservePolicy.IsPublicSpareAmmoItem(loose);

            bool spentSet = TrySetConditionPercentage(spent, 0.0);
            spentExcludedPass =
                spentSet &&
                AmmoReservePolicy.GetPublicSpareEquivalent(spent) <= 0.0001 &&
                !AmmoReservePolicy.IsPublicSpareAmmoItem(spent);

            bool halfSet = TrySetConditionPercentage(half, 50.0);
            double halfEq = AmmoReservePolicy.GetPublicSpareEquivalent(half);
            halfEquivalentPass =
                halfSet &&
                Math.Abs(halfEq - 0.5) < 0.03;

            conditionCurvePass = true;
            var curveDiagnostics = new List<string>();
            foreach (double percentage in new[] { 1.0, 10.0, 25.0, 50.0, 99.0, 100.0 })
            {
                bool set = TrySetConditionPercentage(half, percentage);
                double equivalent = AmmoReservePolicy.GetPublicSpareEquivalent(half);
                bool pointPass =
                    set &&
                    Math.Abs(equivalent - percentage / 100.0) < 0.03 &&
                    AmmoReservePolicy.IsPublicSpareAmmoItem(half);
                conditionCurvePass &= pointPass;
                curveDiagnostics.Add(
                    percentage.ToString("0") + "%=" +
                    equivalent.ToString("0.000") +
                    (pointPass ? "" : "!"));
            }

            bool deconConditionSet = TrySetConditionPercentage(deconstruction, 100.0);
            bool deconMarked = TrySetMarkedForDeconstruction(deconstruction, true);
            deconstructionExcludedPass =
                deconConditionSet &&
                deconMarked &&
                AmmoReservePolicy.GetPublicSpareEquivalent(deconstruction) <= 0.0001 &&
                !AmmoReservePolicy.IsPublicSpareAmmoItem(deconstruction);

            diagnostics.Add(
                label +
                "=turret:" + turretComponentPass +
                ",loaderCompat:" + loaderCompatibilityPass +
                ",sharedLoaderConsumers:" + sharedLoaderConsumerCountPass +
                ",inactiveSwapAmmoExcluded:" + inactiveSwapAmmoExcludedPass +
                ",loosePublic:" + loosePublicSparePass +
                ",inserted:" + inserted +
                ",loadedPrivate:" + loadedNotPublicSparePass +
                ",spentExcluded:" + spentExcludedPass +
                ",halfEq:" + halfEq.ToString("0.000") +
                ",curve:" + string.Join("/", curveDiagnostics) +
                ",deconstructionExcluded:" + deconstructionExcludedPass);
        }
        finally
        {
            try { deconstruction?.Remove(); } catch { }
            try { half?.Remove(); } catch { }
            try { spent?.Remove(); } catch { }
            try { loose?.Remove(); } catch { }
            try
            {
                if (loader != null && turret != null) { loader.linkedTo.Remove(turret); }
                if (loader != null && turret2 != null) { loader.linkedTo.Remove(turret2); }
                if (turret != null && loader != null) { turret.linkedTo.Remove(loader); }
                if (turret2 != null && loader != null) { turret2.linkedTo.Remove(loader); }
            }
            catch { }
            try { loader?.Remove(); } catch { }
            try { turret2?.Remove(); } catch { }
            try { turret?.Remove(); } catch { }
        }

        return true;
    }

    private static bool TrySetMarkedForDeconstruction(Item item, bool marked)
    {
        if (item == null) { return false; }

        try
        {
            const BindingFlags staticFlags =
                BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
            object collection =
                item.GetType().GetProperty("DeconstructItems", staticFlags)?.GetValue(null) ??
                item.GetType().GetField("DeconstructItems", staticFlags)?.GetValue(null);
            if (collection != null)
            {
                const BindingFlags instanceFlags =
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                string mutationName = marked ? "Add" : "Remove";
                MethodInfo mutate = collection.GetType().GetMethods(instanceFlags)
                    .FirstOrDefault(m =>
                        string.Equals(m.Name, mutationName, StringComparison.Ordinal) &&
                        m.GetParameters().Length == 1);
                MethodInfo contains = collection.GetType().GetMethods(instanceFlags)
                    .FirstOrDefault(m =>
                        string.Equals(m.Name, "Contains", StringComparison.Ordinal) &&
                        m.GetParameters().Length == 1);
                if (mutate != null && contains != null)
                {
                    mutate.Invoke(collection, new object[] { item });
                    bool present =
                        contains.Invoke(collection, new object[] { item }) is bool value &&
                        value;
                    return present == marked;
                }
            }
        }
        catch { }

        // Compatibility fallback for hosts exposing an instance property.
        try
        {
            const BindingFlags instanceFlags =
                BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
            PropertyInfo property =
                item.GetType().GetProperty("MarkedForDeconstruction", instanceFlags);
            if (property?.CanWrite != true) { return false; }
            property.SetValue(item, marked);
            return Convert.ToBoolean(property.GetValue(item)) == marked;
        }
        catch
        {
            return false;
        }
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

    private static Item CreateProbeItem(ItemPrefab prefab)
    {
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

    private static string ComputeClassificationDigest()
    {
        try
        {
            string payload = string.Join("\n", ItemPrefab.Prefabs
                .Where(p => p != null)
                .Select(p =>
                {
                    TradeItemClassification c = TradeItemClassifier.Classify(p);
                    return string.Join("|", new[]
                    {
                        p.Identifier.ToString(),
                        c.Disposition.ToString(),
                        c.SupplyKind.ToString(),
                        c.DurableFamily ?? "",
                        c.BaseTarget.ToString(),
                        c.Reason ?? "",
                        c.AdaptiveConsumptionLearningEnabled ? "1" : "0",
                        c.AutoBuyEnabled ? "1" : "0",
                        c.AutoSellCandidate ? "1" : "0"
                    });
                })
                .OrderBy(x => x, StringComparer.Ordinal));
            return Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(payload)));
        }
        catch
        {
            return "";
        }
    }

    private void Record(string kind, bool inRound)
    {
        int prefabs = 0, chars = 0, subItems = 0;
        string sub = "";
        try { foreach (ItemPrefab _ in ItemPrefab.Prefabs) { prefabs++; } } catch { }
        try { chars = Character.CharacterList.Count; } catch { }
        try
        {
            sub = Submarine.MainSub?.Info?.Name ?? "";
            subItems = Submarine.MainSub?.GetItems(alsoFromConnectedSubs: true)?.Count ?? 0;
        }
        catch { }

        long workingSet = 0;
        try { workingSet = Process.GetCurrentProcess().WorkingSet64; } catch { }

        GCMemoryInfo gcInfo = GC.GetGCMemoryInfo();

        events.Add(new
        {
            utc = DateTime.UtcNow.ToString("O"),
            kind,
            in_round = inRound,
            prefab_count = prefabs,
            character_count = chars,
            main_sub = sub,
            main_sub_item_count = subItems,
            classification_digest = enableClassificationDigest ? ComputeClassificationDigest() : "",
            gc_total_memory = GC.GetTotalMemory(forceFullCollection: false),
            gc_heap_size = gcInfo.HeapSizeBytes,
            gc_fragmented = gcInfo.FragmentedBytes,
            gc_total_committed = gcInfo.TotalCommittedBytes,
            gc_memory_load = gcInfo.MemoryLoadBytes,
            gc_high_memory_load_threshold = gcInfo.HighMemoryLoadThresholdBytes,
            working_set = workingSet,
            gc_gen0 = GC.CollectionCount(0),
            gc_gen1 = GC.CollectionCount(1),
            gc_gen2 = GC.CollectionCount(2)
        });

        string status = driverState == DriverState.Passed
            ? "PASS"
            : driverState == DriverState.Failed ? "FAIL" : "RUNNING";

        Directory.CreateDirectory(System.IO.Path.GetDirectoryName(PathName) ?? ".");
        File.WriteAllText(PathName, JsonSerializer.Serialize(new
        {
            status,
            driver_state = driverState.ToString(),
            failure,
            target_cycles = targetCycles,
            started_cycles = startedCycles,
            completed_cycles = completedCycles,
            dwell_seconds = dwellSeconds,
            classification_digest_enabled = enableClassificationDigest,
            requested_sub_name = requestedSubName,
            selected_sub_name = selectedSubName,
            live_scenarios = liveScenarioResult,
            event_count = events.Count,
            events
        }, new JsonSerializerOptions { WriteIndented = true }));
    }

    public void Dispose()
    {
        try { hooks?.DeregisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate); } catch { }
        Record("dispose", IsInRound());
    }
}
