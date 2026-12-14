using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Barotrauma;

namespace QuickBuyAllMod
{
    internal sealed class IOStorageVirtualStockEntry
    {
        public string Identifier { get; set; } = "";
        public int Count { get; set; }
        public float ConditionPercentage { get; set; } = 100f;
    }

    internal sealed class IOStorageVirtualStockSnapshot
    {
        public bool Available { get; set; }
        public int ManagersSeen { get; set; }
        public int SlotsSeen { get; set; }
        public long TotalVirtualUnits { get; set; }
        public int ReflectionFailures { get; set; }
        public List<IOStorageVirtualStockEntry> Entries { get; } =
            new List<IOStorageVirtualStockEntry>();
    }

    /// <summary>
    /// Read-only adapter over IO Storage's virtual-slot API.
    /// Quick Buy remains fully optional: if IO Storage is absent or its API changes,
    /// this returns an unavailable snapshot and callers keep their physical-only path.
    /// </summary>
    internal static class IOStorageVirtualStockReader
    {
        private const string ManagerTypeName =
            "IOStorage.Shared.Components.SlotStackManager";
        private const string IndexTypeName =
            "IOStorage.Shared.Systems.VirtualSourceIndex";

        public static IOStorageVirtualStockSnapshot Read(
            IEnumerable<Item> allowedOwnerItems)
        {
            var snapshot = new IOStorageVirtualStockSnapshot();
            var allowed = new HashSet<Item>(
                (allowedOwnerItems ?? Enumerable.Empty<Item>())
                    .Where(item => item != null && !item.Removed));

            if (allowed.Count == 0) { return snapshot; }

            try
            {
                Assembly assembly = AppDomain.CurrentDomain.GetAssemblies()
                    .FirstOrDefault(a => a.GetType(ManagerTypeName, false) != null);
                if (assembly == null) { return snapshot; }

                Type managerType = assembly.GetType(ManagerTypeName, false);
                Type indexType = assembly.GetType(IndexTypeName, false);
                if (managerType == null || indexType == null) { return snapshot; }

                const BindingFlags pub = BindingFlags.Public | BindingFlags.Instance;
                const BindingFlags anyStatic =
                    BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static;

                MethodInfo getActiveManagers =
                    indexType.GetMethod("GetActiveManagers", anyStatic);
                PropertyInfo capacityProperty =
                    managerType.GetProperty("Capacity", pub);
                PropertyInfo itemProperty =
                    managerType.GetProperty("Item", pub);
                MethodInfo getResolvedItemType =
                    managerType.GetMethod(
                        "GetResolvedItemType",
                        pub,
                        null,
                        new[] { typeof(int) },
                        null);
                MethodInfo getVirtualCount =
                    managerType.GetMethod(
                        "GetVirtualCount",
                        pub,
                        null,
                        new[] { typeof(int) },
                        null);
                MethodInfo getStoredCondition =
                    managerType.GetMethod(
                        "GetResolvedStoredCondition",
                        pub,
                        null,
                        new[] { typeof(int) },
                        null);

                if (getActiveManagers == null ||
                    capacityProperty == null ||
                    itemProperty == null ||
                    getResolvedItemType == null ||
                    getVirtualCount == null)
                {
                    return snapshot;
                }

                snapshot.Available = true;
                var managers = new HashSet<object>();

                try
                {
                    object active = getActiveManagers.Invoke(null, null);
                    if (active is IEnumerable enumerable)
                    {
                        foreach (object manager in enumerable)
                        {
                            if (manager != null &&
                                managerType.IsInstanceOfType(manager))
                            {
                                managers.Add(manager);
                            }
                        }
                    }
                }
                catch
                {
                    snapshot.ReflectionFailures++;
                }

                // IO Storage's active index is deliberately selective. Merge a
                // player-submarine item scan so valid dynamically spawned managers
                // cannot disappear from logistics accounting.
                foreach (Item item in allowed)
                {
                    try
                    {
                        object manager = item.Components?.FirstOrDefault(
                            component =>
                                component != null &&
                                managerType.IsInstanceOfType(component));
                        if (manager != null) { managers.Add(manager); }
                    }
                    catch
                    {
                        snapshot.ReflectionFailures++;
                    }
                }

                foreach (object manager in managers)
                {
                    try
                    {
                        Item owner = itemProperty.GetValue(manager) as Item;
                        if (owner == null || owner.Removed)
                        {
                            continue;
                        }

                        bool inScope = allowed.Contains(owner);
                        if (!inScope)
                        {
                            try
                            {
                                Submarine mainSub = Submarine.MainSub;
                                Submarine ownerSub =
                                    owner.Submarine ??
                                    owner.CurrentHull?.Submarine ??
                                    owner.ParentInventory?.Owner?.Submarine;

                                if (mainSub != null && ownerSub != null)
                                {
                                    if (owner.Submarine != null)
                                    {
                                        inScope = mainSub.IsEntityFoundOnThisSub(
                                            owner,
                                            includingConnectedSubs: true);
                                    }
                                    else
                                    {
                                        // Loose portable storage can have Item.Submarine == null
                                        // while CurrentHull still places it on the player craft.
                                        // Mirror GetItems(true)'s team/type restrictions using the
                                        // effective hull/container submarine.
                                        inScope =
                                            mainSub.IsConnectedTo(ownerSub) &&
                                            ownerSub.TeamID == mainSub.TeamID &&
                                            ownerSub.Info?.Type == mainSub.Info?.Type;
                                    }
                                }
                            }
                            catch
                            {
                                inScope = false;
                            }
                        }
                        if (!inScope)
                        {
                            continue;
                        }

                        snapshot.ManagersSeen++;
                        int capacity = Math.Max(
                            0,
                            Convert.ToInt32(capacityProperty.GetValue(manager)));

                        for (int slot = 0; slot < capacity; slot++)
                        {
                            int count = Math.Max(
                                0,
                                Convert.ToInt32(
                                    getVirtualCount.Invoke(
                                        manager,
                                        new object[] { slot })));
                            if (count <= 0) { continue; }

                            object rawIdentifier =
                                getResolvedItemType.Invoke(
                                    manager,
                                    new object[] { slot });
                            string identifier =
                                (rawIdentifier?.ToString() ?? "")
                                    .Trim()
                                    .ToLowerInvariant();
                            if (identifier.Length == 0) { continue; }

                            float condition = 100f;
                            if (getStoredCondition != null)
                            {
                                try
                                {
                                    condition = Math.Clamp(
                                        Convert.ToSingle(
                                            getStoredCondition.Invoke(
                                                manager,
                                                new object[] { slot }),
                                            System.Globalization.CultureInfo.InvariantCulture),
                                        0f,
                                        100f);
                                }
                                catch
                                {
                                    condition = 100f;
                                    snapshot.ReflectionFailures++;
                                }
                            }

                            snapshot.SlotsSeen++;
                            snapshot.TotalVirtualUnits += count;
                            snapshot.Entries.Add(
                                new IOStorageVirtualStockEntry
                                {
                                    Identifier = identifier,
                                    Count = count,
                                    ConditionPercentage = condition
                                });
                        }
                    }
                    catch
                    {
                        snapshot.ReflectionFailures++;
                    }
                }
            }
            catch
            {
                snapshot.Available = false;
                snapshot.ReflectionFailures++;
            }

            return snapshot;
        }
    }
}
