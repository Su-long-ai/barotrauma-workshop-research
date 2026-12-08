using System;
using System.Collections.Generic;
using System.Linq;
using Barotrauma;
using Barotrauma.Items.Components;

namespace QYZ.MilitaryG3RuntimeAudit
{
    public sealed class MilitaryG3RuntimeAudit : IAssemblyPlugin
    {
        private const string Prefix = "[QYZ MIL G3]";
        private const string CommandName = "qyzmilg3audit";

        private static readonly string[] Keys = { "EA", "FFE", "TIDE", "SAFS", "AA", "GUNNERY", "AMMOSTORAGE", "DDA", "DDASUPPORT", "EKARMORY", "EKGUNNERY", "EKUTILITIES", "EKDOCKYARD" };

        public void Initialize()
        {
            DebugConsole.Commands.RemoveAll(c => c.Matches(CommandName));
            DebugConsole.Commands.Add(new DebugConsole.Command(
                CommandName,
                "qyzmilg3audit: runtime audit military fabrication, station economy and D-15 ammo/container fit.",
                _ => Audit()));
            LuaCsLogger.Log($"{Prefix} READY");
        }

        public void OnLoadCompleted() => LuaCsLogger.Log($"{Prefix} LOAD_COMPLETE");

        private static string PackageKey(ItemPrefab p)
        {
            string n = p.ContentPackage?.Name ?? string.Empty;
            if (n.Contains("Fuel for the Fire", StringComparison.OrdinalIgnoreCase)) { return "FFE"; }
            if (n.Contains("Tidebreaker", StringComparison.OrdinalIgnoreCase)) { return "TIDE"; }
            if (n.Contains("Enhanced Armaments", StringComparison.OrdinalIgnoreCase)) { return "EA"; }
            if (n.Contains("S.A.F.S", StringComparison.OrdinalIgnoreCase)) { return "SAFS"; }
            if (n.Contains("AdvancedArmor", StringComparison.OrdinalIgnoreCase)) { return "AA"; }
            if (n.Contains("Ssparky", StringComparison.OrdinalIgnoreCase)) { return "GUNNERY"; }
            if (n.Contains("Ammo Storage", StringComparison.OrdinalIgnoreCase) ||
                n.Contains("Switchable Ammo Storage", StringComparison.OrdinalIgnoreCase)) { return "AMMOSTORAGE"; }
            if (n.Contains("Supporter", StringComparison.OrdinalIgnoreCase) && n.Contains("Deep", StringComparison.OrdinalIgnoreCase)) { return "DDASUPPORT"; }
            if (n.Contains("Deep-Diving-Armory", StringComparison.OrdinalIgnoreCase) || n.Contains("Deep Diving Armory", StringComparison.OrdinalIgnoreCase)) { return "DDA"; }
            if (n.Contains("EK Armory", StringComparison.OrdinalIgnoreCase)) { return "EKARMORY"; }
            if (n.Contains("EK Gunnery", StringComparison.OrdinalIgnoreCase)) { return "EKGUNNERY"; }
            if (n.Contains("EK Utilities", StringComparison.OrdinalIgnoreCase)) { return "EKUTILITIES"; }
            if (n.Contains("EK Dockyard", StringComparison.OrdinalIgnoreCase)) { return "EKDOCKYARD"; }
            return string.Empty;
        }

        private static bool LooksLikeWeaponContainer(Item item)
        {
            string id = item.Prefab.Identifier.Value.ToLowerInvariant();
            string tags = string.Join(",", item.Prefab.Tags.Select(t => t.Value)).ToLowerInvariant();
            return id.Contains("loader") || id.Contains("rack") || id.Contains("ammo") ||
                   tags.Contains("turretammosource") || tags.Contains("ammosource") ||
                   tags.Contains("ammoboxcontainer") || tags.Contains("coilgun") ||
                   tags.Contains("railgun") || tags.Contains("chaingun") ||
                   tags.Contains("flak") || tags.Contains("pulselaser") ||
                   tags.Contains("depthcharge");
        }

        private static bool LooksLikeShipAmmo(ItemPrefab p)
        {
            string id = p.Identifier.Value.ToLowerInvariant();
            string tags = string.Join(",", p.Tags.Select(t => t.Value)).ToLowerInvariant();
            bool ammo = tags.Contains("ammo") || id.Contains("ammo") || id.Contains("shell") ||
                        id.Contains("round") || id.Contains("magazine") || id.Contains("mag");
            bool ship = tags.Contains("turret") || tags.Contains("coilgun") || tags.Contains("railgun") ||
                        tags.Contains("chaingun") || tags.Contains("flak") || tags.Contains("pulselaser") ||
                        tags.Contains("depthcharge") || id.Contains("ammobox") || id.Contains("coilgun") ||
                        id.Contains("railgun") || id.Contains("chaingun") || id.Contains("flak") ||
                        id.Contains("pulselaser") || id.Contains("depthcharge");
            return ammo && ship;
        }

