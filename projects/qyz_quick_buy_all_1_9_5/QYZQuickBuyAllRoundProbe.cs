using System;
using System.Collections.Generic;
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
        WaitingForLobby1,
        WaitingForRound1,
        InRound1,
        WaitingForLobby2,
        WaitingForRound2,
        InRound2,
        WaitingForFinalLobby,
        Passed,
        Failed
    }

    private ISimpleHookService hooks;
    private bool? lastInRound;
    private readonly List<object> events = new();
    private DriverState driverState = DriverState.WaitingForLobby1;
    private float stateTime;
    private string failure = "";

    public void Init()
    {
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
                case DriverState.WaitingForLobby1:
                    if (GameMain.Server != null && IsLobby() && stateTime >= 3.0f)
                    {
                        GameMain.Server.TryStartGame();
                        SetState(DriverState.WaitingForRound1, "driver_start1", false);
                    }
                    else if (stateTime > 60.0f)
                    {
                        Fail("initial lobby not reached");
                    }
                    break;

                case DriverState.WaitingForRound1:
                    if (now)
                    {
                        SetState(DriverState.InRound1, "driver_round1_ready", true);
                    }
                    else if (stateTime > 120.0f)
                    {
                        Fail("round 1 did not start");
                    }
                    break;

                case DriverState.InRound1:
                    if (stateTime >= 12.0f)
                    {
                        GameMain.Server.EndGame(wasSaved: false);
                        SetState(DriverState.WaitingForLobby2, "driver_end1", true);
                    }
                    break;

                case DriverState.WaitingForLobby2:
                    if (!now && IsLobby() && stateTime >= 3.0f)
                    {
                        GameMain.Server.TryStartGame();
                        SetState(DriverState.WaitingForRound2, "driver_start2", false);
                    }
                    else if (stateTime > 90.0f)
                    {
                        Fail("lobby after round 1 not reached");
                    }
                    break;

                case DriverState.WaitingForRound2:
                    if (now)
                    {
                        SetState(DriverState.InRound2, "driver_round2_ready", true);
                    }
                    else if (stateTime > 120.0f)
                    {
                        Fail("round 2 did not start");
                    }
                    break;

                case DriverState.InRound2:
                    if (stateTime >= 12.0f)
                    {
                        GameMain.Server.EndGame(wasSaved: false);
                        SetState(DriverState.WaitingForFinalLobby, "driver_end2", true);
                    }
                    break;

                case DriverState.WaitingForFinalLobby:
                    if (!now && IsLobby() && stateTime >= 2.0f)
                    {
                        driverState = DriverState.Passed;
                        stateTime = 0.0f;
                        Record("driver_passed", false);
                    }
                    else if (stateTime > 90.0f)
                    {
                        Fail("final lobby not reached");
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

        events.Add(new
        {
            utc = DateTime.UtcNow.ToString("O"),
            kind,
            in_round = inRound,
            prefab_count = prefabs,
            character_count = chars,
            main_sub = sub,
            main_sub_item_count = subItems,
            classification_digest = ComputeClassificationDigest()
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
