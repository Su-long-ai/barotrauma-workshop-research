using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using Barotrauma;

namespace QuickBuyAllMod
{
    internal sealed class IOStorageVirtualStockEntry
    {
        public ushort OwnerEntityId { get; set; }
        public Item Owner { get; set; }
        public string Identifier { get; set; } = "";
        public int Count { get; set; }
        public float ConditionPercentage { get; set; } = 100f;
    }

    internal sealed class IOStorageVirtualStockSnapshot
    {
        public bool Detected { get; set; }
        public bool Available { get; set; }
        public bool Complete { get; set; }
        public int ScopeManagerReadFailures { get; set; }
        public int ManagersDiscovered { get; set; }
        public int RegistryManagersAdded { get; set; }
        public int RegistryMembersScanned { get; set; }
        public int ManagersSeen { get; set; }
        public int ManagersExcluded { get; set; }
        public int SlotsSeen { get; set; }
        public long TotalVirtualUnits { get; set; }
        public int ReflectionFailures { get; set; }
        public List<string> ExcludedOwnerDiagnostics { get; } =
            new List<string>();
        public List<ushort> ManagerOwnerEntityIds { get; } =
            new List<ushort>();
        public List<IOStorageVirtualStockEntry> Entries { get; } =
            new List<IOStorageVirtualStockEntry>();
    }

    /// <summary>
    /// Read-only adapter over IO Storage's virtual-slot API.
    /// Quick Buy remains fully optional: if IO Storage is absent or its API changes,
    /// this returns an unavailable snapshot and callers keep their physical-only path.
    /// </summary>
    internal sealed class ReferenceObjectComparer : IEqualityComparer<object>
    {
        public static readonly ReferenceObjectComparer Instance =
            new ReferenceObjectComparer();

        private ReferenceObjectComparer() { }

        public new bool Equals(object x, object y) => ReferenceEquals(x, y);

        public int GetHashCode(object obj) =>
            obj == null ? 0 : RuntimeHelpers.GetHashCode(obj);
    }

    internal static class IOStorageVirtualStockReader
    {
        private const string ManagerTypeName =
            "IOStorage.Shared.Components.SlotStackManager";
        private const string IndexTypeName =
            "IOStorage.Shared.Systems.VirtualSourceIndex";

        internal static bool IsProviderDetected()
        {
            try
            {
                return AppDomain.CurrentDomain.GetAssemblies()
                    .Any(a => a.GetType(ManagerTypeName, false) != null);
            }
            catch
            {
                return false;
            }
        }

        internal static bool IsOwnerInPlayerCraftScope(
            Item owner,
            ISet<Item> allowedOwnerItems)
        {
            if (owner == null || owner.Removed) { return false; }
            if (allowedOwnerItems != null && allowedOwnerItems.Contains(owner))
            {
                return true;
            }

            try
            {
                Submarine mainSub = Submarine.MainSub;
                Submarine ownerSub =
                    owner.Submarine ??
                    owner.CurrentHull?.Submarine ??
                    owner.ParentInventory?.Owner?.Submarine;
                if (mainSub == null || ownerSub == null) { return false; }

                if (owner.Submarine != null)
                {
                    return mainSub.IsEntityFoundOnThisSub(
                        owner,
                        includingConnectedSubs: true);
                }

                return
                    mainSub.IsConnectedTo(ownerSub) &&
                    ownerSub.TeamID == mainSub.TeamID &&
                    ownerSub.Info?.Type == mainSub.Info?.Type;
            }
            catch
            {
                return false;
            }
        }