        private static void Audit()
        {
            try
            {
                var campaign = GameMain.GameSession?.Campaign;
                var location = campaign?.Map?.CurrentLocation;
                var mainSub = Submarine.MainSub;
                if (campaign is null || location is null || mainSub is null)
                {
                    LuaCsLogger.Log($"{Prefix} FAIL campaign={campaign != null} location={location != null} mainsub={mainSub != null}");
                    return;
                }

                var all = ItemPrefab.Prefabs.Where(p => !string.IsNullOrEmpty(PackageKey(p))).ToList();
                var subItems = Item.ItemList.Where(i => i.Submarine == mainSub).ToList();
                var fabricatorItems = subItems.Where(i => i.GetComponent<Fabricator>() != null).ToList();
                var containers = subItems
                    .SelectMany(i => i.GetComponents<ItemContainer>().Select(c => (Item: i, Container: c)))
                    .ToList();
                var weaponContainers = containers.Where(x => LooksLikeWeaponContainer(x.Item)).ToList();

                foreach (string key in Keys)
                {
                    var prefabs = all.Where(p => PackageKey(p) == key).ToList();
                    var recipePrefabs = prefabs.Where(p => p.FabricationRecipes != null && p.FabricationRecipes.Count > 0).ToList();
                    var recipes = recipePrefabs.SelectMany(p => p.FabricationRecipes.Values).ToList();
                    int missingIngredients = recipes.Count(r => r.RequiredItems.Any(ri => !ri.ItemPrefabs.Any()));
                    int compatibleRecipes = recipes.Count(r =>
                        !r.RequiredItems.Any(ri => !ri.ItemPrefabs.Any()) &&
                        (r.SuitableFabricatorIdentifiers.Length == 0 ||
                         fabricatorItems.Any(fi => r.SuitableFabricatorIdentifiers.Any(id => fi.Prefab.Identifier == id || fi.HasTag(id)))));
                    int priced = prefabs.Count(p => (p.GetMinPrice() ?? 0) > 0);
                    int buyableHere = prefabs.Count(p => p.CanBeBoughtFrom(location));
                    int adjustedBuyPositive = prefabs.Count(p => location.Stores != null && location.Stores.Values.Any(store =>
                    {
                        if (!p.CanBeBoughtFrom(store, out var pi)) { return false; }
                        return store.GetAdjustedItemBuyPrice(p, pi) > 0;
                    }));

                    LuaCsLogger.Log(
                        $"{Prefix} PKG key={key} prefabs={prefabs.Count} recipePrefabs={recipePrefabs.Count} recipes={recipes.Count} " +
                        $"missingIngredients={missingIngredients} compatibleRecipes={compatibleRecipes} priced={priced} " +
                        $"buyableHere={buyableHere} adjustedBuyPositive={adjustedBuyPositive}");
                }

                var shipAmmo = all.Where(LooksLikeShipAmmo).ToList();
                var compatibleAmmo = shipAmmo.Where(p => weaponContainers.Any(x => x.Container.CanBeContained(p))).ToList();
                var incompatibleAmmo = shipAmmo.Where(p => weaponContainers.All(x => !x.Container.CanBeContained(p))).ToList();

                LuaCsLogger.Log(
                    $"{Prefix} D15 sub={mainSub.Info.Name} items={subItems.Count} fabricators={fabricatorItems.Count} " +
                    $"containers={containers.Count} weaponContainers={weaponContainers.Count} stores={location.Stores?.Count ?? 0} " +
                    $"shipAmmo={shipAmmo.Count} compatibleShipAmmo={compatibleAmmo.Count} incompatibleShipAmmo={incompatibleAmmo.Count}");

                LuaCsLogger.Log(
                    $"{Prefix} SHIPFIT sub={mainSub.Info.Name} path={mainSub.Info.FilePath} items={subItems.Count} " +
                    $"fabricators={fabricatorItems.Count} containers={containers.Count} weaponContainers={weaponContainers.Count} " +
                    $"stores={location.Stores?.Count ?? 0} shipAmmo={shipAmmo.Count} compatibleShipAmmo={compatibleAmmo.Count} " +
                    $"incompatibleShipAmmo={incompatibleAmmo.Count}");
                foreach (string key in Keys)
                {
                    var pkgAmmo = shipAmmo.Where(p => PackageKey(p) == key).ToList();
                    if (pkgAmmo.Count == 0) { continue; }
                    int pkgCompatible = pkgAmmo.Count(p => weaponContainers.Any(x => x.Container.CanBeContained(p)));
                    LuaCsLogger.Log($"{Prefix} FITPKG key={key} shipAmmo={pkgAmmo.Count} compatible={pkgCompatible}");
                }

                foreach (var p in compatibleAmmo.Take(30))
                {
                    var matches = weaponContainers.Where(x => x.Container.CanBeContained(p))
                        .Select(x => x.Item.Prefab.Identifier.Value).Distinct().Take(8);
                    LuaCsLogger.Log($"{Prefix} FIT id={p.Identifier.Value} pkg={PackageKey(p)} containers={string.Join("|", matches)}");
                }
                foreach (var p in incompatibleAmmo.Take(20))
                {
                    LuaCsLogger.Log($"{Prefix} NOFIT id={p.Identifier.Value} pkg={PackageKey(p)}");
                }

                int recipeTotal = all.SelectMany(p => p.FabricationRecipes.Values).Count();
                int recipeMissingTotal = all.SelectMany(p => p.FabricationRecipes.Values)
                    .Count(r => r.RequiredItems.Any(ri => !ri.ItemPrefabs.Any()));
                bool pass = all.Count > 0 && fabricatorItems.Count > 0 && weaponContainers.Count > 0 &&
                            recipeTotal > 0 && recipeMissingTotal == 0 && shipAmmo.Count > 0 && compatibleAmmo.Count > 0;
                LuaCsLogger.Log($"{Prefix} SUMMARY pass={pass} recipeTotal={recipeTotal} recipeMissing={recipeMissingTotal} compatibleShipAmmo={compatibleAmmo.Count}");
            }
            catch (Exception ex)
            {
                LuaCsLogger.Log($"{Prefix} EXCEPTION {ex}");
            }
        }

        public void PreInitPatching() { }

        public void Dispose()
        {
            DebugConsole.Commands.RemoveAll(c => c.Matches(CommandName));
            LuaCsLogger.Log($"{Prefix} DISPOSE");
        }
    }
}
