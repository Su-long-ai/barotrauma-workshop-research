using System;
using System.Linq;
using Barotrauma;
using Microsoft.Xna.Framework;

namespace QYZ.CarrierG4Audit
{
    public sealed class CarrierG4Audit : IAssemblyPlugin
    {
        private const string Prefix = "[QYZ CARRIER G4]";
        private const string CommandName = "qyzcarrierg4";

        public void Initialize()
        {
            DebugConsole.Commands.RemoveAll(c => c.Matches(CommandName));
            DebugConsole.Commands.Add(new DebugConsole.Command(
                CommandName,
                "qyzcarrierg4: inspect loaded linked craft and relative positions for the active carrier.",
                _ => Audit()));
            LuaCsLogger.Log($"{Prefix} READY");
        }

        private static void Audit()
        {
            try
            {
                var main = Submarine.MainSub;
                if (main is null)
                {
                    LuaCsLogger.Log($"{Prefix} FAIL no_main_sub");
                    return;
                }

                var linkedEntities = MapEntity.MapEntityList
                    .OfType<LinkedSubmarine>()
                    .Where(ls => ls.Submarine == main)
                    .ToList();
                var loadedLinked = linkedEntities.Where(ls => ls.Sub is not null).ToList();
                var connected = main.GetConnectedSubs().Where(s => s != main).Distinct().ToList();
                var loaded = Submarine.Loaded.Where(s => s != main && !s.Info.IsOutpost).ToList();

                LuaCsLogger.Log(
                    $"{Prefix} SUMMARY main={main.Info.Name} path={main.Info.FilePath} " +
                    $"linkedEntities={linkedEntities.Count} loadedLinked={loadedLinked.Count} " +
                    $"connectedSubs={connected.Count} nonOutpostLoaded={loaded.Count}");

                int i = 0;
                foreach (var ls in linkedEntities)
                {
                    var sub = ls.Sub;
                    string subName = sub?.Info?.Name ?? "null";
                    string subPath = sub?.Info?.FilePath ?? "null";
                    Vector2 rel = sub is null ? Vector2.Zero : sub.WorldPosition - main.WorldPosition;
                    bool connectedToMain = sub is not null && connected.Contains(sub);
                    LuaCsLogger.Log(
                        $"{Prefix} LINK i={i++} loadSub={ls.LoadSub} sub={subName} path={subPath} " +
                        $"relX={rel.X:F1} relY={rel.Y:F1} connected={connectedToMain}");
                }

                foreach (var sub in connected)
                {
                    Vector2 rel = sub.WorldPosition - main.WorldPosition;
                    LuaCsLogger.Log(
                        $"{Prefix} CONNECTED sub={sub.Info.Name} path={sub.Info.FilePath} " +
                        $"relX={rel.X:F1} relY={rel.Y:F1} team={sub.TeamID}");
                }

                int distinctPositions = loadedLinked
                    .Select(ls => ls.Sub!.WorldPosition - main.WorldPosition)
                    .Select(v => $"{MathF.Round(v.X, 1)}:{MathF.Round(v.Y, 1)}")
                    .Distinct()
                    .Count();
                bool allConnected = loadedLinked.All(ls => ls.Sub is not null && connected.Contains(ls.Sub));
                bool passEight = linkedEntities.Count >= 8 && loadedLinked.Count >= 8 &&
                                 connected.Count >= 8 && distinctPositions >= 8 && allConnected;
                LuaCsLogger.Log(
                    $"{Prefix} RESULT passEight={passEight} distinctPositions={distinctPositions} allConnected={allConnected}");
            }
            catch (Exception ex)
            {
                LuaCsLogger.Log($"{Prefix} EXCEPTION {ex}");
            }
        }

        public void OnLoadCompleted() { }
        public void PreInitPatching() { }

        public void Dispose()
        {
            DebugConsole.Commands.RemoveAll(c => c.Matches(CommandName));
        }
    }
}
