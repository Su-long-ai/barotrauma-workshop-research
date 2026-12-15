using System;
using System.Collections.Generic;
using System.Linq;
using System.IO;
using System.Reflection;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Plugins;
using Barotrauma.Items.Components;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;
using QYZ.QuickBuyAll.V18;

[assembly: AssemblyTitle("QuickBuyAll")]
[assembly: AssemblyProduct("QuickBuyAll")]
[assembly: AssemblyCompany("OpenAI")]
[assembly: AssemblyVersion("1.9.6.3")]
[assembly: AssemblyFileVersion("1.9.6.3")]
[assembly: AssemblyMetadata("Authors", "OpenAI")]
[assembly: AssemblyMetadata("GameVersion", "1.15.38.1")]

namespace QuickBuyAllMod
{
    public sealed partial class QuickBuyAllPlugin : IBarotraumaPlugin
    {
        // Two independent guardrails:
        // 1) absolute world-item ceiling on the player submarine(s);
        // 2) ceiling for items that can normally be bought/carried.
        // A large submarine therefore gets room for its installed equipment without
        // allowing purchased cargo to grow forever.
        private const int MaxTotalSubItems = 6500;
        private const int MaxManagedBuyableItems = 3500;

        // Adaptive targets can become very large when the player genuinely burns
        // through one category, but a corrupted learning record cannot claim the
        // entire cargo budget.
        private const int MaxAdaptiveTarget = 1200;
        private const int MaxManualTarget = 2500;
        // v1.8 raises the per-cycle observation ceiling. The whole-ship anomaly guard
        // above ObserveConsumption still rejects mass cleanup/submarine-swap events,
        // while genuine heavy single-category consumption can now influence demand.
        private const int MaxObservedUsePerCycle = 2000;

        private const string StateFileName = "smart_stock_state.json";
        private const int StateVersion = 4;

        private ISimpleHookService hookService;
        private IDebugConsole consoleService;
        private PropertyInfo activeStoreProperty;
        private bool hotkeyWasDown;
        private SmartState state;
        private HashSet<string> adaptiveConsumptionLearningIds;
        private bool learningStateSanitizedForCurrentContent;

        partial void ArmV18ClientAcceptanceIfRequested();

        private static readonly MethodInfo reputationRequirementsMetMethod =
            typeof(Store).GetMethod("ReputationRequirementsMet", BindingFlags.Static | BindingFlags.NonPublic);
private static readonly HashSet<string> BulkMaterials = new HashSet<string>(StringComparer.OrdinalIgnoreCase)
        {
            "iron", "steel", "plastic", "rubber", "lead", "copper", "aluminum", "aluminium",
            "titanium", "tin", "zinc", "silicon", "carbon", "elastin", "physicorium", "uranium",
            "thorium", "fulgurium", "incendium", "dementonite", "sulphurite", "sulfurite"
        };

        public void Init()
        {
            hookService = PluginServiceProvider.GetService<ISimpleHookService>();
            consoleService = PluginServiceProvider.GetService<IDebugConsole>();
            activeStoreProperty = typeof(Store).GetProperty("ActiveStore", BindingFlags.Instance | BindingFlags.NonPublic);
            state = LoadState();

            File.WriteAllText(
                Path.Combine("LocalMods", "QuickBuyAll", "loaded.txt"),
                "QuickBuyAll Runtime 1.9.6.3 discontinuity-safe + public-ammo-reserve logistics controller loaded successfully at " + DateTime.Now.ToString("O"));

            hookService.RegisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate);


            consoleService.RegisterCommand(
                "buyall|buyallstation",
                "Adaptive smart-restock from all merchants. Learns actual consumption and prioritizes urgent demand.",
                CommandFlags.DoNotRelayToServer,
                _ => SmartRestockStation());

            consoleService.RegisterCommand(
                "buyallstore",
                "Adaptive smart-restock from the currently selected merchant only.",
                CommandFlags.DoNotRelayToServer,
                _ => SmartRestockCurrentStore());

            consoleService.RegisterCommand(
                "buystockstatus|buystatus",
                "Shows total/buyable item counts, pending deliveries, headroom, and learned demand.",
                CommandFlags.DoNotRelayToServer,
                _ => ShowStockStatus());

            consoleService.RegisterCommand(
                "buystockprofile|buyprofile",
                "Shows the highest learned stock targets and consumption rates.",
                CommandFlags.DoNotRelayToServer,
                _ => ShowLearningProfile());

            consoleService.RegisterCommand(
                "buystocktarget|buytarget",
                "Optional override: buytarget <identifier> <count|auto>. 0 disables auto-buy for that item.",
                CommandFlags.DoNotRelayToServer,
                args => SetManualTarget(args));

            consoleService.RegisterCommand(
                "buystockreset|buyresetlearning",
                "Resets adaptive learning only. Does not delete inventory or alter the campaign save.",
                CommandFlags.DoNotRelayToServer,
                _ => ResetLearning());

            consoleService.RegisterCommand(
                "buytradepreview|buysellpreview",
                "Shows durable keep/upgrade plus safe sell-only commodity surplus preview without committing any sale.",
                CommandFlags.DoNotRelayToServer,
                _ => ShowV17TradePreview());

            consoleService.RegisterCommand(
                "buylogisticspreview|buylogpreview",
                "Shows v1.8.1 dynamic ship-capacity pressure, MIN/TARGET/MAX bands and BUY/CRAFT/SELL/DECON/COMPRESS/HOLD recommendations without mutating the campaign.",
                CommandFlags.DoNotRelayToServer,
                _ => ShowV18LogisticsPreview());

            consoleService.RegisterCommand(
                "buyautosellsafe|buysellsafe",
                "Safely auto-sells exact native-prefix redundant durables and sell-only commodity surplus; fails closed on any mismatch.",
                CommandFlags.DoNotRelayToServer,
                _ => ExecuteV17SafeAutoSellCommand());

            consoleService.RegisterCommand(
                "buytradecoverage|buycoverage",
                "Audits every currently buyable/sellable prefab: adaptive, durable, surplus commodity, or explicit HOLD. Writes trade_coverage_v192.json.",
                CommandFlags.DoNotRelayToServer,
                _ => ShowV192TradeCoverage());

            consoleService.RegisterCommand(
                "buycraftpreview",
                "Shows the single highest-value reserve-safe consumable fabrication candidate.",
                CommandFlags.DoNotRelayToServer,
                _ => ShowV20CraftPreview());

            consoleService.RegisterCommand(
                "buyammodebug",
                "Shows handheld/turret ammo demand: onboard, pending, store stock, static compatible consumers, and family target. Also writes ammo_debug.txt.",
                CommandFlags.DoNotRelayToServer,
                _ => ShowAmmoDebug());

            consoleService.NewMessage(
                "Quick Buy All Runtime 1.9.6.3 loaded: equipment/capability-family demand + universal runtime trade coverage + exact-prefix safe durable auto-sell; " +
                "crafting, deconstruction and compression remain recommendation-only.",
                Color.LightGreen);

            ArmV18ClientAcceptanceIfRequested();
        }

        public void OnContentLoaded()
        {
            // Do not assume every plugin host has populated ItemPrefab.Prefabs at the
            // exact instant this callback runs. Invalidate caches here, but build and
            // migrate lazily once the registry is observably ready.
            adaptiveConsumptionLearningIds = null;
            learningStateSanitizedForCurrentContent = false;
            EnsureLearningStateSanitizedForCurrentContent();
        }

        public void Dispose()
        {
            try { SaveState(); } catch { }

            // Hot-reload hygiene: do not leave any delegate or command owned by this
            // collectible runtime assembly reachable after PluginLoader.UnloadPlugin.
            try { hookService?.DeregisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate); } catch { }