        public static IOStorageVirtualStockSnapshot Read(
            IEnumerable<Item> allowedOwnerItems)
        {
            var snapshot = new IOStorageVirtualStockSnapshot();
            var allowed = new HashSet<Item>(
                (allowedOwnerItems ?? Enumerable.Empty<Item>())
                    .Where(item => item != null && !item.Removed));

            if (allowed.Count == 0 && Submarine.MainSub == null) { return snapshot; }

            try
            {
                Assembly assembly = AppDomain.CurrentDomain.GetAssemblies()
                    .FirstOrDefault(a => a.GetType(ManagerTypeName, false) != null);
                if (assembly == null) { return snapshot; }
                snapshot.Detected = true;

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
                var managers = new HashSet<object>(ReferenceObjectComparer.Instance);
                var scopedManagersFromItemScan =
                    new HashSet<object>(ReferenceObjectComparer.Instance);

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

                // Some managers with valid virtual stock can temporarily drop out
                // of VirtualSourceIndex.GetActiveManagers(). Harvest any backing
                // static registries without assuming a particular private member
                // name. Only actual SlotStackManager instances are accepted.
                int beforeRegistry = managers.Count;
                var visitedRegistryObjects =
                    new HashSet<object>(ReferenceObjectComparer.Instance);

                void HarvestRegistryValue(object value, int depth)
                {
                    if (value == null || depth > 3) { return; }
                    if (managerType.IsInstanceOfType(value))
                    {
                        managers.Add(value);
                        return;
                    }

                    Type valueType = value.GetType();
                    if (valueType == typeof(string)) { return; }

                    if (!valueType.IsValueType &&
                        !visitedRegistryObjects.Add(value))
                    {
                        return;
                    }

                    if (value is IDictionary dictionary)
                    {
                        int seen = 0;
                        foreach (DictionaryEntry entry in dictionary)
                        {
                            HarvestRegistryValue(entry.Key, depth + 1);
                            HarvestRegistryValue(entry.Value, depth + 1);
                            if (++seen >= 10000) { break; }
                        }
                        return;
                    }

                    if (valueType.IsGenericType &&
                        valueType.GetGenericTypeDefinition() == typeof(KeyValuePair<,>))
                    {
                        try
                        {
                            HarvestRegistryValue(
                                valueType.GetProperty("Key")?.GetValue(value),
                                depth + 1);
                            HarvestRegistryValue(
                                valueType.GetProperty("Value")?.GetValue(value),
                                depth + 1);
                        }
                        catch { }
                        return;
                    }

                    if (value is IEnumerable enumerableValue)
                    {
                        int seen = 0;
                        try
                        {
                            foreach (object entry in enumerableValue)
                            {
                                HarvestRegistryValue(entry, depth + 1);
                                if (++seen >= 10000) { break; }
                            }
                        }
                        catch { }
                    }
                }

                foreach (Type registryType in new[] { indexType, managerType })
                {
                    if (registryType == null) { continue; }

                    foreach (FieldInfo field in registryType.GetFields(anyStatic))
                    {
                        try
                        {
                            snapshot.RegistryMembersScanned++;
                            HarvestRegistryValue(field.GetValue(null), 0);
                        }
                        catch { }
                    }

                    foreach (PropertyInfo property in registryType.GetProperties(anyStatic))
                    {
                        if (property.GetIndexParameters().Length != 0 ||
                            property.GetMethod == null)
                        {
                            continue;
                        }

                        string name = property.Name ?? "";
                        if (name.IndexOf("manager", StringComparison.OrdinalIgnoreCase) < 0 &&
                            name.IndexOf("source", StringComparison.OrdinalIgnoreCase) < 0 &&
                            name.IndexOf("index", StringComparison.OrdinalIgnoreCase) < 0 &&
                            name.IndexOf("cache", StringComparison.OrdinalIgnoreCase) < 0 &&
                            name.IndexOf("active", StringComparison.OrdinalIgnoreCase) < 0)
                        {
                            continue;
                        }

                        try
                        {
                            snapshot.RegistryMembersScanned++;
                            HarvestRegistryValue(property.GetValue(null), 0);
                        }
                        catch { }
                    }
                }
                snapshot.RegistryManagersAdded = managers.Count - beforeRegistry;

                // IO Storage's active index is deliberately selective. Merge a
                // real item scan filtered by the effective player-craft domain.
                // Snapshot ItemList first: if the live collection cannot be captured,
                // the caller must defer auto-mutation instead of treating virtual
                // stock as zero and buying duplicates.
                Item[] itemSnapshot = null;
                for (int attempt = 0; attempt < 3 && itemSnapshot == null; attempt++)
                {
                    try { itemSnapshot = Item.ItemList.ToArray(); }
                    catch { snapshot.ReflectionFailures++; }
                }
                if (itemSnapshot == null) { return snapshot; }

                foreach (Item item in itemSnapshot)
                {
                    if (!IsOwnerInPlayerCraftScope(item, allowed)) { continue; }
                    try
                    {
                        object manager = item.Components?.FirstOrDefault(
                            component =>
                                component != null &&
                                managerType.IsInstanceOfType(component));
                        if (manager != null)
                        {
                            managers.Add(manager);
                            scopedManagersFromItemScan.Add(manager);
                        }
                    }
                    catch
                    {
                        snapshot.ReflectionFailures++;
                        snapshot.ScopeManagerReadFailures++;
                    }
                }

                snapshot.ManagersDiscovered = managers.Count;

                foreach (object manager in managers)
                {
                    Item scopedOwner = null;
                    bool ownerInScope = false;
                    try
                    {
                        Item owner = itemProperty.GetValue(manager) as Item;
                        scopedOwner = owner;
                        if (owner == null || owner.Removed)
                        {
                            continue;
                        }

                        ownerInScope = IsOwnerInPlayerCraftScope(owner, allowed);
                        if (!ownerInScope)
                        {
                            snapshot.ManagersExcluded++;
                            if (snapshot.ExcludedOwnerDiagnostics.Count < 8)
                            {
                                string sub = owner.Submarine == null
                                    ? "null"
                                    : owner.Submarine.ID + "/" +
                                      owner.Submarine.TeamID + "/" +
                                      (owner.Submarine.Info?.Type.ToString() ?? "null");
                                string hullSub = owner.CurrentHull?.Submarine == null
                                    ? "null"
                                    : owner.CurrentHull.Submarine.ID + "/" +
                                      owner.CurrentHull.Submarine.TeamID + "/" +
                                      (owner.CurrentHull.Submarine.Info?.Type.ToString() ?? "null");
                                string parentSub = owner.ParentInventory?.Owner?.Submarine == null
                                    ? "null"
                                    : owner.ParentInventory.Owner.Submarine.ID + "/" +
                                      owner.ParentInventory.Owner.Submarine.TeamID + "/" +
                                      (owner.ParentInventory.Owner.Submarine.Info?.Type.ToString() ?? "null");
                                snapshot.ExcludedOwnerDiagnostics.Add(
                                    "owner=" + owner.ID +
                                    ",id=" + owner.Prefab?.Identifier +
                                    ",sub=" + sub +
                                    ",hullSub=" + hullSub +
                                    ",parentSub=" + parentSub);
                            }
                            continue;
                        }

                        snapshot.ManagersSeen++;
                        snapshot.ManagerOwnerEntityIds.Add(owner.ID);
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
                            if (identifier.Length == 0)
                            {
                                // A positive virtual count whose item identity cannot
                                // be resolved is real in-scope stock that QBA cannot
                                // safely account for. Do not silently treat it as zero.
                                snapshot.ScopeManagerReadFailures++;
                                continue;
                            }

                            float condition = 100f;
                            if (getStoredCondition == null)
                            {
                                // Condition participates in public-ammo reserve
                                // weighting. Missing condition capability must make
                                // the snapshot incomplete rather than pretending all
                                // virtual stock is pristine.
                                snapshot.ReflectionFailures++;
                                snapshot.ScopeManagerReadFailures++;
                            }
                            else
                            {
                                try
                                {
                                    float rawCondition = Convert.ToSingle(
                                        getStoredCondition.Invoke(
                                            manager,
                                            new object[] { slot }),
                                        System.Globalization.CultureInfo.InvariantCulture);
                                    if (float.IsNaN(rawCondition) ||
                                        float.IsInfinity(rawCondition))
                                    {
                                        condition = 100f;
                                        snapshot.ReflectionFailures++;
                                        snapshot.ScopeManagerReadFailures++;
                                    }
                                    else
                                    {
                                        condition = Math.Clamp(
                                            rawCondition,
                                            0f,
                                            100f);
                                    }
                                }
                                catch
                                {
                                    condition = 100f;
                                    snapshot.ReflectionFailures++;
                                    snapshot.ScopeManagerReadFailures++;
                                }
                            }

                            snapshot.SlotsSeen++;
                            snapshot.TotalVirtualUnits += count;
                            snapshot.Entries.Add(
                                new IOStorageVirtualStockEntry
                                {
                                    OwnerEntityId = owner.ID,
                                    Owner = owner,
                                    Identifier = identifier,
                                    Count = count,
                                    ConditionPercentage = condition
                                });
                        }
                    }
                    catch
                    {
                        snapshot.ReflectionFailures++;
                        if (scopedManagersFromItemScan.Contains(manager) ||
                            (ownerInScope && scopedOwner != null && !scopedOwner.Removed))
                        {
                            snapshot.ScopeManagerReadFailures++;
                        }
                    }
                }

                snapshot.Complete = snapshot.ScopeManagerReadFailures == 0;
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
