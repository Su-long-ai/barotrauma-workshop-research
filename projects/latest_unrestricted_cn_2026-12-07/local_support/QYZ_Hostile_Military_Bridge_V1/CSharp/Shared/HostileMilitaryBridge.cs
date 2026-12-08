using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.CompilerServices;
using Barotrauma;
using Barotrauma.Extensions;


namespace System.Runtime.CompilerServices
{
    // LuaCs' source compiler does not inject this helper attribute. Defining the
    // well-known runtime attribute locally keeps the bridge self-contained.
    [AttributeUsage(AttributeTargets.Assembly, AllowMultiple = true)]
    internal sealed class IgnoreAccessChecksToAttribute : Attribute
    {
        public IgnoreAccessChecksToAttribute(string assemblyName) => AssemblyName = assemblyName;
        public string AssemblyName { get; }
    }
}

[assembly: IgnoreAccessChecksTo("Barotrauma")]
[assembly: IgnoreAccessChecksTo("BarotraumaCore")]
[assembly: IgnoreAccessChecksTo("DedicatedServer")]

namespace QYZ.HostileMilitaryBridge
{
    public sealed class HostileMilitaryBridge : IAssemblyPlugin
    {
        private sealed record Pair(
            string SetId,
            string NpcId,
            string OldWeapon,
            string OldAmmo,
            string NewWeapon,
            string NewAmmo,
            string[] AmmoSharingBlockers,
            string Tier);

        private static readonly Pair[] Pairs =
        {
            // Mid tier: EA 9 mm replaces the ordinary vanilla SMG only when the same
            // itemset does not also carry another vanilla weapon that needs that magazine.
            new("combatmission_coalition", "coalition_securitygunner",
                "smg", "smgmagazine", "scp_smg9mp", "scp_9mmsmgmag",
                new[] { "smgunique" }, "MID_EA"),
            new("combatmission_separatists", "separatist_securitygunner",
                "smg", "smgmagazine", "scp_smg9mp", "scp_9mmsmgmag",
                new[] { "smgunique" }, "MID_EA"),

            // Heavy security: FFE shotgun is a native EA extension. Skip any itemset
            // that simultaneously carries another vanilla shotgun sharing the same shells.
            new("combatmission_coalition", "coalition_securitybrute",
                "shotgun", "shotgunshell", "sgt_spas12", "heavyshotshell",
                new[] { "shotgununique", "autoshotgun" }, "HEAVY_FFE"),
            new("combatmission_separatists", "separatist_securitybrute",
                "shotgun", "shotgunshell", "sgt_spas12", "heavyshotshell",
                new[] { "shotgununique", "autoshotgun" }, "HEAVY_FFE"),

            // Elite tier: Tidebreaker is deliberately reserved for elite security.
            new("combatmission_coalition", "coalition_securityelite",
                "assaultrifle", "assaultriflemagazine", "MK47_DMR_ALB", "Vanguard_Normal_Magazine",
                Array.Empty<string>(), "ELITE_TIDE"),
            new("combatmission_separatists", "separatist_securityelite",
                "smg", "smgmagazine", "MK12A_SMG_ALB", "SMG_Normal_Magazine",
                new[] { "smgunique" }, "ELITE_TIDE"),

            // Non-security faction gunner gets an EA rifle, but its unique SMG remains intact.
            new("combatmission_separatists", "separatist_gunner",
                "assaultrifle", "assaultriflemagazine", "scp_scar16", "scp_556mag",
                Array.Empty<string>(), "MID_EA")
        };

        public void Initialize()
        {
            LuaCsLogger.Log("[QYZ Hostile Military Bridge] Initialize");
        }

