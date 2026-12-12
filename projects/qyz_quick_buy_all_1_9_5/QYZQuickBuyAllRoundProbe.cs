using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using QYZ.QuickBuyAll.V16;
using QuickBuyAllMod;
using Barotrauma;
using Barotrauma.Plugins;

[assembly: System.Reflection.AssemblyTitle("QYZ QBA Round Lifecycle Probe")]
[assembly: System.Reflection.AssemblyVersion("1.9.5.0")]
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
    private string requestedSubName = "";
    private string selectedSubName = "";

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
