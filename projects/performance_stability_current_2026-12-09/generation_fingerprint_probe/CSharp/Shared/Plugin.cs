using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using Barotrauma;
using Barotrauma.LuaCs;
using Barotrauma.LuaCs.Events;

namespace QyzGenerationFingerprint
{
    public sealed class Plugin : IAssemblyPlugin, IEventUpdate, IEventRoundStarted, IEventRoundEnded
    {
        public IEventService EventService { get; set; }

        private int settleUpdates = -1;
        private bool emitted;

        public void PreInitPatching() { }

        public void Initialize()
        {
            EventService?.Subscribe<IEventUpdate>(this);
            EventService?.Subscribe<IEventRoundStarted>(this);
            EventService?.Subscribe<IEventRoundEnded>(this);
            Console.WriteLine("[GenerationFingerprint] probe initialized");
        }

        public void OnLoadCompleted() { }

        public void OnRoundStart()
        {
            settleUpdates = 5;
            emitted = false;
        }

        public void OnRoundEnd()
        {
            settleUpdates = -1;
        }

        public void OnUpdate(double fixedDeltaTime)
        {
            if (emitted || settleUpdates < 0) { return; }
            if (GameMain.GameSession?.IsRunning != true || Level.Loaded == null || Level.Loaded.Generating) { return; }
            if (--settleUpdates > 0) { return; }

            try
            {
                Emit(Level.Loaded);
                emitted = true;
            }
            catch (Exception e)
            {
                Console.WriteLine("[GenerationFingerprint] ERROR " + e);
                settleUpdates = -1;
            }
        }

        public void Dispose()
        {
            settleUpdates = -1;
        }

        private static string HashLines(IEnumerable<string> values)
        {
            var ordered = values.OrderBy(v => v, StringComparer.Ordinal);
            var bytes = Encoding.UTF8.GetBytes(string.Join("\n", ordered));
            using var sha = SHA256.Create();
            return Convert.ToHexString(sha.ComputeHash(bytes));
        }

        private static int Bits(float v) => BitConverter.SingleToInt32Bits(v);

        private static void Emit(Level level)
        {
            var output = new SortedDictionary<string, string>(StringComparer.Ordinal)
            {
                ["schema"] = "1",
                ["seed"] = level.Seed ?? "",
                ["level_type"] = level.Type.ToString(),
                ["difficulty_bits"] = Bits(level.Difficulty).ToString(CultureInfo.InvariantCulture),
                ["mirrored"] = level.Mirrored ? "1" : "0",
                ["entity_count_before_generate"] = level.EntityCountBeforeGenerate.ToString(CultureInfo.InvariantCulture),
                ["entity_count_after_generate"] = level.EntityCountAfterGenerate.ToString(CultureInfo.InvariantCulture),
                ["ruins_count"] = (level.Ruins?.Count ?? 0).ToString(CultureInfo.InvariantCulture),
                ["wrecks_count"] = (level.Wrecks?.Count ?? 0).ToString(CultureInfo.InvariantCulture),
                ["caves_count"] = (level.Caves?.Count ?? 0).ToString(CultureInfo.InvariantCulture),
                ["tunnels_count"] = (level.Tunnels?.Count ?? 0).ToString(CultureInfo.InvariantCulture),
                ["extra_walls_count"] = (level.ExtraWalls?.Count ?? 0).ToString(CultureInfo.InvariantCulture),
                ["positions_of_interest_count"] = (level.PositionsOfInterest?.Count ?? 0).ToString(CultureInfo.InvariantCulture),
                ["mapentity_count"] = MapEntity.MapEntityList.Count.ToString(CultureInfo.InvariantCulture),
                ["submarine_count"] = Submarine.Loaded.Count.ToString(CultureInfo.InvariantCulture),
                ["item_count"] = Item.ItemList.Count.ToString(CultureInfo.InvariantCulture),
                ["structure_count"] = Structure.WallList.Count.ToString(CultureInfo.InvariantCulture),
                ["hull_count"] = Hull.HullList.Count.ToString(CultureInfo.InvariantCulture),
                ["gap_count"] = Gap.GapList.Count.ToString(CultureInfo.InvariantCulture),
                ["waypoint_count"] = WayPoint.WayPointList.Count.ToString(CultureInfo.InvariantCulture),
            };

            foreach (var kv in level.EqualityCheckValues.OrderBy(kv => (int)kv.Key))
            {
                output["eq_" + kv.Key] = kv.Value.ToString(CultureInfo.InvariantCulture);
            }

            var cellLines = new List<string>();
            foreach (var cell in level.GetAllCells())
            {
                var c = cell.Center;
                var t = cell.Translation;
                cellLines.Add(string.Join("|",
                    Bits(c.X), Bits(c.Y),
                    cell.CellType,
                    cell.Edges?.Count ?? 0,
                    cell.Island ? 1 : 0,
                    cell.IsDestructible ? 1 : 0,
                    Bits(t.X), Bits(t.Y)));
            }
            output["level_cell_count"] = cellLines.Count.ToString(CultureInfo.InvariantCulture);
            output["level_cells_sha256"] = HashLines(cellLines);

            var entityLines = new List<string>();
            foreach (var e in MapEntity.MapEntityList)
            {
                var r = e.WorldRect;
                entityLines.Add(string.Join("|",
                    e.GetType().FullName ?? e.GetType().Name,
                    e.Prefab?.Identifier.ToString() ?? "",
                    e.Submarine?.Info?.Name ?? "",
                    r.X, r.Y, r.Width, r.Height));
            }
            output["mapentities_sha256"] = HashLines(entityLines);

            var subLines = new List<string>();
            foreach (var s in Submarine.Loaded)
            {
                var p = s.WorldPosition;
                var b = s.Borders;
                subLines.Add(string.Join("|",
                    s.Info?.Name ?? "",
                    s.Info?.Type.ToString() ?? "",
                    Bits(p.X), Bits(p.Y),
                    b.X, b.Y, b.Width, b.Height));
            }
            output["submarines_sha256"] = HashLines(subLines);

            output["overall_sha256"] = HashLines(output.Select(kv => kv.Key + "=" + kv.Value));

            string path = Path.Combine(AppContext.BaseDirectory, "GenerationFingerprint.txt");
            File.WriteAllLines(path, output.Select(kv => kv.Key + "=" + kv.Value), Encoding.UTF8);
            Console.WriteLine("[GenerationFingerprint] wrote " + path + " overall=" + output["overall_sha256"]);
        }
    }
}