            if (consoleService != null)
            {
                foreach (string command in new[]
                {
                    "buyall|buyallstation",
                    "buyallstore",
                    "buystockstatus|buystatus",
                    "buystockprofile|buyprofile",
                    "buystocktarget|buytarget",
                    "buystockreset|buyresetlearning",
                    "buytradepreview|buysellpreview",
                    "buylogisticspreview|buylogpreview",
                    "buyautosellsafe|buysellsafe",
                    "buytradecoverage|buycoverage",
                    "buycraftpreview",
                    "buyammodebug"
                })
                {
                    try { consoleService.DeregisterCommand(command); } catch { }
                }
            }
        }

        private void OnPreUpdate(float deltaTime)
        {
            bool down = Keyboard.GetState().IsKeyDown(Keys.F8);
            if (down && !hotkeyWasDown)
            {
                var campaign = GameMain.GameSession?.Campaign;
                if (campaign?.Map?.CurrentLocation?.Stores != null &&
                    campaign.Map.CurrentLocation.Stores.Count > 0)
                {
                    File.WriteAllText(
                        Path.Combine("LocalMods", "QuickBuyAll", "last_action.txt"),
                        "F8 adaptive restock detected at " + DateTime.Now.ToString("O"));
                    SmartRestockStation();
                }
            }
            hotkeyWasDown = down;
        }

        private sealed class SmartState
        {
            public int Version { get; set; } = StateVersion;
            public Dictionary<string, LearningRecord> Items { get; set; } = new Dictionary<string, LearningRecord>();
            public int LastTotalItems { get; set; } = -1;
            public int LastManagedItems { get; set; } = -1;

            // Same-station purchase ledger. Prevents repeated F8 or save/reload
            // from treating the same merchant stock as freshly available.
            public string LastPurchaseStationKey { get; set; } = "";
            public Dictionary<string, int> StationPurchased { get; set; } =
                new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            public bool StationRestockExecuted { get; set; }
            public bool StationAutoSellExecuted { get; set; }
        }

        private sealed class LearningRecord
        {
            public double EmaUse { get; set; }
            public double PeakUse { get; set; }
            public double DepletionScore { get; set; }
            public int LearnedTarget { get; set; }
            public int ManualTarget { get; set; } = -1;
            public int LastEffectiveCount { get; set; } = -1;
            public int Observations { get; set; }
            public long TotalObservedUse { get; set; }
            public string LastSeenUtc { get; set; }
        }

        private sealed class Offer
        {
            public Location.StoreInfo Store;
            public ItemPrefab Prefab;
            public string Id;
            public int UnitPrice;
            public int Available;
        }

        private sealed class Need
        {
            public string Id;
            public ItemPrefab Prefab;
            public LearningRecord Learning;
            public List<Offer> Offers = new List<Offer>();
            public int Current;
            public int BaseTarget;
            public int Target;
            public int Planned;
            public double BaseScore;
            public double AdaptiveScore;
        }

        private sealed class PurchaseBucket
        {
            public Location.StoreInfo Store;
            public Dictionary<ItemPrefab, int> Quantities = new Dictionary<ItemPrefab, int>();
        }

        private string StatePath => Path.Combine("LocalMods", "QuickBuyAll", StateFileName);

        private SmartState LoadState()
        {
            try
            {
                if (!File.Exists(StatePath)) { return new SmartState(); }

                using JsonDocument document = JsonDocument.Parse(File.ReadAllText(StatePath));
                JsonElement root = document.RootElement;
                if (root.ValueKind != JsonValueKind.Object) { return new SmartState(); }

                int loadedVersion = ReadJsonInt(root, "Version", 1);
                var loaded = new SmartState
                {
                    Version = loadedVersion,
                    LastTotalItems = ReadJsonInt(root, "LastTotalItems", -1),
                    LastManagedItems = ReadJsonInt(root, "LastManagedItems", -1),
                    LastPurchaseStationKey = ReadJsonString(root, "LastPurchaseStationKey", ""),
                    StationRestockExecuted = ReadJsonBool(root, "StationRestockExecuted", false),
                    StationAutoSellExecuted = ReadJsonBool(root, "StationAutoSellExecuted", false)
                };

                if (root.TryGetProperty("Items", out JsonElement itemsElement) &&
                    itemsElement.ValueKind == JsonValueKind.Object)
                {
                    foreach (JsonProperty property in itemsElement.EnumerateObject())
                    {
                        if (property.Value.ValueKind != JsonValueKind.Object) { continue; }
                        JsonElement item = property.Value;
                        loaded.Items[property.Name] = new LearningRecord
                        {
                            EmaUse = ReadJsonDouble(item, "EmaUse", 0.0),
                            PeakUse = ReadJsonDouble(item, "PeakUse", 0.0),
                            DepletionScore = ReadJsonDouble(item, "DepletionScore", 0.0),
                            LearnedTarget = ReadJsonInt(item, "LearnedTarget", 0),
                            ManualTarget = ReadJsonInt(item, "ManualTarget", -1),
                            LastEffectiveCount = ReadJsonInt(item, "LastEffectiveCount", -1),
                            Observations = ReadJsonInt(item, "Observations", 0),
                            TotalObservedUse = ReadJsonLong(item, "TotalObservedUse", 0L),
                            LastSeenUtc = ReadJsonString(item, "LastSeenUtc", null)
                        };
                    }
                }

                if (root.TryGetProperty("StationPurchased", out JsonElement stationElement) &&
                    stationElement.ValueKind == JsonValueKind.Object)
                {
                    foreach (JsonProperty property in stationElement.EnumerateObject())
                    {
                        if (property.Value.ValueKind == JsonValueKind.Number &&
                            property.Value.TryGetInt32(out int count))
                        {
                            loaded.StationPurchased[property.Name] = count;
                        }
                    }
                }

                SmartState normalized = NormalizeState(loaded);
                normalized.Version = StateVersion;
                if (loadedVersion < 2)
                {
                    normalized.LastTotalItems = -1;
                    normalized.LastManagedItems = -1;
                }
                if (loadedVersion < 3)
                {
                    normalized.LastTotalItems = -1;
                    normalized.LastManagedItems = -1;
                }
                return normalized;
            }
            catch (Exception ex)
            {
                consoleService?.AddWarning("Quick Buy All: failed to load adaptive state, starting fresh: " + ex.Message);
                return new SmartState();
            }
        }

        private static int ReadJsonInt(JsonElement parent, string name, int fallback)
            => parent.TryGetProperty(name, out JsonElement value) &&
               value.ValueKind == JsonValueKind.Number &&
               value.TryGetInt32(out int parsed)
                ? parsed
                : fallback;

        private static long ReadJsonLong(JsonElement parent, string name, long fallback)
            => parent.TryGetProperty(name, out JsonElement value) &&
               value.ValueKind == JsonValueKind.Number &&
               value.TryGetInt64(out long parsed)
                ? parsed
                : fallback;

        private static double ReadJsonDouble(JsonElement parent, string name, double fallback)
            => parent.TryGetProperty(name, out JsonElement value) &&
               value.ValueKind == JsonValueKind.Number &&
               value.TryGetDouble(out double parsed)
                ? parsed
                : fallback;

        private static bool ReadJsonBool(JsonElement parent, string name, bool fallback)
            => parent.TryGetProperty(name, out JsonElement value) &&
               (value.ValueKind == JsonValueKind.True || value.ValueKind == JsonValueKind.False)
                ? value.GetBoolean()
                : fallback;

        private static string ReadJsonString(JsonElement parent, string name, string fallback)
        {
            if (!parent.TryGetProperty(name, out JsonElement value)) { return fallback; }
            if (value.ValueKind == JsonValueKind.String) { return value.GetString(); }
            if (value.ValueKind == JsonValueKind.Null) { return null; }
            return fallback;
        }

        private static SmartState NormalizeState(SmartState source)
        {
            var normalized = new SmartState
            {
                LastTotalItems = source.LastTotalItems,
                LastManagedItems = source.LastManagedItems,
                LastPurchaseStationKey = source.LastPurchaseStationKey ?? "",
                StationPurchased = source.StationPurchased != null
                    ? new Dictionary<string, int>(source.StationPurchased, StringComparer.OrdinalIgnoreCase)
                    : new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase),
                StationRestockExecuted = source.StationRestockExecuted,
                StationAutoSellExecuted = source.StationAutoSellExecuted
            };
            foreach (var pair in source.Items ?? new Dictionary<string, LearningRecord>())
            {
                string key = NormalizeId(pair.Key);
                if (string.IsNullOrWhiteSpace(key) || pair.Value == null) { continue; }
                normalized.Items[key] = pair.Value;
            }
            return normalized;
        }

        private static SmartState CloneState(SmartState source)
        {
            if (source == null) { return new SmartState(); }

            var clone = new SmartState
            {
                Version = source.Version,
                LastTotalItems = source.LastTotalItems,
                LastManagedItems = source.LastManagedItems,
                LastPurchaseStationKey = source.LastPurchaseStationKey ?? "",
                StationPurchased = source.StationPurchased != null
                    ? new Dictionary<string, int>(source.StationPurchased, StringComparer.OrdinalIgnoreCase)
                    : new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase),
                StationRestockExecuted = source.StationRestockExecuted,
                StationAutoSellExecuted = source.StationAutoSellExecuted
            };

            foreach (KeyValuePair<string, LearningRecord> pair in
                source.Items ?? new Dictionary<string, LearningRecord>())
            {
                LearningRecord record = pair.Value;
                if (record == null) { continue; }
                clone.Items[pair.Key] = new LearningRecord
                {
                    EmaUse = record.EmaUse,
                    PeakUse = record.PeakUse,
                    DepletionScore = record.DepletionScore,
                    LearnedTarget = record.LearnedTarget,
                    ManualTarget = record.ManualTarget,
                    LastEffectiveCount = record.LastEffectiveCount,
                    Observations = record.Observations,
                    TotalObservedUse = record.TotalObservedUse,
                    LastSeenUtc = record.LastSeenUtc
                };
            }
            return clone;
        }

        private void EnsureLearningStateSanitizedForCurrentContent()
        {
            if (learningStateSanitizedForCurrentContent) { return; }

            bool registryReady = false;
            try
            {
                registryReady = ItemPrefab.Prefabs.Any(p => p != null);
            }
            catch { }

            if (!registryReady) { return; }

            SanitizeProtectedLearningState();
            learningStateSanitizedForCurrentContent = true;
        }

        private void SanitizeProtectedLearningState()
        {
            if (state?.Items == null) { return; }

            bool changed = false;
            try
            {
                foreach (ItemPrefab prefab in ItemPrefab.Prefabs)
                {
                    if (prefab == null) { continue; }
                    string id = NormalizeId(prefab.Identifier.ToString());
                    if (!state.Items.TryGetValue(id, out LearningRecord record) || record == null)
                    {
                        continue;
                    }

                    TradeItemClassification classification = TradeItemClassifier.Classify(prefab);
                    LearningSanitizeResult sanitized = AdaptiveLearningStatePolicy.Evaluate(
                        classification,
                        record.ManualTarget,
                        MaxManualTarget,
                        record.LearnedTarget,
                        record.EmaUse,
                        record.PeakUse,
                        record.DepletionScore,
                        record.TotalObservedUse,
                        record.Observations,
                        record.LastEffectiveCount);

                    if (!sanitized.Applies)
                    {
                        continue;
                    }

                    if (sanitized.Changed)
                    {
                        record.LearnedTarget = sanitized.LearnedTarget;
                        record.EmaUse = sanitized.EmaUse;
                        record.PeakUse = sanitized.PeakUse;
                        record.DepletionScore = sanitized.DepletionScore;
                        record.TotalObservedUse = sanitized.TotalObservedUse;
                        record.Observations = sanitized.Observations;
                        record.LastEffectiveCount = sanitized.LastEffectiveCount;
                        changed = true;
                    }
                }
            }
            catch (Exception ex)
            {
                consoleService?.AddWarning("Quick Buy All: protected-item state migration skipped: " + ex.Message);
                return;
            }

            if (changed) { SaveState(); }
        }

        private void SaveState()
        {
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(StatePath));
                string temp = StatePath + ".tmp";
                SmartState snapshot = state ?? new SmartState();

                using var buffer = new MemoryStream();
                using (var writer = new Utf8JsonWriter(
                    buffer,
                    new JsonWriterOptions { Indented = true }))
                {
                    writer.WriteStartObject();
                    writer.WriteNumber("Version", snapshot.Version);
                    writer.WritePropertyName("Items");
                    writer.WriteStartObject();
                    foreach (KeyValuePair<string, LearningRecord> pair in
                        snapshot.Items.OrderBy(p => p.Key, StringComparer.OrdinalIgnoreCase))
                    {
                        LearningRecord record = pair.Value;
                        if (record == null) { continue; }
                        writer.WritePropertyName(pair.Key);
                        writer.WriteStartObject();
                        writer.WriteNumber("EmaUse", record.EmaUse);
                        writer.WriteNumber("PeakUse", record.PeakUse);
                        writer.WriteNumber("DepletionScore", record.DepletionScore);
                        writer.WriteNumber("LearnedTarget", record.LearnedTarget);
                        writer.WriteNumber("ManualTarget", record.ManualTarget);
                        writer.WriteNumber("LastEffectiveCount", record.LastEffectiveCount);
                        writer.WriteNumber("Observations", record.Observations);
                        writer.WriteNumber("TotalObservedUse", record.TotalObservedUse);
                        if (record.LastSeenUtc == null) { writer.WriteNull("LastSeenUtc"); }
                        else { writer.WriteString("LastSeenUtc", record.LastSeenUtc); }
                        writer.WriteEndObject();
                    }
                    writer.WriteEndObject();
                    writer.WriteNumber("LastTotalItems", snapshot.LastTotalItems);
                    writer.WriteNumber("LastManagedItems", snapshot.LastManagedItems);
                    writer.WriteString("LastPurchaseStationKey", snapshot.LastPurchaseStationKey ?? "");
                    writer.WritePropertyName("StationPurchased");
                    writer.WriteStartObject();
                    foreach (KeyValuePair<string, int> pair in
                        snapshot.StationPurchased.OrderBy(p => p.Key, StringComparer.OrdinalIgnoreCase))
                    {
                        writer.WriteNumber(pair.Key, pair.Value);
                    }
                    writer.WriteEndObject();
                    writer.WriteBoolean("StationRestockExecuted", snapshot.StationRestockExecuted);
                    writer.WriteBoolean("StationAutoSellExecuted", snapshot.StationAutoSellExecuted);
                    writer.WriteEndObject();
                }

                File.WriteAllBytes(temp, buffer.ToArray());
                File.Move(temp, StatePath, true);
            }
            catch (Exception ex)
            {
                consoleService?.AddWarning("Quick Buy All: failed to save adaptive state: " + ex.Message);
            }
        }

        private static string NormalizeId(string id)
            => (id ?? string.Empty).Trim().ToLowerInvariant();

        private LearningRecord GetLearning(string id)
        {
            id = NormalizeId(id);
            if (!state.Items.TryGetValue(id, out var record) || record == null)
            {
                record = new LearningRecord();
                state.Items[id] = record;
            }
            return record;
        }

        private static void Increment(Dictionary<string, int> counts, string key, int amount = 1)
        {
            key = NormalizeId(key);
            if (string.IsNullOrWhiteSpace(key) || amount <= 0) { return; }
            if (counts.TryGetValue(key, out int old)) { counts[key] = old + amount; }
            else { counts[key] = amount; }
        }

        private static int GetCount(Dictionary<string, int> counts, string key)
            => counts.TryGetValue(NormalizeId(key), out int value) ? value : 0;

        private static bool ContainsAny(string value, params string[] needles)
        {
            foreach (string needle in needles)
            {
                if (value.IndexOf(needle, StringComparison.OrdinalIgnoreCase) >= 0) { return true; }
            }
            return false;
        }

        private static int GetBaseTarget(ItemPrefab prefab)
        {
            string id = NormalizeId(prefab?.Identifier.ToString());
            if (string.IsNullOrWhiteSpace(id)) { return 0; }

            if (BulkMaterials.Contains(id)) { return 32; }

            if (ContainsAny(id,
                "antibleeding", "antibloodloss", "stabilozine", "antibiotic", "antidama",
                "calyxanide", "antinarc", "antirad", "antipsychosis", "morphine", "opium",
                "adrenaline", "ethanol", "tonic", "bloodpack", "saline"))
            {
                return 24;
            }

            if (ContainsAny(id, "oxygentank", "weldingfueltank", "fuelrod", "batterycell"))
            {
                return 24;
            }

            if (ContainsAny(id, "ammobox", "ammo", "round", "shell", "bolt", "harpoon"))
            {
                return 16;
            }

            if (ContainsAny(id,
                "wire", "relaycomponent", "orcomponent", "andcomponent", "notcomponent",
                "memorycomponent", "signalcheckcomponent", "waterdetector", "motiondetector",
                "button", "lever", "switch"))
            {
                // Electrical/building Utility is not a survival consumable. Structural
                // count changes are not trustworthy consumption signals, and the
                // legacy fallback must never spray-buy one reserve per SKU.
                // Explicit manual targets still bypass this automatic zero.
                return 0;
            }

            if (ContainsAny(id,
                "wrench", "screwdriver", "weldingtool", "plasmacutter", "crowbar",
                "toolbelt", "toolbox", "divingsuit", "divingmask", "goggles", "uniform",
                "helmet", "healthscanner", "underwaterscooter"))
            {
                return 8;
            }

            return 8;
        }

        private static double GetCriticality(ItemPrefab prefab)
        {
            string id = NormalizeId(prefab?.Identifier.ToString());
            if (ContainsAny(id,
                "oxygentank", "weldingfueltank", "fuelrod", "batterycell",
                "antibleeding", "antibloodloss", "stabilozine", "antibiotic", "antidama",
                "calyxanide", "bloodpack", "saline"))
            {
                return 6.0;
            }

            if (ContainsAny(id, "ammobox", "ammo", "round", "shell", "bolt", "harpoon"))
            {
                return 5.0;
            }

            if (BulkMaterials.Contains(id)) { return 3.0; }

            if (ContainsAny(id, "wrench", "screwdriver", "weldingtool", "plasmacutter", "divingsuit"))
            {
                return 2.5;
            }

            return 1.0;
        }

        private int ComputeAdaptiveTarget(ItemPrefab prefab, LearningRecord record)
        {
            int baseTarget = TradeItemClassifier.Classify(prefab).BaseTarget;
            return ComputeAdaptiveTarget(prefab, record, baseTarget);
        }

        private int ComputeAdaptiveTarget(ItemPrefab prefab, LearningRecord record, int baseTarget)
        {
            baseTarget = Math.Max(0, baseTarget);

            if (record.ManualTarget >= 0)
            {
                record.LearnedTarget = Math.Clamp(record.ManualTarget, 0, MaxManualTarget);
                return record.LearnedTarget;
            }

            TradeItemClassification classification = TradeItemClassifier.Classify(prefab);
            if (!classification.AdaptiveConsumptionLearningEnabled)
            {
                // Utility/building components still keep a small static reserve, but
                // structural loading/unloading can never inflate that reserve.
                record.LearnedTarget = baseTarget;
                return baseTarget;
            }

            double depletionBoost = Math.Min(3.0, record.DepletionScore) * Math.Max(2.0, baseTarget * 0.20);
            int raw = baseTarget + (int)Math.Ceiling(
                record.EmaUse * 2.20 +
                record.PeakUse * 0.80 +
                depletionBoost);

            raw = Math.Clamp(raw, baseTarget, MaxAdaptiveTarget);

            int previous = record.LearnedTarget > 0 ? record.LearnedTarget : baseTarget;

            // Rise immediately when real usage spikes; fall slowly so a temporary quiet
            // route does not erase an established combat/logistics preference.
            int next = raw >= previous
                ? raw
                : Math.Max(raw, (int)Math.Ceiling(previous * 0.90));

            record.LearnedTarget = Math.Clamp(next, baseTarget, MaxAdaptiveTarget);
            return record.LearnedTarget;
        }

        private static bool IsV192PortableLogisticsItem(Item item)
        {
            if (item?.Prefab == null || item.Removed) { return false; }

            // Anything inside a real inventory is portable stock by definition.
            if (item.ParentInventory != null) { return true; }

            // Connected wires are part of the submarine installation, not spare wire.
            try
            {
                Wire wire = item.GetComponent<Wire>();
                if (wire?.Connections != null && wire.Connections.Any(c => c != null))
                {
                    return false;
                }
            }
            catch { }

            // Detachable/loose handheld items on the floor count as stock.
            // Attached lights, detectors, panels, etc. do not.
            try
            {
                Holdable holdable = item.GetComponent<Holdable>();
                if (holdable != null)
                {
                    if (holdable.Attached || holdable.IsAttached) { return false; }
                    return holdable.CanBePicked;
                }
            }
            catch { }

            return false;
        }

        private static List<Character> GetV192CrewCharacters()
        {
            try
            {
                IEnumerable<Character> crew = GameMain.GameSession?.CrewManager?.GetCharacters();
                if (crew != null)
                {
                    List<Character> liveCrew = crew
                        .Where(c => c != null && !c.IsDead)
                        .Distinct()
                        .ToList();
                    if (liveCrew.Count > 0) { return liveCrew; }
                }
            }
            catch { }

            // Fail closed to the controlled character only. Never fall back to all
            // Team1 characters: outpost/friendly NPC inventories are not player stock
            // and can respawn differently across save/reload.
            Character controlled = Character.Controlled;
            if (controlled != null && !controlled.IsDead)
            {
                return new List<Character> { controlled };
            }
            return new List<Character>();
        }

        private static int GetV192CrewCount()
            => Math.Max(1, GetV192CrewCharacters().Count);
        private static List<Item> GetV192LogisticsInventoryItems()
        {
            var result = new List<Item>();
            var seen = new HashSet<Item>();

            void Add(Item item)
            {
                if (item?.Prefab == null || !seen.Add(item)) { return; }

                // Do not treat spent ammo boxes/magazines as usable logistics stock.
                // Keep them in the physical-entity budget, but exclude them from demand.
                try
                {
                    TradeItemClassification c = TradeItemClassifier.Classify(item.Prefab);
                    if (c.SupplyKind == QYZ.QuickBuyAll.V16.SupplyKind.Ammo && item.ConditionPercentage <= 0.5f)
                    {
                        return;
                    }
                }
                catch { }
                result.Add(item);
            }

            void AddInventory(Inventory inventory)
            {
                if (inventory == null) { return; }
                foreach (Item item in inventory.AllItems ?? Enumerable.Empty<Item>())
                {
                    Add(item);
                    try
                    {
                        if (item?.OwnInventory != null)
                        {
                            AddInventory(item.OwnInventory);
                        }
                    }
                    catch { }
                }
            }

            Submarine mainSub = Submarine.MainSub;
            if (mainSub != null)
            {
                foreach (Item item in mainSub.GetItems(alsoFromConnectedSubs: true))
                {
                    if (IsV192PortableLogisticsItem(item)) { Add(item); }
                }
            }

            // Crew-carried supplies and equipped portable gear are part of usable stock.
            foreach (Character character in GetV192CrewCharacters())
            {
                if (character == null || character.IsDead ||
                    character.TeamID != CharacterTeamType.Team1)
                {
                    continue;
                }
                AddInventory(character.Inventory);
            }

            return result;
        }

        private static IOStorageVirtualStockSnapshot GetV192VirtualStockSnapshot(
            IEnumerable<Item> logisticsItems = null)
        {
            try
            {
                var allowedOwners = new HashSet<Item>();
                Submarine mainSub = Submarine.MainSub;
                if (mainSub != null)
                {
                    foreach (Item item in mainSub.GetItems(alsoFromConnectedSubs: true))
                    {
                        if (item != null && !item.Removed) { allowedOwners.Add(item); }
                    }
                }

                foreach (Item item in logisticsItems ?? Enumerable.Empty<Item>())
                {
                    if (item != null && !item.Removed) { allowedOwners.Add(item); }
                }

                return IOStorageVirtualStockReader.Read(allowedOwners);
            }
            catch
            {
                return new IOStorageVirtualStockSnapshot
                {
                    Detected = IOStorageVirtualStockReader.IsProviderDetected(),
                    Available = false,
                    Complete = false,
                    ReflectionFailures = 1
                };
            }
        }

        private static Dictionary<string, int> GetCurrentSubCounts(
            out int totalItems,
            out int managedBuyableItems)
            => GetCurrentSubCounts(
                out totalItems,
                out managedBuyableItems,
                out _);

        private static Dictionary<string, int> GetCurrentSubCounts(
            out int totalItems,
            out int managedBuyableItems,
            out IOStorageVirtualStockSnapshot virtualStock)
        {
            var counts = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

            // Keep the performance guard tied to the real submarine entity burden.
            // Stock accounting is deliberately narrower and counts only portable
            // logistics inventory, so installed wires/relays/fixtures do not pretend
            // to be spare stock.
            totalItems = Submarine.MainSub?.GetItems(alsoFromConnectedSubs: true)
                .Count(i => i?.Prefab != null) ?? 0;
            managedBuyableItems = 0;

            var effectiveCounts =
                new Dictionary<string, double>(StringComparer.OrdinalIgnoreCase);

            List<Item> logisticsItems = GetV192LogisticsInventoryItems();
            foreach (Item item in logisticsItems)
            {
                if (item?.Prefab == null) { continue; }

                string id = NormalizeId(item.Prefab.Identifier.ToString());
                double contribution = 1.0;

                try
                {
                    TradeItemClassification classification =
                        TradeItemClassifier.Classify(item.Prefab);
                    if (classification.SupplyKind == QYZ.QuickBuyAll.V16.SupplyKind.Critical)
                    {
                        contribution =
                            AmmoReservePolicy.GetConditionBasedCriticalEquivalent(item);
                    }
                }
                catch { }

                if (contribution > 0.0001)
                {
                    if (effectiveCounts.TryGetValue(id, out double old))
                        effectiveCounts[id] = old + contribution;
                    else
                        effectiveCounts[id] = contribution;
                }

                try
                {
                    // This remains a PHYSICAL-entity count for pressure/anomaly guards.
                    if (item.Prefab.CanCharacterBuy()) { managedBuyableItems++; }
                }
                catch
                {
                    // A malformed modded prefab should not break the entire restock pass.
                }
            }

            // IO Storage deliberately collapses large inventories into virtual
            // slot counts. Add those logical units back into QBA stock accounting,
            // while keeping totalItems/managedBuyableItems physical-only so the
            // entity-performance headroom still measures real world objects.
            virtualStock = GetV192VirtualStockSnapshot(logisticsItems);
            if (virtualStock.Available)
            {
                var prefabsById =
                    new Dictionary<string, ItemPrefab>(
                        StringComparer.OrdinalIgnoreCase);
                foreach (ItemPrefab prefab in ItemPrefab.Prefabs)
                {
                    if (prefab == null) { continue; }
                    string prefabId = NormalizeId(prefab.Identifier.ToString());
                    if (prefabId.Length > 0 && !prefabsById.ContainsKey(prefabId))
                    {
                        prefabsById[prefabId] = prefab;
                    }
                }

                foreach (IOStorageVirtualStockEntry entry in virtualStock.Entries)
                {
                    if (entry == null || entry.Count <= 0) { continue; }
                    string id = NormalizeId(entry.Identifier);
                    if (id.Length == 0) { continue; }

                    double perUnit = 1.0;
                    if (prefabsById.TryGetValue(id, out ItemPrefab prefab))
                    {
                        try
                        {
                            TradeItemClassification classification =
                                TradeItemClassifier.Classify(prefab);
                            perUnit =
                                classification.SupplyKind ==
                                    QYZ.QuickBuyAll.V16.SupplyKind.Ammo
                                ? AmmoReservePolicy.GetVirtualPublicSpareEquivalent(
                                    prefab,
                                    entry.ConditionPercentage,
                                    entry.Owner)
                                : AmmoReservePolicy.GetConditionBasedCriticalEquivalent(
                                    prefab,
                                    entry.ConditionPercentage);
                        }
                        catch { perUnit = 1.0; }
                    }

                    double contribution = QYZ.QuickBuyAll.V18.VirtualStockPlanningPolicy.EffectiveUnits(entry.Count, perUnit);
                    if (contribution <= 0.0001) { continue; }

                    if (effectiveCounts.TryGetValue(id, out double old))
                        effectiveCounts[id] = old + contribution;
                    else
                        effectiveCounts[id] = contribution;
                }
            }

            foreach (KeyValuePair<string, double> pair in effectiveCounts)
            {
                counts[pair.Key] =
                    QYZ.QuickBuyAll.V18.VirtualStockPlanningPolicy
                        .SaturatingNonNegativeInt(pair.Value);
            }

            return counts;
        }

        private static Dictionary<string, int> GetPendingCounts(
            Location location,
            CargoManager cargo,
            out int totalPending)
        {
            totalPending = 0;
            if (location?.Stores == null || cargo == null)
            {
                return new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            }

            // CargoManager.PurchasedItems is the authoritative pending-delivery
            // ledger. Do not derive it from the merchant's current Stock: stores
            // may refresh or remove a SKU after purchase while the cargo is still
            // legitimately queued for the next round.
            var entries = new List<QYZ.QuickBuyAll.V17.PendingPurchaseEntry>();
            foreach (var store in location.Stores.Values)
            {
                if (store == null) { continue; }
                foreach (PurchasedItem purchase in
                    cargo.GetPurchasedItems(store) ?? new List<PurchasedItem>())
                {
                    if (purchase?.ItemPrefab == null) { continue; }
                    entries.Add(new QYZ.QuickBuyAll.V17.PendingPurchaseEntry
                    {
                        ItemId = purchase.ItemPrefab.Identifier.ToString(),
                        Quantity = purchase.Quantity,
                        Delivered = purchase.Delivered
                    });
                }
            }

            return QYZ.QuickBuyAll.V17.PendingPurchasePolicy.BuildCounts(
                entries,
                out totalPending);
        }

        private QYZ.QuickBuyAll.V17.BuyCrateReservations GetBuyCrateReservations(
            Location location,
            CargoManager cargo)
        {
            var entries = new List<QYZ.QuickBuyAll.V17.BuyCrateReservationEntry>();
            if (location?.Stores == null || cargo == null)
            {
                return QYZ.QuickBuyAll.V17.BuyCrateReservationPolicy.Build(entries);
            }

            foreach (Location.StoreInfo store in location.Stores.Values.Where(s => s != null))
            {
                foreach (PurchasedItem cartItem in
                    cargo.GetBuyCrateItems(store) ?? new List<PurchasedItem>())
                {
                    ItemPrefab prefab = cartItem?.ItemPrefab;
                    if (prefab == null || cartItem.Quantity <= 0) { continue; }
                    if (!IsPurchasable(store, prefab, out PriceInfo priceInfo)) { continue; }

                    PurchasedItem stockItem = store.Stock?.FirstOrDefault(
                        item => item?.ItemPrefab == prefab);
                    int stockQuantity = Math.Max(0, stockItem?.Quantity ?? 0);
                    int alreadyPurchased = Math.Max(
                        cargo.GetPurchasedItemCount(store, prefab),
                        GetV17StationPurchased(
                            store,
                            NormalizeId(prefab.Identifier.ToString())));
                    int maxAvailable = Math.Max(0, stockQuantity - alreadyPurchased);
                    int unitPrice = store.GetAdjustedItemBuyPrice(
                        prefab,
                        priceInfo: priceInfo);

                    entries.Add(new QYZ.QuickBuyAll.V17.BuyCrateReservationEntry
                    {
                        StoreKey = store.Identifier.ToString(),
                        ItemId = prefab.Identifier.ToString(),
                        Quantity = cartItem.Quantity,
                        MaxAvailable = maxAvailable,
                        UnitPrice = unitPrice,
                        Eligible = true
                    });
                }
            }

            return QYZ.QuickBuyAll.V17.BuyCrateReservationPolicy.Build(entries);
        }

        private HashSet<string> GetAdaptiveConsumptionLearningIds()
        {
            if (adaptiveConsumptionLearningIds != null)
            {
                return adaptiveConsumptionLearningIds;
            }

            var result = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (ItemPrefab prefab in ItemPrefab.Prefabs)
            {
                if (prefab == null) { continue; }
                TradeItemClassification classification = TradeItemClassifier.Classify(prefab);
                if (!classification.AdaptiveConsumptionLearningEnabled) { continue; }
                result.Add(NormalizeId(prefab.Identifier.ToString()));
            }

            // Never freeze an empty set just because a host called us before the
            // content registry was ready. A later real restock will retry.
            if (result.Count > 0)
            {
                adaptiveConsumptionLearningIds = result;
                return adaptiveConsumptionLearningIds;
            }
            return result;
        }

        private void ObserveConsumption(
            Dictionary<string, int> onboard,
            Dictionary<string, int> pending,
            int totalItems,
            int managedItems,
            int pendingItems)
        {
            int effectiveManaged = managedItems + pendingItems;
            if (state.LastManagedItems >= 0)
            {
                int globalDrop = state.LastManagedItems - effectiveManaged;
                int anomalyThreshold = Math.Max(500, (int)Math.Ceiling(state.LastManagedItems * 0.25));
                if (globalDrop >= anomalyThreshold)
                {
                    // Mass cleanup, submarine swap or bulk transfer: rebuild the baseline,
                    // do not mislearn it as extraordinary consumption.
                    return;
                }
            }

            HashSet<string> learnableIds = GetAdaptiveConsumptionLearningIds();
            var keys = new HashSet<string>(state.Items.Keys, StringComparer.OrdinalIgnoreCase);
            foreach (string key in onboard.Keys) { keys.Add(key); }
            foreach (string key in pending.Keys) { keys.Add(key); }

            var classifications = new Dictionary<string, TradeItemClassification>(
                StringComparer.OrdinalIgnoreCase);
            try
            {
                foreach (ItemPrefab prefab in ItemPrefab.Prefabs)
                {
                    if (prefab == null) { continue; }
                    string id = NormalizeId(prefab.Identifier.ToString());
                    if (string.IsNullOrWhiteSpace(id) || classifications.ContainsKey(id)) { continue; }
                    classifications[id] = TradeItemClassifier.Classify(prefab);
                }
            }
            catch { }

            int crewCount = GetV192CrewCount();
            var decisions = new Dictionary<string, ConsumptionObservationDecision>(
                StringComparer.OrdinalIgnoreCase);
            var quarantined = new List<string>();

            foreach (string id in keys)
            {
                if (!learnableIds.Contains(id)) { continue; }

                LearningRecord record = GetLearning(id);
                if (record.LastEffectiveCount < 0) { continue; }

                int current = GetCount(onboard, id) + GetCount(pending, id);
                if (current >= record.LastEffectiveCount) { continue; }

                classifications.TryGetValue(id, out TradeItemClassification classification);
                ConsumptionObservationDecision decision =
                    ConsumptionObservationPolicy.Evaluate(
                        classification,
                        record.LastEffectiveCount,
                        current,
                        crewCount);
                decisions[id] = decision;

                if (decision.Quarantined)
                {
                    quarantined.Add(
                        $"{id} drop={decision.RawDrop:N0}>credible={decision.CredibleLimit:N0}");
                }
            }

            bool meaningfulCycle = decisions.Values.Any(d => d.AcceptedUse > 0);

            if (quarantined.Count > 0)
            {
                string sample = string.Join(", ", quarantined.Take(4));
                string more = quarantined.Count > 4 ? $" (+{quarantined.Count - 4} more)" : "";
                consoleService?.AddWarning(
                    "Quick Buy All: ignored implausible single-item inventory discontinuity; " +
                    "rebasing without learning it as consumption: " + sample + more);
            }

            // Repeated F8 presses at the same station do not decay the model.
            // A cycle containing only quarantined discontinuities also does not decay:
            // CommitExpectedCounts will rebuild the baseline after planning.
            if (!meaningfulCycle) { return; }

            foreach (string id in keys)
            {
                if (!learnableIds.Contains(id)) { continue; }

                LearningRecord record = GetLearning(id);
                int current = GetCount(onboard, id) + GetCount(pending, id);

                if (record.LastEffectiveCount < 0)
                {
                    continue;
                }

                if (decisions.TryGetValue(id, out ConsumptionObservationDecision decision) &&
                    decision.Quarantined)
                {
                    record.LastSeenUtc = DateTime.UtcNow.ToString("O");
                    continue;
                }

                int used = decisions.TryGetValue(id, out decision)
                    ? decision.AcceptedUse
                    : 0;

                if (used > 0)
                {
                    record.EmaUse = record.Observations == 0
                        ? used
                        : record.EmaUse * 0.55 + used * 0.45;

                    record.PeakUse = Math.Max(used, record.PeakUse * 0.85);

                    double depletionRatio = record.LastEffectiveCount <= 0
                        ? 0.0
                        : 1.0 - (double)current / record.LastEffectiveCount;

                    record.DepletionScore = Math.Min(
                        10.0,
                        record.DepletionScore * 0.82 + (depletionRatio >= 0.60 ? 1.0 : 0.25));

                    record.TotalObservedUse += used;
                }
                else
                {
                    record.EmaUse *= 0.92;
                    record.PeakUse *= 0.90;
                    record.DepletionScore *= 0.85;
                }

                record.Observations++;
                record.LastSeenUtc = DateTime.UtcNow.ToString("O");
            }
        }

        private void CommitExpectedCounts(
            Dictionary<string, int> onboard,
            Dictionary<string, int> pending,
            Dictionary<string, int> planned,
            int totalItems,
            int managedItems,
            int pendingItems)
        {
            HashSet<string> learnableIds = GetAdaptiveConsumptionLearningIds();
            var keys = new HashSet<string>(state.Items.Keys, StringComparer.OrdinalIgnoreCase);
            foreach (string key in onboard.Keys) { keys.Add(key); }
            foreach (string key in pending.Keys) { keys.Add(key); }
            foreach (string key in planned.Keys) { keys.Add(key); }

            foreach (string id in keys)
            {
                var record = GetLearning(id);
                if (learnableIds.Contains(id))
                {
                    record.LastEffectiveCount =
                        GetCount(onboard, id) +
                        GetCount(pending, id) +
                        GetCount(planned, id);
                }
                else
                {
                    // Never carry a structural/utility baseline across rounds or
                    // station loads; those count changes are not consumption.
                    record.LastEffectiveCount = -1;
                }
                record.LastSeenUtc = DateTime.UtcNow.ToString("O");
            }

            int plannedTotal = planned.Values.Sum();
            state.LastTotalItems = totalItems + pendingItems + plannedTotal;
            state.LastManagedItems = managedItems + pendingItems + plannedTotal;
            SaveState();
        }

        private bool IsPurchasable(Location.StoreInfo store, ItemPrefab prefab, out PriceInfo priceInfo)
        {
            priceInfo = null;
            if (store == null || prefab == null) { return false; }

            bool canBeBoughtFromStore = prefab.CanBeBoughtFrom(store, out priceInfo);
            bool canCharacterBuy = canBeBoughtFromStore && prefab.CanCharacterBuy();

            bool reputationMet = true;
            if (canBeBoughtFromStore &&
                canCharacterBuy &&
                reputationRequirementsMetMethod != null)
            {
                var faction = store.GetMerchantOrLocationFactionIdentifier();
                reputationMet = (bool)reputationRequirementsMetMethod.Invoke(
                    null, new object[] { priceInfo, faction });
            }

            bool requiresUnlock =
                canBeBoughtFromStore &&
                prefab.DefaultPrice.RequiresUnlock;
            bool hasUnlockedStoreItem =
                !requiresUnlock ||
                CargoManager.HasUnlockedStoreItem(prefab);

            return QYZ.QuickBuyAll.V17.PurchaseEligibilityPolicy.IsEligible(
                canBeBoughtFromStore,
                canCharacterBuy,
                reputationMet,
                requiresUnlock,
                hasUnlockedStoreItem);
        }

        private List<Need> BuildNeeds(
            Location location,
            CargoManager cargo,
            Dictionary<string, int> onboard,
            Dictionary<string, int> pending,
            QYZ.QuickBuyAll.V17.BuyCrateReservations cartReservations,
            Location.StoreInfo onlyStore = null)
        {
            var byId = new Dictionary<string, Need>(StringComparer.OrdinalIgnoreCase);
            IEnumerable<Location.StoreInfo> stores = onlyStore != null
                ? new[] { onlyStore }
                : location.Stores.Values.Where(s => s != null);

            foreach (var store in stores)
            {
                if (store == null) { continue; }

                foreach (var stockItem in store.Stock)
                {
                    ItemPrefab prefab = stockItem?.ItemPrefab;
                    if (prefab == null || stockItem.Quantity <= 0) { continue; }
                    if (!IsPurchasable(store, prefab, out var priceInfo)) { continue; }

                    string id = NormalizeId(prefab.Identifier.ToString());
                    int nativePurchased = cargo.GetPurchasedItemCount(store, prefab);
                    int ledgerPurchased = GetV17StationPurchased(store, id);
                    int alreadyPurchased = Math.Max(nativePurchased, ledgerPurchased);
                    int cartReserved = cartReservations?.GetStoreItemQuantity(
                        store.Identifier.ToString(),
                        id) ?? 0;
                    int available = Math.Max(
                        0,
                        stockItem.Quantity - alreadyPurchased - cartReserved);
                    if (available <= 0) { continue; }
                    if (!byId.TryGetValue(id, out var need))
                    {
                        var learning = GetLearning(id);
                        TradeItemClassification classification = TradeItemClassifier.Classify(prefab);
                        int baseTarget = classification.BaseTarget;
                        int target = classification.AutoBuyEnabled || learning.ManualTarget > 0
                            ? ComputeAdaptiveTarget(prefab, learning, baseTarget)
                            : 0;
                        int current = GetCount(onboard, id) + GetCount(pending, id);

                        need = new Need
                        {
                            Id = id,
                            Prefab = prefab,
                            Learning = learning,
                            Current = current,
                            BaseTarget = baseTarget,
                            Target = target
                        };

                        double baseShortage = Math.Max(0, baseTarget - current) / (double)Math.Max(1, baseTarget);
                        need.BaseScore =
                            classification.Criticality +
                            baseShortage * 4.0 +
                            learning.EmaUse / Math.Max(1.0, baseTarget);

                        double adaptiveShortage = Math.Max(0, target - current) / (double)Math.Max(1, target);
                        need.AdaptiveScore =
                            adaptiveShortage * 5.0 +
                            learning.EmaUse / Math.Max(1.0, baseTarget) * 2.0 +
                            learning.PeakUse / Math.Max(1.0, baseTarget) +
                            learning.DepletionScore * 0.5 +
                            classification.Criticality * 0.25;

                        byId[id] = need;
                    }

                    int adjustedPrice = store.GetAdjustedItemBuyPrice(prefab, priceInfo: priceInfo);
                    if (adjustedPrice < 0) { continue; }

                    need.Offers.Add(new Offer
                    {
                        Store = store,
                        Prefab = prefab,
                        Id = id,
                        UnitPrice = adjustedPrice,
                        Available = available
                    });
                }
            }

            foreach (var need in byId.Values)
            {
                need.Offers.Sort((a, b) => a.UnitPrice.CompareTo(b.UnitPrice));
            }

            return byId.Values
                .Where(n => n != null && n.Offers.Count > 0)
                .ToList();
        }

        private static PurchaseBucket GetBucket(
            Dictionary<Location.StoreInfo, PurchaseBucket> buckets,
            Location.StoreInfo store)
        {
            if (!buckets.TryGetValue(store, out var bucket))
            {
                bucket = new PurchaseBucket { Store = store };
                buckets[store] = bucket;
            }
            return bucket;
        }

        private static void AddPurchase(
            Dictionary<Location.StoreInfo, PurchaseBucket> buckets,
            Location.StoreInfo store,
            ItemPrefab prefab,
            int quantity)
        {
            if (quantity <= 0) { return; }
            var bucket = GetBucket(buckets, store);
            if (bucket.Quantities.TryGetValue(prefab, out int old))
            {
                bucket.Quantities[prefab] = old + quantity;
            }
            else
            {
                bucket.Quantities[prefab] = quantity;
            }
        }

        private static int AllocateNeed(
            Need need,
            int desired,
            Dictionary<Location.StoreInfo, PurchaseBucket> buckets,
            ref int capacityBudget,
            ref long moneyBudget,
            Dictionary<string, int> planned)
        {
            if (desired <= 0 || capacityBudget <= 0) { return 0; }

            int allocated = 0;

            foreach (var offer in need.Offers)
            {
                if (desired <= 0 || capacityBudget <= 0) { break; }
                if (offer.Available <= 0) { continue; }

                int affordable = QYZ.QuickBuyAll.V16.SmartBuyPolicy.MaxAffordableQuantity(
                    moneyBudget,
                    offer.UnitPrice,
                    desired);

                int quantity = Math.Min(
                    affordable,
                    Math.Min(offer.Available, capacityBudget));

                if (quantity <= 0) { continue; }

                AddPurchase(buckets, offer.Store, offer.Prefab, quantity);
                offer.Available -= quantity;
                desired -= quantity;
                allocated += quantity;
                capacityBudget -= quantity;
                moneyBudget -= (long)offer.UnitPrice * quantity;
                need.Planned += quantity;
                Increment(planned, need.Id, quantity);
            }

            return allocated;
        }

        private int ComputeHeadroom(
            int totalItems,
            int managedBuyableItems,
            int pendingItems,
            int cartReservedItems = 0)
        {
            // v1.8.1 derives the hard line from the actual submarine: unavoidable
            // structural entities + fixed main-container storage, capped by a
            // performance safety rail. Pending deliveries consume future headroom.
            EntityBudgetProfile budget = GetV18CurrentEntityBudgetProfile(totalItems);
            int totalHeadroom =
                budget.Hard - totalItems - pendingItems - Math.Max(0, cartReservedItems);
            return Math.Max(0, totalHeadroom);
        }

        private bool TryCreateContext(
            out CampaignMode campaign,
            out Location location,
            out CargoManager cargo,
            out Dictionary<string, int> onboard,
            out Dictionary<string, int> pending,
            out QYZ.QuickBuyAll.V17.BuyCrateReservations cartReservations,
            out IOStorageVirtualStockSnapshot virtualStock,
            out int totalItems,
            out int managedItems,
            out int pendingItems,
            out int headroom)
        {
            campaign = GameMain.GameSession?.Campaign;
            location = campaign?.Map?.CurrentLocation;
            cargo = campaign?.CargoManager;
            onboard = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            pending = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            cartReservations = new QYZ.QuickBuyAll.V17.BuyCrateReservations();
            virtualStock = new IOStorageVirtualStockSnapshot();
            totalItems = 0;
            managedItems = 0;
            pendingItems = 0;
            headroom = 0;

            EnsureLearningStateSanitizedForCurrentContent();

            if (campaign == null || location == null || cargo == null)
            {
                consoleService.AddWarning("No active campaign station.");
                return false;
            }

            if (location.Stores == null || location.Stores.Count == 0)
            {
                consoleService.AddWarning("This station has no stores.");
                return false;
            }

            PrepareV17StationPurchaseLedger(location);

            onboard = GetCurrentSubCounts(
                out totalItems,
                out managedItems,
                out virtualStock);
            if (QYZ.QuickBuyAll.V18.VirtualStockPlanningPolicy.ShouldDeferAutoMutation(
                    virtualStock.Detected,
                    virtualStock.Complete))
            {
                consoleService.AddWarning(
                    "Quick Buy deferred this pass: IO Storage is present but the virtual-stock snapshot was incomplete " +
                    $"(scope manager read failures={virtualStock.ScopeManagerReadFailures}, reflection failures={virtualStock.ReflectionFailures}). " +
                    "No purchase/sale mutation was issued; retry on the next pass.");
                return false;
            }

            pending = GetPendingCounts(location, cargo, out pendingItems);
            cartReservations = GetBuyCrateReservations(location, cargo);

            ObserveConsumption(onboard, pending, totalItems, managedItems, pendingItems);
            headroom = ComputeHeadroom(
                totalItems,
                managedItems,
                pendingItems,
                cartReservations.TotalQuantity);

            if (headroom <= 0)
            {
                CommitExpectedCounts(
                    onboard,
                    pending,
                    new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase),
                    totalItems,
                    managedItems,
                    pendingItems);
                EntityBudgetProfile budget = GetV18CurrentEntityBudgetProfile(totalItems);
                consoleService.AddWarning(
                    $"Logistics purchase blocked by the dynamic hard guardrail. " +
                    $"Physical items: {totalItems:N0}/{budget.Hard:N0}; pending deliveries: {pendingItems:N0}; " +
                    $"manual cart reserved: {cartReservations.TotalQuantity:N0}; " +
                    $"structure={budget.StructuralBaseline:N0}, fixed storage={budget.FixedStorageSlots:N0} slots. " +
                    $"Use buylogpreview to see compression/deconstruction/sale recommendations.");
                return false;
            }

            return true;
        }

        private void ExecuteAdaptiveRestock(Location.StoreInfo onlyStore)
        {
            if (!TryCreateContext(
                out var campaign,
                out var location,
                out var cargo,
                out var onboard,
                out var pending,
                out var cartReservations,
                out _,
                out int totalItems,
                out int managedItems,
                out int pendingItems,
                out int headroom))
            {
                return;
            }

            Dictionary<string, int> futureReserved =
                QYZ.QuickBuyAll.V17.BuyCrateReservationPolicy.MergeWithPending(
                    pending,
                    cartReservations);
            var needs = BuildNeeds(
                location,
                cargo,
                onboard,
                futureReserved,
                cartReservations,
                onlyStore);
            var planned = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            var buckets = new Dictionary<Location.StoreInfo, PurchaseBucket>();

            int startingHeadroom = headroom;
            long startingBalance = campaign.GetBalance();
            long moneyBudget = Math.Max(
                0L,
                startingBalance - Math.Max(0L, cartReservations.ReservedCost));

            // Phase 1: protect baseline survival/logistics stock for every available product.
            foreach (var need in needs
                .Where(n => n.Current < n.BaseTarget)
                .OrderByDescending(n => n.BaseScore))
            {
                int desired = Math.Max(0, need.BaseTarget - need.Current - need.Planned);
                AllocateNeed(need, desired, buckets, ref headroom, ref moneyBudget, planned);
                if (headroom <= 0) { break; }
            }

            // Phase 2: learned preference. High-use categories get the remaining capacity,
            // so a player who burns huge quantities of one ammo/medicine can legitimately
            // end up with a very large target.
            if (headroom > 0)
            {
                foreach (var need in needs
                    .Where(n => n.Current + n.Planned < n.Target)
                    .OrderByDescending(n => n.AdaptiveScore))
                {
                    int desired = Math.Max(0, need.Target - need.Current - need.Planned);
                    AllocateNeed(need, desired, buckets, ref headroom, ref moneyBudget, planned);
                    if (headroom <= 0) { break; }
                }
            }

            int totalPlanned = planned.Values.Sum();
            if (totalPlanned <= 0)
            {
                CommitExpectedCounts(onboard, pending, planned, totalItems, managedItems, pendingItems);
                EntityBudgetProfile budget = GetV18CurrentEntityBudgetProfile(totalItems);
                consoleService.NewMessage(
                    $"Adaptive stock already satisfied. Physical: {totalItems:N0}/{budget.Hard:N0}; " +
                    $"dynamic budget {budget.Soft:N0}/{budget.Warning:N0}/{budget.Hard:N0}; " +
                    $"buyable: {managedItems:N0} (legacy diagnostic); pending: {pendingItems:N0}; " +
                    $"manual cart: {cartReservations.TotalQuantity:N0} / {cartReservations.ReservedCost:N0} Mk reserved; " +
                    $"headroom: {startingHeadroom:N0}.",
                    Color.LightGray);
                return;
            }

            int acceptedTotal = SubmitPurchaseBuckets(
                cargo,
                buckets,
                planned,
                ref headroom);

            bool canPersistLocalReceiptState =
                QYZ.QuickBuyAll.V17.PurchaseReceiptPolicy.CanPersistLocalReceiptState(GameMain.IsSingleplayer);
            if (canPersistLocalReceiptState && acceptedTotal > 0)
            {
                MarkV17StationRestockExecuted();
            }
            Dictionary<string, int> committedPlanned = canPersistLocalReceiptState
                ? planned
                : new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            CommitExpectedCounts(onboard, pending, committedPlanned, totalItems, managedItems, pendingItems);

            long spent = Math.Max(0L, startingBalance - campaign.GetBalance());
            totalPlanned = acceptedTotal;
            int productTypes = planned.Count(p => p.Value > 0);

            var top = needs
                .Where(n => n.Planned > 0)
                .OrderByDescending(n => n.Planned)
                .Take(4)
                .Select(n => $"{n.Id} +{n.Planned} -> target {n.Target}")
                .ToArray();

            string topText = top.Length > 0 ? " Top: " + string.Join("; ", top) : string.Empty;

            consoleService.NewMessage(
                $"Adaptive restock complete: {totalPlanned:N0} items / {productTypes:N0} product types, " +
                $"{buckets.Count:N0} stores, {spent:N0} Mk. " +
                $"Capacity used {startingHeadroom - headroom:N0}/{startingHeadroom:N0}.{topText}",
                Color.LightGreen);
        }

        private void SmartRestockStation()
        {
            try
            {
                ExecuteV17Restock(null);
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("Quick Buy All v1.8 station restock failed.", ex);
            }
        }

        private void SmartRestockCurrentStore()
        {
            try
            {
                var campaign = GameMain.GameSession?.Campaign;
                if (campaign == null)
                {
                    consoleService.AddWarning("No active campaign.");
                    return;
                }

                var storeUi = campaign.CampaignUI?.Store;
                if (storeUi == null)
                {
                    consoleService.AddWarning("Open a merchant store first.");
                    return;
                }

                var store = activeStoreProperty?.GetValue(storeUi) as Location.StoreInfo;
                if (store == null)
                {
                    consoleService.AddWarning("No merchant is currently selected.");
                    return;
                }

                ExecuteV17Restock(store);
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("Quick Buy All v1.8 current-store restock failed.", ex);
            }
        }

        private void ShowStockStatus()
        {
            try
            {
                var campaign = GameMain.GameSession?.Campaign;
                var location = campaign?.Map?.CurrentLocation;
                if (campaign == null || location == null)
                {
                    consoleService.AddWarning("No active campaign station.");
                    return;
                }

                var onboard = GetCurrentSubCounts(out int totalItems, out int managedItems);
                var pending = GetPendingCounts(location, campaign.CargoManager, out int pendingItems);
                var cartReservations = GetBuyCrateReservations(location, campaign.CargoManager);
                int headroom = ComputeHeadroom(
                    totalItems,
                    managedItems,
                    pendingItems,
                    cartReservations.TotalQuantity);

                var learned = state.Items
                    .Where(p => p.Value != null && (p.Value.EmaUse > 0.1 || p.Value.ManualTarget >= 0))
                    .OrderByDescending(p => p.Value.ManualTarget >= 0 ? p.Value.ManualTarget : p.Value.LearnedTarget)
                    .Take(5)
                    .Select(p =>
                        $"{p.Key}: target {(p.Value.ManualTarget >= 0 ? p.Value.ManualTarget : p.Value.LearnedTarget)}, " +
                        $"use {p.Value.EmaUse:F1}/cycle")
                    .ToArray();

                string learnedText = learned.Length > 0
                    ? " Learned: " + string.Join("; ", learned)
                    : " Learning profile is still warming up.";

                EntityBudgetProfile budget = GetV18CurrentEntityBudgetProfile(totalItems);
                EntityPressureBand pressureBand = EntityBudgetPolicy.GetBand(
                    budget.ToPlannerOptions(totalItems));
                string pressure = pressureBand.ToString().ToUpperInvariant();
                consoleService.NewMessage(
                    $"Adaptive stock: physical {totalItems:N0}; dynamic budget " +
                    $"{budget.Soft:N0}/{budget.Warning:N0}/{budget.Hard:N0} (pressure {pressure}); " +
                    $"structure {budget.StructuralBaseline:N0}; fixed storage " +
                    $"{budget.FixedStorageContainers:N0} containers/{budget.FixedStorageSlots:N0} slots; " +
                    $"storage-cap {budget.StorageDerivedHard:N0}; performance-cap {budget.PerformanceDerivedHard:N0}; " +
                    $"buyable/manageable {managedItems:N0} (legacy diagnostic); pending {pendingItems:N0}; " +
                    $"manual cart {cartReservations.TotalQuantity:N0}/{cartReservations.ReservedCost:N0} Mk reserved; " +
                    $"purchase headroom {headroom:N0}.{learnedText}",
                    pressureBand >= QYZ.QuickBuyAll.V18.EntityPressureBand.Warning
                        ? Color.Orange
                        : Color.LightGreen);
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("Quick Buy All stock status failed.", ex);
            }
        }

        private void ShowLearningProfile()
        {
            try
            {
                var rows = state.Items
                    .Where(p => p.Value != null)
                    .OrderByDescending(p => p.Value.ManualTarget >= 0
                        ? p.Value.ManualTarget
                        : Math.Max(p.Value.LearnedTarget, (int)Math.Ceiling(p.Value.EmaUse * 3.0)))
                    .Take(12)
                    .ToList();

                if (rows.Count == 0)
                {
                    consoleService.NewMessage(
                        "Adaptive profile is empty. Use F8 after at least one real consumption cycle to start learning.",
                        Color.LightGray);
                    return;
                }

                consoleService.NewMessage("Quick Buy All adaptive profile (top 12):", Color.LightGreen);
                foreach (var pair in rows)
                {
                    var r = pair.Value;
                    string mode = r.ManualTarget >= 0 ? $"manual={r.ManualTarget}" : $"learned={r.LearnedTarget}";
                    consoleService.NewMessage(
                        $"{pair.Key}: {mode}, EMA use={r.EmaUse:F1}, peak={r.PeakUse:F1}, " +
                        $"depletion={r.DepletionScore:F2}, observed use={r.TotalObservedUse:N0}",
                        Color.LightGray);
                }
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("Quick Buy All profile display failed.", ex);
            }
        }

        private void SetManualTarget(string[] args)
        {
            try
            {
                if (args == null || args.Length < 2)
                {
                    consoleService.AddWarning("Usage: buytarget <item_identifier> <count|auto>. Use 0 to disable auto-buy.");
                    return;
                }

                string id = NormalizeId(args[0]);
                if (string.IsNullOrWhiteSpace(id))
                {
                    consoleService.AddWarning("Invalid item identifier.");
                    return;
                }

                var record = GetLearning(id);
                string value = args[1].Trim();

                if (value.Equals("auto", StringComparison.OrdinalIgnoreCase))
                {
                    record.ManualTarget = -1;
                    SaveState();
                    consoleService.NewMessage($"{id}: returned to adaptive target learning.", Color.LightGreen);
                    return;
                }

                if (!int.TryParse(value, out int target))
                {
                    consoleService.AddWarning("Target must be an integer or 'auto'.");
                    return;
                }

                target = Math.Clamp(target, 0, MaxManualTarget);
                record.ManualTarget = target;
                record.LearnedTarget = target;
                SaveState();

                consoleService.NewMessage(
                    target == 0
                        ? $"{id}: automatic purchasing disabled."
                        : $"{id}: manual target set to {target:N0}. Use 'buytarget {id} auto' to resume learning.",
                    Color.LightGreen);
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("Quick Buy All manual target update failed.", ex);
            }
        }

        private void ResetLearning()
        {
            try
            {
                state = new SmartState();
                SaveState();
                consoleService.NewMessage(
                    "Adaptive stock learning reset. Inventory and campaign save were not modified.",
                    Color.LightGreen);
            }
            catch (Exception ex)
            {
                consoleService?.ThrowError("Quick Buy All learning reset failed.", ex);
            }
        }
    }
}



