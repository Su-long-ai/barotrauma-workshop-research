using System;
using System.Linq;
using Barotrauma;

namespace QYZ.FleetMilitaryG6TestHarness
{
    public sealed class FleetMilitaryG6TestHarness : IAssemblyPlugin
    {
        private const string Prefix = "[QYZ G6 Harness]";
        private const string StatusCommand = "qyzg6status";
        private const string SelectCommand = "qyzg6selectnext";
        private const string TransitionCommand = "qyzg6transition";
        private const string SaveCommand = "qyzg6save";

        public void Initialize()
        {
            RemoveCommands();
            DebugConsole.Commands.Add(new DebugConsole.Command(
                StatusCommand,
                "qyzg6status: print campaign transition state for automated acceptance tests.",
                _ => PrintStatus()));
            DebugConsole.Commands.Add(new DebugConsole.Command(
                SelectCommand,
                "qyzg6selectnext: choose a forward campaign destination and save the official campaign state.",
                _ => SelectNext()));
            DebugConsole.Commands.Add(new DebugConsole.Command(
                TransitionCommand,
                "qyzg6transition: invoke CampaignMode.LoadNewLevel using the game's normal transition state machine.",
                _ => Transition()));
            DebugConsole.Commands.Add(new DebugConsole.Command(
                SaveCommand,
                "qyzg6save: persist the current campaign using the game save path.",
                _ => SaveCampaign()));
            LuaCsLogger.Log($"{Prefix} READY");
        }

        public void OnLoadCompleted()
        {
            LuaCsLogger.Log($"{Prefix} LOAD_COMPLETE");
        }

        private static CampaignMode? Campaign => GameMain.GameSession?.Campaign;

        private static void PrintStatus()
        {
            CampaignMode? campaign = Campaign;
            if (campaign is null)
            {
                LuaCsLogger.Log($"{Prefix} STATUS no_campaign");
                return;
            }

            var current = campaign.Map.CurrentLocation;
            var selected = campaign.Map.SelectedLocation;
            var transition = campaign.GetAvailableTransition(out var nextLevel, out var leavingSub);
            int connected = GameMain.Server?.ConnectedClients.Count ?? 0;
            int alive = GameMain.Server?.ConnectedClients.Count(c =>
                c.InGame && c.Character != null && !c.Character.IsDead) ?? 0;

            LuaCsLogger.Log(
                $"{Prefix} STATUS current={current?.DisplayName.Value ?? "null"} " +
                $"selected={selected?.DisplayName.Value ?? "null"} transition={transition} " +
                $"nextSeed={nextLevel?.Seed ?? "null"} sub={leavingSub?.Info?.Name ?? "null"} " +
                $"atStart={leavingSub?.AtStartExit.ToString() ?? "null"} " +
                $"atEnd={leavingSub?.AtEndExit.ToString() ?? "null"} " +
                $"connected={connected} alive={alive}");
        }

        private static void SelectNext()
        {
            CampaignMode? campaign = Campaign;
            if (campaign?.Map.CurrentLocation is null)
            {
                LuaCsLogger.Log($"{Prefix} SELECT_FAIL no_campaign_or_location");
                return;
            }

            var current = campaign.Map.CurrentLocation;
            var candidates = current.Connections
                .Select(c => c.OtherLocation(current))
                .Where(l => l != null)
                .ToList();

            if (candidates.Count == 0)
            {
                LuaCsLogger.Log($"{Prefix} SELECT_FAIL no_connections");
                return;
            }

            var selected = candidates.FirstOrDefault(l => !l.Visited) ?? candidates[0];
            campaign.Map.SelectLocation(selected);
            SaveUtil.SaveGame(GameMain.GameSession.DataPath);
            LuaCsLogger.Log(
                $"{Prefix} SELECT current={current.DisplayName.Value} " +
                $"selected={selected.DisplayName.Value} visited={selected.Visited} " +
                $"save={GameMain.GameSession.DataPath}");
            PrintStatus();
        }

        private static void SaveCampaign()
        {
            if (GameMain.GameSession?.Campaign is null)
            {
                LuaCsLogger.Log($"{Prefix} SAVE_FAIL no_campaign");
                return;
            }
            SaveUtil.SaveGame(GameMain.GameSession.DataPath);
            LuaCsLogger.Log($"{Prefix} SAVE path={GameMain.GameSession.DataPath}");
            PrintStatus();
        }

        private static void Transition()
        {
            CampaignMode? campaign = Campaign;
            if (campaign is null)
            {
                LuaCsLogger.Log($"{Prefix} TRANSITION_FAIL no_campaign");
                return;
            }

            var transition = campaign.GetAvailableTransition(out var nextLevel, out var leavingSub);
            LuaCsLogger.Log(
                $"{Prefix} TRANSITION_REQUEST type={transition} nextSeed={nextLevel?.Seed ?? "null"} " +
                $"sub={leavingSub?.Info?.Name ?? "null"}");
            if (transition == CampaignMode.TransitionType.None)
            {
                LuaCsLogger.Log($"{Prefix} TRANSITION_FAIL none");
                return;
            }

            campaign.LoadNewLevel();
        }

        private static void RemoveCommands()
        {
            DebugConsole.Commands.RemoveAll(c =>
                c.Matches(StatusCommand) || c.Matches(SelectCommand) || c.Matches(TransitionCommand) || c.Matches(SaveCommand));
        }

        public void PreInitPatching() { }

        public void Dispose()
        {
            RemoveCommands();
            LuaCsLogger.Log($"{Prefix} DISPOSE");
        }
    }
}
