#if QYZ_V20_CRAFT_CLIENT_ACCEPTANCE
using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Plugins;
using Microsoft.Xna.Framework;

namespace QuickBuyAllMod
{
    public sealed partial class QuickBuyAllPlugin
    {
        private bool v20CraftAcceptanceActive;
        private int v20CraftStage;
        private int v20CraftTicks;
        private string v20CraftTarget = "";
        private int v20CraftExpected;
        private int v20CraftBefore;

        private static readonly string V20CraftRequestPath =
            Path.Combine("LocalMods", "QuickBuyAll", "acceptance_v20_craft_request.flag");
        private static readonly string V20CraftResultPath =
            Path.Combine("LocalMods", "QuickBuyAll", "acceptance_v20_craft_client_result.json");

        partial void ArmV18ClientAcceptanceIfRequested()
        {
            if (!File.Exists(V20CraftRequestPath)) { return; }
            try { File.Delete(V20CraftRequestPath); } catch { }
            v20CraftAcceptanceActive = true;
            hookService.RegisterHook<PluginOnPreUpdateDelegate>(OnV20CraftAcceptanceTick);
            consoleService?.NewMessage("QYZ Logistics v2.0 craft acceptance armed.", Color.Orange);
        }

        private void OnV20CraftAcceptanceTick(float deltaTime)
        {
            if (!v20CraftAcceptanceActive) { return; }
            try
            {
                v20CraftTicks++;
                if (v20CraftStage == 0)
                {
                    if (!GameMain.Instance.HasLoaded || GameMain.GameSession != null) { return; }
                    string root = Path.Combine(
                        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                        "Daedalic Entertainment GmbH",
                        "Barotrauma");
                    string save = Path.Combine(root, "QYZ_V20_CRAFT_REALCOPY.save");
                    if (!File.Exists(save)) { throw new FileNotFoundException("Disposable save missing", save); }
                    SaveUtil.LoadGame(CampaignDataPath.CreateRegular(save));
                    v20CraftStage = 1;
                    v20CraftTicks = 0;
                    return;
                }

                if (v20CraftStage == 1)
                {
                    if (v20CraftTicks < 40 || GameMain.GameSession?.Campaign == null || Submarine.MainSub == null)
                    {
                        return;
                    }

                    Dictionary<string, int> before = GetCurrentSubCounts(out _, out _);
                    V20CraftCandidate diagnostic = BuildV20CraftCandidate(out string rejection);
                    if (diagnostic == null)
                    {
                        WriteV20CraftResult(new
                        {
                            status = "NO_ELIGIBLE_CANDIDATE",
                            generated_at = DateTime.Now.ToString("O"),
                            saved = false,
                            reason = rejection
                        });
                        v20CraftAcceptanceActive = false;
                        return;
                    }

                    if (!ExecuteV20SafeCraft(out v20CraftTarget, out v20CraftExpected))
                    {
                        WriteV20CraftResult(new
                        {
                            status = "START_FAILED",
                            generated_at = DateTime.Now.ToString("O"),
                            saved = false,
                            candidate = diagnostic.TargetId,
                            stock = diagnostic.Current,
                            min = diagnostic.Bands?.Min,
                            target = diagnostic.Bands?.Target,
                            max = diagnostic.Bands?.Max,
                            exact_ingredient_count = diagnostic.ChosenIngredients?.Count ?? 0
                        });
                        v20CraftAcceptanceActive = false;
                        return;
                    }

                    v20CraftBefore = GetCount(before, v20CraftTarget);
                    v20CraftStage = 2;
                    v20CraftTicks = 0;
                    return;
                }

                if (v20CraftStage == 2)
                {
                    Dictionary<string, int> now = GetCurrentSubCounts(out _, out _);
                    int current = GetCount(now, v20CraftTarget);
                    int delta = current - v20CraftBefore;
                    if (delta >= v20CraftExpected)
                    {
                        WriteV20CraftResult(new
                        {
                            status = "PASS",
                            generated_at = DateTime.Now.ToString("O"),
                            saved = false,
                            target = v20CraftTarget,
                            expected_output = v20CraftExpected,
                            before = v20CraftBefore,
                            after = current,
                            delta = delta
                        });
                        consoleService?.NewMessage("QYZ Logistics v2.0 craft acceptance PASS.", Color.LightGreen);
                        v20CraftAcceptanceActive = false;
                        return;
                    }

                    if (v20CraftTicks > 60 * 180)
                    {
                        WriteV20CraftResult(new
                        {
                            status = "TIMEOUT",
                            generated_at = DateTime.Now.ToString("O"),
                            saved = false,
                            target = v20CraftTarget,
                            expected_output = v20CraftExpected,
                            before = v20CraftBefore,
                            after = current,
                            delta = delta
                        });
                        v20CraftAcceptanceActive = false;
                    }
                }
            }
            catch (Exception ex)
            {
                WriteV20CraftResult(new
                {
                    status = "FAIL",
                    generated_at = DateTime.Now.ToString("O"),
                    saved = false,
                    error = ex.ToString()
                });
                v20CraftAcceptanceActive = false;
            }
        }

        private static void WriteV20CraftResult(object payload)
        {
            try
            {
                File.WriteAllText(
                    V20CraftResultPath,
                    JsonSerializer.Serialize(payload, new JsonSerializerOptions { WriteIndented = true }));
            }
            catch { }
        }
    }
}
#endif
