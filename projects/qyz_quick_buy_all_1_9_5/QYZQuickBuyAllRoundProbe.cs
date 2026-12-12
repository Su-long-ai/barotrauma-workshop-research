using System;
using System.Collections.Generic;
using System.IO;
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
            main_sub_item_count = subItems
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
