using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using QYZ.QuickBuyAll.V16;
using QuickBuyAllMod;
using System.Text.Json;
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
    private ISimpleHookService hooks;
    private bool? lastInRound;
    private readonly List<object> events = new();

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

    private void OnPreUpdate(float deltaTime)
    {
        bool now = IsInRound();
        if (!lastInRound.HasValue || lastInRound.Value != now)
        {
            lastInRound = now;
            Record(now ? "round_enter" : "round_exit", now);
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

        Directory.CreateDirectory(System.IO.Path.GetDirectoryName(PathName) ?? ".");
        File.WriteAllText(PathName, JsonSerializer.Serialize(new
        {
            status = "RUNNING",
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