        public void OnLoadCompleted()
        {
            int targetFound = 0;
            int setsChanged = 0;
            int weaponChanges = 0;
            int ammoChanges = 0;
            int blockerSkips = 0;
            var missingPrefabs = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

            foreach (Pair pair in Pairs)
            {
                if (!PrefabExists(pair.NewWeapon) || !PrefabExists(pair.NewAmmo))
                {
                    if (!PrefabExists(pair.NewWeapon)) { missingPrefabs.Add(pair.NewWeapon); }
                    if (!PrefabExists(pair.NewAmmo)) { missingPrefabs.Add(pair.NewAmmo); }
                    continue;
                }

                HumanPrefab? human = NPCSet.Get(
                    pair.SetId.ToIdentifier(),
                    pair.NpcId.ToIdentifier(),
                    logError: false);

                if (human is null)
                {
                    LuaCsLogger.Log($"[QYZ Hostile Military Bridge] TARGET_MISSING {pair.SetId}/{pair.NpcId}");
                    continue;
                }

                targetFound++;

                foreach (var tuple in human.ItemSets)
                {
                    ContentXElement itemSet = tuple.element;
                    var items = itemSet.GetAllChildElements("item").ToList();
                    var ids = items
                        .Select(x => x.GetAttributeIdentifier("identifier", Identifier.Empty))
                        .Where(x => !x.IsEmpty)
                        .ToHashSet();

                    Identifier oldWeapon = pair.OldWeapon.ToIdentifier();
                    Identifier oldAmmo = pair.OldAmmo.ToIdentifier();

                    // Never migrate ammo alone. Both members of the verified pair must
                    // exist in the same concrete itemset.
                    if (!ids.Contains(oldWeapon) || !ids.Contains(oldAmmo)) { continue; }

                    bool blocked = pair.AmmoSharingBlockers
                        .Select(x => x.ToIdentifier())
                        .Any(ids.Contains);
                    if (blocked)
                    {
                        blockerSkips++;
                        LuaCsLogger.Log(
                            $"[QYZ Hostile Military Bridge] BLOCKER_SKIP {pair.NpcId} " +
                            $"{pair.OldWeapon}+{pair.OldAmmo}");
                        continue;
                    }

                    int localWeapons = 0;
                    int localAmmo = 0;
                    foreach (ContentXElement item in items)
                    {
                        Identifier id = item.GetAttributeIdentifier("identifier", Identifier.Empty);
                        if (id == oldWeapon)
                        {
                            item.SetAttributeValue("identifier", pair.NewWeapon);
                            localWeapons++;
                        }
                        else if (id == oldAmmo)
                        {
                            item.SetAttributeValue("identifier", pair.NewAmmo);
                            localAmmo++;
                        }
                    }

                    if (localWeapons > 0 && localAmmo > 0)
                    {
                        setsChanged++;
                        weaponChanges += localWeapons;
                        ammoChanges += localAmmo;
                        LuaCsLogger.Log(
                            $"[QYZ Hostile Military Bridge] APPLIED tier={pair.Tier} " +
                            $"npc={pair.SetId}/{pair.NpcId} " +
                            $"{pair.OldWeapon}->{pair.NewWeapon} " +
                            $"{pair.OldAmmo}->{pair.NewAmmo} " +
                            $"weapons={localWeapons} ammo={localAmmo}");
                    }
                }
            }

            string missing = missingPrefabs.Count == 0
                ? "none"
                : string.Join(",", missingPrefabs.OrderBy(x => x));

            LuaCsLogger.Log(
                $"[QYZ Hostile Military Bridge] SUMMARY " +
                $"targets={targetFound}/{Pairs.Length} itemsets={setsChanged} " +
                $"weapons={weaponChanges} ammo={ammoChanges} blockerSkips={blockerSkips} " +
                $"missingPrefabs={missing}");
        }

        private static bool PrefabExists(string id)
        {
            Identifier identifier = id.ToIdentifier();
            return ItemPrefab.Prefabs.Any(p => p.Identifier == identifier);
        }

        public void PreInitPatching() { }

        public void Dispose()
        {
            LuaCsLogger.Log("[QYZ Hostile Military Bridge] Dispose");
        }
    }
}
