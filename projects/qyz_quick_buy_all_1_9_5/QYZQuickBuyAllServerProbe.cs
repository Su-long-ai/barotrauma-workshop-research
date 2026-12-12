using System;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Plugins;
using QYZ.QuickBuyAll.V16;
using QuickBuyAllMod;

[assembly: AssemblyTitle("QYZ Quick Buy All Server Probe")]
[assembly: AssemblyVersion("1.9.5.0")]
[assembly: AssemblyFileVersion("1.9.5.0")]
[assembly: AssemblyCompany("OpenAI")]
[assembly: AssemblyMetadata("Authors", "OpenAI")]
[assembly: AssemblyMetadata("GameVersion", "1.15.38.1")]

namespace QYZ.QuickBuyAll.ServerProbe
{
    public sealed class ServerProbePlugin : IBarotraumaPlugin
    {
        private const string ResultPath = "LocalMods/QYZ_QBA_ServerProbe/qba_server_probe_result.json";
        public void Init() { }
        public void OnContentLoaded()
        {
            int total = 0, adaptive = 0, utility = 0, utilityLearnable = 0;
            int nonUtilityAdaptive = 0, nonUtilityNotLearnable = 0, unaccounted = 0;
            var badUtility = new System.Collections.Generic.List<string>();
            var badAdaptive = new System.Collections.Generic.List<string>();
            foreach (ItemPrefab prefab in ItemPrefab.Prefabs)
            {
                if (prefab == null) { continue; }
                total++;
                TradeItemClassification c = TradeItemClassifier.Classify(prefab);
                if (!c.Accounted) { unaccounted++; }
                if (c.Disposition != TradeDisposition.AdaptiveConsumable) { continue; }
                adaptive++;
                if (c.SupplyKind == SupplyKind.Utility)
                {
                    utility++;
                    if (c.AdaptiveConsumptionLearningEnabled)
                    {
                        utilityLearnable++;
                        badUtility.Add(prefab.Identifier.ToString());
                    }
                }
                else
                {
                    nonUtilityAdaptive++;
                    if (!c.AdaptiveConsumptionLearningEnabled)
                    {
                        nonUtilityNotLearnable++;
                        badAdaptive.Add(prefab.Identifier.ToString());
                    }
                }
            }
            bool pass = utilityLearnable == 0 && nonUtilityNotLearnable == 0 && unaccounted == 0;
            Directory.CreateDirectory(Path.GetDirectoryName(ResultPath) ?? ".");
            File.WriteAllText(ResultPath, JsonSerializer.Serialize(new {
                status = pass ? "PASS" : "FAIL",
                total_prefabs = total,
                adaptive_prefabs = adaptive,
                utility_prefabs = utility,
                utility_learnable = utilityLearnable,
                nonutility_adaptive_prefabs = nonUtilityAdaptive,
                nonutility_not_learnable = nonUtilityNotLearnable,
                unaccounted = unaccounted,
                bad_utility = badUtility.Take(50).ToArray(),
                bad_adaptive = badAdaptive.Take(50).ToArray()
            }, new JsonSerializerOptions { WriteIndented = true }));
            if (!pass) { throw new InvalidOperationException("QYZ QBA server probe failed; see qba_server_probe_result.json"); }
        }
        public void Dispose() { }
    }
}
