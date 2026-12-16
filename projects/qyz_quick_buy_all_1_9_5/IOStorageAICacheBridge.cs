using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json;
using Barotrauma;
using Barotrauma.Items.Components;
using Barotrauma.Plugins;

[assembly: AssemblyTitle("QYZ IO Storage AI Cache Bridge")]
[assembly: AssemblyVersion("0.1.0")]
[assembly: AssemblyFileVersion("0.1.0")]
[assembly: AssemblyCompany("OpenAI")]
[assembly: AssemblyMetadata("Authors", "OpenAI")]
[assembly: AssemblyMetadata("GameVersion", "1.15.38.1")]

namespace QYZ.QuickBuyAll.AICache
{
    /// <summary>
    /// Dedicated-server companion for IO Storage.
    ///
    /// IO Storage owns virtualization, persistence, condition/quality,
    /// networking and conservation. This bridge deliberately does not duplicate
    /// those responsibilities. It observes bot AIObjectiveGetItem cache misses,
    /// consumes exactly one matching virtual unit, and prefetches that item into
    /// the requesting bot's inventory. The bot's original objective then sees the
    /// item through its normal CheckInventory path and keeps all vanilla equip/use
    /// semantics.
    ///
    /// This is intentionally a cache hierarchy:
    /// virtual IO Storage = cold backing store, bot inventory = tiny hot L1.
    /// Failed or semantically invalid prefetches are removed and atomically
    /// restored to the original virtual slot.
    /// </summary>
    public sealed class IOStorageAICacheBridgePlugin : IBarotraumaPlugin
    {
        private const string MetricsPath = "LocalMods/QYZ_QBA_AICache/cache_metrics.json";
        private ISimpleHookService hooks;
        private readonly IOStorageReflectionApi io = new IOStorageReflectionApi();
        private readonly Dictionary<ushort, ManagerLease> leases = new Dictionary<ushort, ManagerLease>();
        private readonly HashSet<string> pendingPrefetches =
            new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        private readonly Dictionary<string, PendingPrefetchTransaction> pendingPrefetchTransactions =
            new Dictionary<string, PendingPrefetchTransaction>(StringComparer.OrdinalIgnoreCase);
        private readonly HashSet<AIObjectiveGetItem> rejectedPrefetchObjectives =
            new HashSet<AIObjectiveGetItem>();
        private readonly Dictionary<string, long> prefetchRetryAfterMs =
            new Dictionary<string, long>(StringComparer.OrdinalIgnoreCase);
        private readonly Dictionary<ushort, PendingRefillRescan> pendingRefillRescans =
            new Dictionary<ushort, PendingRefillRescan>();
        private static readonly FieldInfo CheckInventoryField =
            typeof(AIObjectiveGetItem).GetField("checkInventory",
                BindingFlags.Instance | BindingFlags.NonPublic);
        private readonly Dictionary<string, ItemPrefab> prefabsById =
            new Dictionary<string, ItemPrefab>(StringComparer.OrdinalIgnoreCase);
        private readonly Dictionary<string, HashSet<string>> itemIdsByTag =
            new Dictionary<string, HashSet<string>>(StringComparer.OrdinalIgnoreCase);

        private readonly CacheMetrics metrics = new CacheMetrics();
        private readonly Dictionary<string, List<SlotRef>> slotIndex =
            new Dictionary<string, List<SlotRef>>(StringComparer.OrdinalIgnoreCase);

        private float pollAccumulator;
        private float indexAccumulator;
        private float metricsAccumulator;
        private bool contentLoaded;
        private Submarine activeMainSub;
        private long roundGeneration;

        private readonly double pollIntervalSeconds = ReadEnvDouble(
            "QYZ_QBA_AI_CACHE_POLL_SECONDS", 0.10, 0.05, 1.0);
        private readonly double indexIntervalSeconds = ReadEnvDouble(
            "QYZ_QBA_AI_CACHE_INDEX_SECONDS", 0.50, 0.10, 5.0);
        private readonly long demandTtlMs = (long)(1000.0 * ReadEnvDouble(
            "QYZ_QBA_AI_CACHE_TTL_SECONDS", 30.0, 1.0, 600.0));
        private readonly int demandPreserveMin = ReadEnvInt(
            "QYZ_QBA_AI_CACHE_PRESERVE_MIN", 8, 1, 16);
        private readonly double metricsIntervalSeconds = ReadEnvDouble(
            "QYZ_QBA_AI_CACHE_METRICS_SECONDS", 5.0, 0.25, 30.0);
        private readonly int maxPrefetchPerPoll = ReadEnvInt(
            "QYZ_QBA_AI_CACHE_MAX_PREFETCH_PER_POLL", 1, 1, 8);
        private readonly int maxHotSourcesPerDemand = ReadEnvInt(
            "QYZ_QBA_AI_CACHE_HOT_SOURCES", 3, 1, 8);
        private readonly long refillRescanTimeoutMs = (long)(1000.0 * ReadEnvDouble(
            "QYZ_QBA_AI_CACHE_REFILL_RESCAN_TIMEOUT_SECONDS", 1.5, 0.25, 10.0));
        private readonly bool directPrefetchEnabled = ReadEnvBool(
            "QYZ_QBA_AI_CACHE_DIRECT_PREFETCH", false);
        private readonly bool adaptivePrefetchEnabled = ReadEnvBool(
            "QYZ_QBA_AI_CACHE_ADAPTIVE_PREFETCH", false);
        private readonly int hybridPrefetchManagerThreshold = ReadEnvInt(
            "QYZ_QBA_AI_CACHE_HYBRID_PREFETCH_MANAGER_THRESHOLD", 128, 32, 5000);

        public void Init()
        {
            hooks = PluginServiceProvider.GetService<ISimpleHookService>();
            hooks.RegisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate);
        }

        public void OnContentLoaded()
        {
            contentLoaded = true;
            BuildPrefabIndexes();
            io.TryInitialize();
            metrics.IoStorageDetected = io.Available;
            WriteMetrics();
        }

        private void OnPreUpdate(float deltaTime)
        {
            if (!contentLoaded) { return; }

            float dt = Math.Max(0f, deltaTime);
            pollAccumulator += dt;
            indexAccumulator += dt;
            metricsAccumulator += dt;

            if (!io.Available)
            {
                io.TryInitialize();
                metrics.IoStorageDetected = io.Available;
            }

            bool inRound = IsInRound();
            SynchronizeRoundGeneration(inRound);
            if (!inRound)
            {
                if (metricsAccumulator >= metricsIntervalSeconds)
                {
                    metricsAccumulator = 0f;
                    WriteMetrics();
                }
                return;
            }

            if (!io.Available) { return; }

            if (indexAccumulator >= indexIntervalSeconds)
            {
                indexAccumulator = 0f;
                RebuildSlotIndex();
            }

            if (pollAccumulator >= pollIntervalSeconds)
            {
                pollAccumulator = 0f;
                PollBotDemands();
                ExpireLeases();
            }

            if (metricsAccumulator >= metricsIntervalSeconds)
            {
                metricsAccumulator = 0f;
                WriteMetrics();
            }
        }

        private static bool IsInRound()
        {
            try { return Screen.Selected == GameMain.GameScreen && Submarine.MainSub != null; }
            catch { return false; }
        }

        private void SynchronizeRoundGeneration(bool inRound)
        {
            Submarine currentMainSub = inRound ? Submarine.MainSub : null;
            if (ReferenceEquals(activeMainSub, currentMainSub)) { return; }

            CancelPendingPrefetchTransactions("round-transition");
            RestoreAllLeases();
            pendingRefillRescans.Clear();
            rejectedPrefetchObjectives.Clear();
            prefetchRetryAfterMs.Clear();
            slotIndex.Clear();

            activeMainSub = currentMainSub;
            roundGeneration = roundGeneration == long.MaxValue ? 1 : roundGeneration + 1;
            metrics.RoundGenerationTransitions++;
        }

        private void CancelPendingPrefetchTransactions(string reason)
        {
            foreach (PendingPrefetchTransaction transaction in
                     pendingPrefetchTransactions.Values.ToArray())
            {
                transaction.Cancelled = true;
                metrics.PendingPrefetchCancelled++;
                if (!transaction.VirtualRestored)
                {
                    transaction.VirtualRestored = RestoreConsumedVirtual(
                        transaction.Slot,
                        transaction.ItemType,
                        transaction.Condition,
                        transaction.Quality,
                        reason);
                }
            }

            pendingPrefetchTransactions.Clear();
            pendingPrefetches.Clear();
        }

        private void BuildPrefabIndexes()
        {
            prefabsById.Clear();
            itemIdsByTag.Clear();

            try
            {
                foreach (ItemPrefab prefab in ItemPrefab.Prefabs)
                {
                    if (prefab == null) { continue; }
                    string id = Normalize(prefab.Identifier.ToString());
                    if (string.IsNullOrWhiteSpace(id)) { continue; }
                    prefabsById[id] = prefab;

                    try
                    {
                        foreach (Identifier tag in prefab.Tags)
                        {
                            string t = Normalize(tag.ToString());
                            if (string.IsNullOrWhiteSpace(t)) { continue; }
                            if (!itemIdsByTag.TryGetValue(t, out HashSet<string> ids))
                            {
                                ids = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                                itemIdsByTag[t] = ids;
                            }
                            ids.Add(id);
                        }
                    }
                    catch { }
                }
            }
            catch (Exception ex)
            {
                metrics.LastError = "prefab-index:" + ex.GetBaseException().Message;
            }
        }

        private void RebuildSlotIndex()
        {
            Stopwatch sw = Stopwatch.StartNew();
            slotIndex.Clear();
            int managerCount = 0;
            int virtualSlots = 0;
            long virtualUnits = 0;

            try
            {
                foreach (object manager in io.GetActiveManagers())
                {
                    if (manager == null) { continue; }
                    managerCount++;
                    Item owner = io.GetManagerItem(manager);
                    if (owner == null || owner.Removed) { continue; }

                    int capacity = io.GetCapacity(manager);
                    for (int slot = 0; slot < capacity; slot++)
                    {
                        Identifier type = io.GetResolvedItemType(manager, slot);
                        if (type.IsEmpty) { continue; }

                        string id = Normalize(type.ToString());
                        if (string.IsNullOrWhiteSpace(id)) { continue; }

                        int virtualCount = Math.Max(0, io.GetVirtualCount(manager, slot));
                        if (virtualCount <= 0) { continue; }

                        virtualSlots++;
                        virtualUnits += virtualCount;

                        if (!slotIndex.TryGetValue(id, out List<SlotRef> refs))
                        {
                            refs = new List<SlotRef>();
                            slotIndex[id] = refs;
                        }
                        refs.Add(new SlotRef
                        {
                            Manager = manager,
                            Owner = owner,
                            Slot = slot,
                            ItemId = id,
                            VirtualCount = virtualCount
                        });
                    }
                }

                metrics.ManagerCount = managerCount;
                metrics.IndexedItemTypes = slotIndex.Count;
                metrics.VirtualSlots = virtualSlots;
                metrics.VirtualUnitsObserved = virtualUnits;
                metrics.IndexRebuilds++;
                metrics.FallbackManagerScans = io.FallbackScans;
                metrics.FallbackManagerCacheHits = io.FallbackCacheHits;
            }
            catch (Exception ex)
            {
                metrics.ReflectionFailures++;
                metrics.LastError = "slot-index:" + ex.GetBaseException().Message;
                io.MarkFailure(ex);
            }
            finally
            {
                sw.Stop();
                metrics.MaxIndexMs = Math.Max(metrics.MaxIndexMs, sw.Elapsed.TotalMilliseconds);
            }
        }

        private void PollBotDemands()
        {
            Stopwatch sw = Stopwatch.StartNew();
            metrics.Polls++;
            int prefetchesThisPoll = 0;

            try
            {
                foreach (Character character in Character.CharacterList)
                {
                    if (character == null || character.IsDead || !character.IsBot ||
                        character.TeamID != CharacterTeamType.Team1 ||
                        !(character.AIController is HumanAIController controller))
                    {
                        continue;
                    }

                    metrics.BotsObserved++;

                    AIObjectiveGetItem getItem =
                        controller.ObjectiveManager?.GetLastActiveObjective<AIObjectiveGetItem>();
                    if (getItem == null)
                    {
                        continue;
                    }

                    metrics.GetItemObjectives++;
                    if (getItem.TargetItem == null) { metrics.UnresolvedGetItemObjectives++; }

                    if (!directPrefetchEnabled &&
                        pendingRefillRescans.TryGetValue(
                            character.ID,
                            out PendingRefillRescan pendingRescan))
                    {
                        if (!ReferenceEquals(pendingRescan.Objective, getItem) ||
                            getItem.TargetItem != null)
                        {
                            pendingRefillRescans.Remove(character.ID);
                        }
                        else
                        {
                            bool ready = pendingRescan.Sources.Any(
                                source =>
                                    CountPhysicalSourceItems(source.Source) >
                                    source.PhysicalBefore);
                            bool timedOut =
                                Environment.TickCount64 -
                                pendingRescan.QueuedAtMs >=
                                refillRescanTimeoutMs;
                            if (!ready && !timedOut)
                            {
                                metrics.RefillRescanAwaitPolls++;
                                continue;
                            }

                            pendingRefillRescans.Remove(character.ID);
                            getItem.Reset();
                            metrics.ObjectiveSearchResets++;
                            if (ready)
                            {
                                metrics.RefillReadySearchResets++;
                            }
                            else
                            {
                                metrics.RefillTimeoutSearchResets++;
                            }
                            // Give vanilla AI one full update after Reset() before
                            // touching the same objective again.
                            continue;
                        }
                    }

                    string[] requests = getItem.IdentifiersOrTags?
                        .Select(x => Normalize(x.ToString()))
                        .Where(x => !string.IsNullOrWhiteSpace(x))
                        .Distinct(StringComparer.OrdinalIgnoreCase)
                        .ToArray() ?? Array.Empty<string>();

                    if (requests.Length == 0) { continue; }

                    // Once vanilla AI has selected a concrete real item, stop
                    // touching the cache for this objective. Repeated Reset() calls
                    // here would invalidate a valid target before the bot can walk
                    // to and pick it up.
                    if (!directPrefetchEnabled && getItem.TargetItem != null)
                    {
                        continue;
                    }

                    bool adaptivePrefetch =
                        adaptivePrefetchEnabled &&
                        !directPrefetchEnabled &&
                        metrics.ManagerCount >= hybridPrefetchManagerThreshold;
                    bool usePrefetch = directPrefetchEnabled || adaptivePrefetch;

                    List<SlotRef> hotSources = FindBestSlots(
                        requests,
                        character,
                        getItem,
                        usePrefetch ? 1 : maxHotSourcesPerDemand);
                    if (hotSources.Count == 0)
                    {
                        metrics.CacheMissNoVirtualSource++;
                        continue;
                    }

                    SlotRef best = hotSources[0];
                    metrics.VirtualDemandMatches++;

                    if (usePrefetch)
                    {
                        bool canPrefetch = CanUseL1Prefetch(
                            getItem,
                            character,
                            best,
                            requireLocalSource: adaptivePrefetch);
                        bool budgetAvailable =
                            prefetchesThisPoll < maxPrefetchPerPoll;

                        if (adaptivePrefetch)
                        {
                            metrics.HybridPrefetchActivations++;
                        }

                        if (canPrefetch && budgetAvailable)
                        {
                            if (adaptivePrefetch)
                            {
                                metrics.HybridPrefetchAttempts++;
                            }

                            if (TryPrefetchToBot(
                                best,
                                character,
                                getItem,
                                adaptivePrefetch))
                            {
                                prefetchesThisPoll++;
                                continue;
                            }

                            metrics.PrefetchSkipped++;
                        }
                        else if (!budgetAvailable)
                        {
                            metrics.PrefetchBudgetDeferrals++;
                        }

                        // Explicit direct mode preserves its historical semantics:
                        // unsupported or budget-deferred objectives wait for a later
                        // poll. Adaptive mode is fail-soft and falls through to the
                        // vanilla-compatible bump/refill path below.
                        if (directPrefetchEnabled)
                        {
                            continue;
                        }

                        metrics.HybridPrefetchFallbackBumps++;
                    }

                    // Normal production path: warm a bounded physical working set at
                    // nearby legal sources and let vanilla AI acquire the real item.
                    // On very large storage graphs this is also the fail-soft fallback
                    // when adaptive prefetch cannot legally satisfy an objective.
                    // Ranked sources are fallbacks, not a simultaneous fanout.
                    // A floor increase can cause an asynchronous refill even if
                    // TryImmediateRefill does not queue one during this call.
                    foreach (SlotRef source in hotSources)
                    {
                        int physicalBefore = CountPhysicalSourceItems(source);
                        metrics.HotSourceTouches++;
                        bool refillQueued = TouchAndRefill(source, out bool floorRaised);
                        if (!refillQueued && !floorRaised) { continue; }

                        pendingRefillRescans[character.ID] =
                            new PendingRefillRescan
                            {
                                Objective = getItem,
                                Sources = new List<PendingRefillSource>
                                {
                                    new PendingRefillSource
                                    {
                                        Source = source,
                                        PhysicalBefore = physicalBefore
                                    }
                                },
                                QueuedAtMs = Environment.TickCount64
                            };
                        metrics.RefillRescansScheduled++;
                        break;
                    }
                }
            }
            catch (Exception ex)
            {
                metrics.ReflectionFailures++;
                metrics.LastError = "poll:" + ex.GetBaseException().Message;
                io.MarkFailure(ex);
            }
            finally
            {
                sw.Stop();
                metrics.TotalPollMs += sw.Elapsed.TotalMilliseconds;
                metrics.MaxPollMs = Math.Max(metrics.MaxPollMs, sw.Elapsed.TotalMilliseconds);
            }
        }

        private List<SlotRef> FindBestSlots(
            IEnumerable<string> requests,
            Character character,
            AIObjectiveGetItem objective,
            int maxCount)
        {
            int limit = Math.Max(1, maxCount);
            var ranked = new List<(SlotRef slot, float distanceSq)>(limit);
            var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            bool foundDirectRequest = false;

            foreach (string request in requests)
            {
                bool directRequest = slotIndex.ContainsKey(request);
                foreach (string itemId in ExpandRequest(request))
                {
                    if (!slotIndex.TryGetValue(itemId, out List<SlotRef> refs))
                    {
                        continue;
                    }

                    foreach (SlotRef candidate in refs)
                    {
                        if (candidate == null || candidate.Owner == null ||
                            candidate.Owner.Removed || candidate.VirtualCount <= 0)
                        {
                            continue;
                        }

                        if (!IsSourceInVanillaSearchDomain(
                                candidate.Owner,
                                character,
                                objective))
                        {
                            continue;
                        }

                        string key = candidate.Owner.ID + ":" + candidate.Slot;
                        if (!seen.Add(key))
                        {
                            continue;
                        }

                        float d = 0f;
                        try
                        {
                            var a = candidate.Owner.WorldPosition;
                            var b = character.WorldPosition;
                            float dx = a.X - b.X;
                            float dy = a.Y - b.Y;
                            d = dx * dx + dy * dy;
                        }
                        catch { }

                        int insertAt = ranked.Count;
                        while (insertAt > 0 &&
                               ranked[insertAt - 1].distanceSq > d)
                        {
                            insertAt--;
                        }

                        if (insertAt < limit)
                        {
                            ranked.Insert(insertAt, (candidate, d));
                            if (ranked.Count > limit)
                            {
                                ranked.RemoveAt(limit);
                            }
                        }
                    }
                }

                if (directRequest && ranked.Count > 0)
                {
                    foundDirectRequest = true;
                    break;
                }
            }

            if (!foundDirectRequest && ranked.Count == 0)
            {
                return new List<SlotRef>();
            }

            return ranked.Select(x => x.slot).ToList();
        }

        private bool IsSourceInVanillaSearchDomain(
            Item sourceOwner,
            Character character,
            AIObjectiveGetItem objective)
        {
            if (sourceOwner == null || character == null || objective == null)
            {
                metrics.SourceScopeRejections++;
                return false;
            }

            Submarine mySub = character.Submarine;
            Submarine sourceSub =
                sourceOwner.Submarine ??
                sourceOwner.CurrentHull?.Submarine ??
                sourceOwner.ParentInventory?.Owner?.Submarine;

            bool inSearchDomain = false;
            if (mySub != null && sourceSub != null)
            {
                if (sourceOwner.Submarine != null)
                {
                    inSearchDomain = mySub.IsEntityFoundOnThisSub(
                        sourceOwner,
                        includingConnectedSubs: true);
                }
                else
                {
                    // A loose portable box may have no Item.Submarine even though
                    // CurrentHull or its parent inventory places it on this craft.
                    inSearchDomain =
                        mySub.IsConnectedTo(sourceSub) &&
                        sourceSub.TeamID == mySub.TeamID &&
                        sourceSub.Info?.Type == mySub.Info?.Type;
                }
            }

            if (!inSearchDomain)
            {
                metrics.SourceScopeRejections++;
                return false;
            }

            if (sourceSub == null ||
                !character.IsOnFriendlyTeam(sourceSub.TeamID))
            {
                metrics.SourceTeamRejections++;
                return false;
            }

            // Virtualized units do not expose their own Illegitimate flag.
            // Requiring the carrier itself to be legitimate is conservative and
            // prevents the cache from turning a forbidden storage box into a
            // free remote source when stealing is disabled.
            if (!objective.AllowStealing && sourceOwner.Illegitimate)
            {
                metrics.SourceIllegitimateRejections++;
                return false;
            }

            return true;
        }

        private IEnumerable<string> ExpandRequest(string request)
        {
            if (slotIndex.ContainsKey(request))
            {
                yield return request;
                yield break;
            }

            if (itemIdsByTag.TryGetValue(request, out HashSet<string> ids))
            {
                foreach (string id in ids)
                {
                    if (slotIndex.ContainsKey(id)) { yield return id; }
                }
            }
        }


        private bool CanUseL1Prefetch(
            AIObjectiveGetItem getItem,
            Character character,
            SlotRef source,
            bool requireLocalSource)
        {
            if (getItem == null || character == null || character.Removed ||
                character.IsDead || character.Inventory == null ||
                Entity.Spawner == null)
            {
                return false;
            }

            // Production adaptive prefetch must never become a remote-teleport
            // shortcut around vanilla navigation. Only allow its fast path when
            // the virtual source is already in the bot's current hull and is
            // accessible to that character. Explicit direct-prefetch mode is a
            // diagnostic path and intentionally retains its historical semantics.
            if (requireLocalSource)
            {
                try
                {
                    if (source?.Owner == null ||
                        source.Owner.Removed ||
                        source.Owner.CurrentHull == null ||
                        character.CurrentHull == null ||
                        !ReferenceEquals(source.Owner.CurrentHull, character.CurrentHull) ||
                        !source.Owner.HasAccess(character))
                    {
                        return false;
                    }
                }
                catch
                {
                    return false;
                }
            }

            if (getItem.ItemCount <= 1 && getItem.TargetItem != null)
            {
                return false;
            }

            if (getItem.ItemCount > 1 &&
                CountMatchingInventoryItems(character, getItem) >= getItem.ItemCount)
            {
                return false;
            }

            if (rejectedPrefetchObjectives.Contains(getItem))
            {
                metrics.PrefetchBlockedObjectiveHits++;
                return false;
            }

            // The vanilla objective must actually be configured to inspect its own
            // inventory. Otherwise injecting there would change objective semantics.
            if (CheckInventoryField == null)
            {
                metrics.CheckInventoryReflectionMissing++;
                return false;
            }

            bool checkInventory;
            try
            {
                checkInventory = Convert.ToBoolean(CheckInventoryField.GetValue(getItem));
            }
            catch
            {
                metrics.CheckInventoryReflectionFailures++;
                return false;
            }

            if (!checkInventory || getItem.EvaluateAllItems)
            {
                metrics.PrefetchUnsupportedObjective++;
                return false;
            }

            return true;
        }

        private bool TryPrefetchToBot(
            SlotRef slot,
            Character character,
            AIObjectiveGetItem getItem,
            bool hybridPrefetch)
        {
            if (slot == null || slot.Manager == null || slot.Owner == null ||
                slot.Owner.Removed || slot.VirtualCount <= 0 ||
                character?.Inventory == null || getItem == null)
            {
                return false;
            }

            if (!IsCurrentSlotForConsume(slot))
            {
                metrics.StaleSlotRejections++;
                return false;
            }

            string key = roundGeneration + ":" + character.ID + ":" + slot.ItemId;
            long nowMs = Environment.TickCount64;
            if (prefetchRetryAfterMs.TryGetValue(key, out long retryAt) &&
                nowMs < retryAt)
            {
                metrics.PrefetchCooldownHits++;
                return true;
            }
            prefetchRetryAfterMs.Remove(key);

            if (!pendingPrefetches.Add(key))
            {
                metrics.PrefetchSingleFlightHits++;
                return true;
            }

            ItemPrefab prefab = ResolvePrefab(slot.ItemId);
            if (prefab == null)
            {
                pendingPrefetches.Remove(key);
                metrics.PrefetchMissingPrefab++;
                return false;
            }

            float condition;
            int quality;
            try
            {
                condition = io.GetResolvedStoredCondition(slot.Manager, slot.Slot);
                quality = io.GetResolvedStoredQuality(slot.Manager, slot.Slot);
            }
            catch (Exception ex)
            {
                pendingPrefetches.Remove(key);
                metrics.ReflectionFailures++;
                metrics.LastError = "prefetch-template:" + ex.GetBaseException().Message;
                return false;
            }

            // Fail closed before consuming virtual stock if the template cannot
            // satisfy the objective's obvious condition/inventory constraints.
            if (condition < getItem.TargetCondition)
            {
                pendingPrefetches.Remove(key);
                rejectedPrefetchObjectives.Add(getItem);
                metrics.PrefetchConditionRejected++;
                metrics.PrefetchInventoryOrConditionRejected++;
                return false;
            }

            if (!character.Inventory.CanProbablyBePut(prefab, condition, quality))
            {
                pendingPrefetches.Remove(key);
                prefetchRetryAfterMs[key] = nowMs + 2000;
                metrics.PrefetchInventoryRejected++;
                metrics.PrefetchInventoryOrConditionRejected++;
                return true;
            }

            if (!IsCurrentSlotForConsume(slot))
            {
                pendingPrefetches.Remove(key);
                metrics.StaleSlotRejections++;
                return false;
            }

            Identifier itemType = prefab.Identifier;
            if (!io.TryConsumeVirtualCount(slot.Manager, slot.Slot, 1, itemType))
            {
                pendingPrefetches.Remove(key);
                metrics.PrefetchConsumeFailures++;
                return false;
            }

            io.FinalizeMutation(slot.Manager, slot.Slot, "qyz-ai-cache-consume");
            metrics.PrefetchVirtualConsumed++;

            var transaction = new PendingPrefetchTransaction
            {
                Key = key,
                Generation = roundGeneration,
                MainSub = activeMainSub,
                Character = character,
                Slot = slot,
                ItemType = itemType,
                Condition = condition,
                Quality = quality
            };
            pendingPrefetchTransactions[key] = transaction;

            try
            {
                Entity.Spawner.AddItemToSpawnQueue(
                    prefab,
                    character.Inventory,
                    condition: condition,
                    quality: quality,
                    onSpawned: spawned =>
                    {
                        pendingPrefetches.Remove(key);
                        try
                        {
                            bool generationStillCurrent =
                                !transaction.Cancelled &&
                                transaction.Generation == roundGeneration &&
                                ReferenceEquals(transaction.MainSub, activeMainSub) &&
                                ReferenceEquals(transaction.Character, character);
                            if (!generationStillCurrent)
                            {
                                metrics.PrefetchGenerationAbandons++;
                                RollbackSpawnedPrefetch(
                                    spawned,
                                    slot,
                                    itemType,
                                    condition,
                                    quality,
                                    transaction);
                                return;
                            }

                            bool objectiveStillActive =
                                character.AIController is HumanAIController activeController &&
                                ReferenceEquals(
                                    activeController.ObjectiveManager?.GetActiveObjective(),
                                    getItem);

                            bool inExpectedInventory =
                                spawned != null &&
                                !spawned.Removed &&
                                spawned.ParentInventory == character.Inventory;

                            bool semanticMatch =
                                inExpectedInventory &&
                                objectiveStillActive &&
                                SpawnedItemSatisfiesObjective(
                                    spawned, character, getItem);

                            if (semanticMatch)
                            {
                                pendingPrefetchTransactions.Remove(key);
                                prefetchRetryAfterMs.Remove(key);
                                metrics.PrefetchSucceeded++;
                                if (hybridPrefetch)
                                {
                                    metrics.HybridPrefetchSucceeded++;
                                }
                                return;
                            }

                            if (inExpectedInventory &&
                                objectiveStillActive &&
                                !semanticMatch)
                            {
                                // Same objective + valid inventory placement but
                                // objective-specific semantics rejected the item
                                // (ItemFilter/ignored tag/RequireNonEmpty/etc).
                                // Remember this objective so we do not thrash.
                                rejectedPrefetchObjectives.Add(getItem);
                                metrics.PrefetchObjectiveBlockedAfterValidation++;
                            }

                            metrics.PrefetchValidationRollbacks++;
                            RollbackSpawnedPrefetch(
                                spawned,
                                slot,
                                itemType,
                                condition,
                                quality,
                                transaction);
                        }
                        catch (Exception callbackEx)
                        {
                            metrics.PrefetchCallbackFailures++;
                            metrics.LastError =
                                "prefetch-callback:" +
                                callbackEx.GetBaseException().Message;
                            RollbackSpawnedPrefetch(
                                spawned,
                                slot,
                                itemType,
                                condition,
                                quality,
                                transaction);
                        }
                    },
                    spawnIfInventoryFull: true);

                metrics.PrefetchQueued++;
                return true;
            }
            catch (Exception ex)
            {
                pendingPrefetches.Remove(key);
                pendingPrefetchTransactions.Remove(key);
                transaction.Cancelled = true;
                if (!transaction.VirtualRestored)
                {
                    transaction.VirtualRestored = RestoreConsumedVirtual(
                        slot,
                        itemType,
                        condition,
                        quality,
                        "spawn-queue-failure");
                }
                metrics.PrefetchQueueFailures++;
                metrics.LastError =
                    "prefetch-queue:" + ex.GetBaseException().Message;
                return false;
            }
        }

        private int CountMatchingInventoryItems(
            Character character,
            AIObjectiveGetItem objective)
        {
            if (character?.Inventory == null || objective == null)
            {
                return 0;
            }

            int count = 0;
            try
            {
                foreach (Item item in character.Inventory.AllItems)
                {
                    if (SpawnedItemSatisfiesObjective(item, character, objective))
                    {
                        count++;
                    }
                }
            }
            catch { }
            return count;
        }

        private bool SpawnedItemSatisfiesObjective(
            Item item,
            Character character,
            AIObjectiveGetItem objective)
        {
            if (item == null || objective == null || character == null)
            {
                return false;
            }

            try
            {
                bool identifierMatch =
                    objective.IdentifiersOrTags != null &&
                    (item.HasIdentifierOrTags(objective.IdentifiersOrTags) ||
                     (objective.AllowVariants &&
                      !item.Prefab.VariantOf.IsEmpty &&
                      objective.IdentifiersOrTags.Contains(item.Prefab.VariantOf)));

                if (!identifierMatch) { return false; }
                if (!item.HasAccess(character)) { return false; }
                if (objective.ignoredItems.Contains(item)) { return false; }
                if (objective.ignoredIdentifiersOrTags != null &&
                    item.HasIdentifierOrTags(objective.ignoredIdentifiersOrTags))
                {
                    return false;
                }
                if (item.Condition < objective.TargetCondition) { return false; }
                if (objective.ItemFilter != null && !objective.ItemFilter(item))
                {
                    return false;
                }
                if (objective.RequireNonEmpty &&
                    item.Components.Any(component => component.IsEmpty(character)))
                {
                    return false;
                }
                return true;
            }
            catch
            {
                return false;
            }
        }

        private bool IsCurrentSlotForConsume(SlotRef slot)
        {
            if (slot?.Manager == null || slot.Owner == null || slot.Owner.Removed ||
                slot.Slot < 0)
            {
                return false;
            }

            try
            {
                if (!ReferenceEquals(io.GetManagerItem(slot.Manager), slot.Owner))
                {
                    return false;
                }
                if (slot.Slot >= io.GetCapacity(slot.Manager)) { return false; }

                string currentId = Normalize(
                    io.GetResolvedItemType(slot.Manager, slot.Slot).ToString());
                return string.Equals(
                           currentId,
                           slot.ItemId,
                           StringComparison.OrdinalIgnoreCase) &&
                       io.GetVirtualCount(slot.Manager, slot.Slot) > 0;
            }
            catch
            {
                return false;
            }
        }

        private bool IsSafeRestoreTarget(SlotRef slot, Identifier itemType)
        {
            if (slot?.Manager == null || slot.Owner == null || slot.Owner.Removed ||
                slot.Slot < 0)
            {
                return false;
            }

            try
            {
                if (!ReferenceEquals(io.GetManagerItem(slot.Manager), slot.Owner))
                {
                    return false;
                }
                if (slot.Slot >= io.GetCapacity(slot.Manager)) { return false; }

                string currentId = Normalize(
                    io.GetResolvedItemType(slot.Manager, slot.Slot).ToString());
                string expectedId = Normalize(itemType.ToString());
                return string.IsNullOrWhiteSpace(currentId) ||
                       string.Equals(
                           currentId,
                           expectedId,
                           StringComparison.OrdinalIgnoreCase);
            }
            catch
            {
                return false;
            }
        }

        private void RollbackSpawnedPrefetch(
            Item spawned,
            SlotRef slot,
            Identifier itemType,
            float condition,
            int quality,
            PendingPrefetchTransaction transaction)
        {
            void RestoreOnce(string reason)
            {
                if (transaction != null && transaction.VirtualRestored) { return; }
                bool restored = RestoreConsumedVirtual(
                    slot, itemType, condition, quality, reason);
                if (transaction != null) { transaction.VirtualRestored = restored; }
            }

            void CompleteRollback()
            {
                if (transaction != null)
                {
                    pendingPrefetchTransactions.Remove(transaction.Key);
                }
            }

            if (spawned == null || spawned.Removed || Entity.Spawner == null)
            {
                RestoreOnce("spawn-invalid");
                CompleteRollback();
                return;
            }

            try
            {
                Entity.Spawner.AddItemToRemoveQueue(
                    spawned,
                    _ =>
                    {
                        RestoreOnce("spawn-rollback");
                        CompleteRollback();
                    });
            }
            catch (Exception ex)
            {
                RestoreOnce("remove-queue-failure");
                CompleteRollback();
                metrics.PrefetchCallbackFailures++;
                metrics.LastError =
                    "prefetch-remove-queue:" + ex.GetBaseException().Message;
            }
        }

        private bool RestoreConsumedVirtual(
            SlotRef slot,
            Identifier itemType,
            float condition,
            int quality,
            string reason)
        {
            try
            {
                if (!IsSafeRestoreTarget(slot, itemType))
                {
                    metrics.PrefetchRestoreStaleTargetRejections++;
                    metrics.PrefetchRestoreFailures++;
                    return false;
                }

                if (io.TryRestoreVirtualCount(
                        slot.Manager,
                        slot.Slot,
                        1,
                        itemType,
                        condition,
                        quality))
                {
                    io.FinalizeMutation(
                        slot.Manager,
                        slot.Slot,
                        "qyz-ai-cache-" + reason);
                    metrics.PrefetchVirtualRestored++;
                    return true;
                }

                metrics.PrefetchRestoreFailures++;
                return false;
            }
            catch (Exception ex)
            {
                metrics.PrefetchRestoreFailures++;
                metrics.LastError =
                    "prefetch-restore:" + ex.GetBaseException().Message;
                return false;
            }
        }

        private ItemPrefab ResolvePrefab(string itemId)
        {
            string id = Normalize(itemId);
            if (string.IsNullOrWhiteSpace(id)) { return null; }

            if (prefabsById.TryGetValue(id, out ItemPrefab cached) &&
                cached != null)
            {
                return cached;
            }

            ItemPrefab resolved = null;
            try
            {
                resolved = ItemPrefab.Prefabs.FirstOrDefault(prefab =>
                    prefab != null &&
                    string.Equals(
                        Normalize(prefab.Identifier.ToString()),
                        id,
                        StringComparison.OrdinalIgnoreCase));
            }
            catch { }

            if (resolved != null)
            {
                prefabsById[id] = resolved;
                try
                {
                    foreach (Identifier tag in resolved.Tags)
                    {
                        string t = Normalize(tag.ToString());
                        if (string.IsNullOrWhiteSpace(t)) { continue; }
                        if (!itemIdsByTag.TryGetValue(t, out HashSet<string> ids))
                        {
                            ids = new HashSet<string>(
                                StringComparer.OrdinalIgnoreCase);
                            itemIdsByTag[t] = ids;
                        }
                        ids.Add(id);
                    }
                }
                catch { }
            }

            return resolved;
        }

        private static int CountPhysicalSourceItems(SlotRef source)
        {
            if (source?.Owner == null || source.Owner.Removed ||
                string.IsNullOrWhiteSpace(source.ItemId))
            {
                return 0;
            }

            try
            {
                ItemContainer container =
                    source.Owner.GetComponent<ItemContainer>();
                if (container?.Inventory == null) { return 0; }
                return container.Inventory.AllItems.Count(item =>
                    item != null &&
                    !item.Removed &&
                    string.Equals(
                        Normalize(item.Prefab?.Identifier.ToString()),
                        source.ItemId,
                        StringComparison.OrdinalIgnoreCase));
            }
            catch
            {
                return 0;
            }
        }

        private bool TouchAndRefill(SlotRef slot, out bool floorRaised)
        {
            floorRaised = false;
            ushort ownerId = slot.Owner.ID;
            long nowMs = Environment.TickCount64;

            leases.TryGetValue(ownerId, out ManagerLease lease);
            if (lease != null &&
                (!ReferenceEquals(lease.Manager, slot.Manager) ||
                 !ReferenceEquals(lease.Owner, slot.Owner)))
            {
                TryRestoreLease(lease);
                leases.Remove(ownerId);
                lease = null;
                metrics.ManagerLeaseRebinds++;
            }

            if (lease == null)
            {
                int originalMin = io.GetPreserveMin(slot.Manager);
                int originalMax = io.GetPreserveMax(slot.Manager);
                lease = new ManagerLease
                {
                    Manager = slot.Manager,
                    Owner = slot.Owner,
                    OriginalMin = originalMin,
                    OriginalMax = originalMax,
                    AppliedMin = originalMin,
                    AppliedMax = originalMax
                };
                leases[ownerId] = lease;
            }

            lease.LastDemandMs = nowMs;
            lease.DemandCount++;

            int currentMin = io.GetPreserveMin(slot.Manager);
            int currentMax = io.GetPreserveMax(slot.Manager);
            if (currentMin < demandPreserveMin)
            {
                int appliedMax = currentMax >= 0 ? Math.Max(currentMax, demandPreserveMin) : currentMax;
                if (io.SetPreserveBounds(slot.Manager, demandPreserveMin, appliedMax))
                {
                    lease.AppliedMin = demandPreserveMin;
                    lease.AppliedMax = appliedMax;
                    floorRaised = true;
                    metrics.ManagerBumps++;
                }
            }

            metrics.ImmediateRefillCalls++;
            bool queued = io.TryImmediateRefill(
                slot.Manager,
                slot.Slot,
                "qyz-ai-cache");
            if (queued)
            {
                metrics.ImmediateRefillQueued++;
            }
            return queued;
        }

        private void ExpireLeases()
        {
            if (leases.Count == 0) { return; }

            long now = Environment.TickCount64;
            var expired = new List<ushort>();
            foreach (KeyValuePair<ushort, ManagerLease> pair in leases)
            {
                ManagerLease lease = pair.Value;
                if (lease == null || lease.Owner == null || lease.Owner.Removed)
                {
                    expired.Add(pair.Key);
                    continue;
                }

                if (now - lease.LastDemandMs < demandTtlMs) { continue; }

                TryRestoreLease(lease);
                expired.Add(pair.Key);
            }

            foreach (ushort id in expired) { leases.Remove(id); }
        }

        private void RestoreAllLeases()
        {
            foreach (ManagerLease lease in leases.Values)
            {
                TryRestoreLease(lease);
            }
            leases.Clear();
        }

        private void TryRestoreLease(ManagerLease lease)
        {
            if (lease?.Manager == null || lease.Owner == null || lease.Owner.Removed) { return; }

            try
            {
                int currentMin = io.GetPreserveMin(lease.Manager);
                int currentMax = io.GetPreserveMax(lease.Manager);

                // Do not overwrite a user's later manual tuner change. We restore only
                // values that still equal the bridge-applied values.
                int restoreMin = currentMin == lease.AppliedMin ? lease.OriginalMin : currentMin;
                int restoreMax = currentMax == lease.AppliedMax ? lease.OriginalMax : currentMax;

                if (io.SetPreserveBounds(lease.Manager, restoreMin, restoreMax))
                {
                    metrics.ManagerRestores++;
                }
            }
            catch (Exception ex)
            {
                metrics.ReflectionFailures++;
                metrics.LastError = "restore:" + ex.GetBaseException().Message;
            }
        }

        private void WriteMetrics()
        {
            try
            {
                string directory = Path.GetDirectoryName(MetricsPath);
                if (!string.IsNullOrWhiteSpace(directory)) { Directory.CreateDirectory(directory); }
                metrics.ActiveLeases = leases.Count;
                metrics.PollAverageMs = metrics.Polls > 0 ? metrics.TotalPollMs / metrics.Polls : 0.0;
                metrics.TimestampUtc = DateTime.UtcNow.ToString("O");
                metrics.PollIntervalSeconds = pollIntervalSeconds;
                metrics.IndexIntervalSeconds = indexIntervalSeconds;
                metrics.DemandTtlMs = demandTtlMs;
                metrics.DemandPreserveMin = demandPreserveMin;
                metrics.MetricsIntervalSeconds = metricsIntervalSeconds;
                metrics.MaxPrefetchPerPoll = maxPrefetchPerPoll;
                metrics.MaxHotSourcesPerDemand = maxHotSourcesPerDemand;
                metrics.RefillRescanTimeoutMs = refillRescanTimeoutMs;
                metrics.DirectPrefetchEnabled = directPrefetchEnabled;
                metrics.AdaptivePrefetchEnabled = adaptivePrefetchEnabled;
                metrics.HybridPrefetchManagerThreshold =
                    hybridPrefetchManagerThreshold;
                WriteTextAtomically(MetricsPath, JsonSerializer.Serialize(metrics,
                    new JsonSerializerOptions { WriteIndented = true }));
            }
            catch { }
        }

        public void Dispose()
        {
            try { CancelPendingPrefetchTransactions("dispose"); } catch { }
            try { RestoreAllLeases(); } catch { }
            pendingRefillRescans.Clear();
            rejectedPrefetchObjectives.Clear();
            prefetchRetryAfterMs.Clear();
            slotIndex.Clear();
            activeMainSub = null;
            roundGeneration = roundGeneration == long.MaxValue ? 1 : roundGeneration + 1;
            try { hooks?.DeregisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate); } catch { }
            WriteMetrics();
        }

        private static void WriteTextAtomically(string path, string contents)
        {
            string tempPath = path + ".tmp";
            File.WriteAllText(tempPath, contents);
            File.Move(tempPath, path, true);
        }

        private static string Normalize(string value)
            => (value ?? "").Trim().ToLowerInvariant();

        private static double ReadEnvDouble(string name, double fallback, double min, double max)
        {
            string raw = Environment.GetEnvironmentVariable(name);
            if (!double.TryParse(raw, System.Globalization.NumberStyles.Float,
                System.Globalization.CultureInfo.InvariantCulture, out double value))
            {
                value = fallback;
            }
            return Math.Max(min, Math.Min(max, value));
        }

        private static int ReadEnvInt(string name, int fallback, int min, int max)
        {
            string raw = Environment.GetEnvironmentVariable(name);
            if (!int.TryParse(raw, out int value)) { value = fallback; }
            return Math.Max(min, Math.Min(max, value));
        }

        private static bool ReadEnvBool(string name, bool fallback)
        {
            string raw = Environment.GetEnvironmentVariable(name);
            if (string.IsNullOrWhiteSpace(raw)) { return fallback; }
            if (bool.TryParse(raw, out bool value)) { return value; }
            if (string.Equals(raw, "1", StringComparison.OrdinalIgnoreCase) ||
                string.Equals(raw, "yes", StringComparison.OrdinalIgnoreCase) ||
                string.Equals(raw, "on", StringComparison.OrdinalIgnoreCase))
            {
                return true;
            }
            if (string.Equals(raw, "0", StringComparison.OrdinalIgnoreCase) ||
                string.Equals(raw, "no", StringComparison.OrdinalIgnoreCase) ||
                string.Equals(raw, "off", StringComparison.OrdinalIgnoreCase))
            {
                return false;
            }
            return fallback;
        }

        internal sealed class SlotRef
        {
            public object Manager;
            public Item Owner;
            public int Slot;
            public string ItemId;
            public int VirtualCount;
        }

        internal sealed class PendingPrefetchTransaction
        {
            public string Key;
            public long Generation;
            public Submarine MainSub;
            public Character Character;
            public SlotRef Slot;
            public Identifier ItemType;
            public float Condition;
            public int Quality;
            public bool Cancelled;
            public bool VirtualRestored;
        }

        internal sealed class PendingRefillSource
        {
            public SlotRef Source;
            public int PhysicalBefore;
        }

        internal sealed class PendingRefillRescan
        {
            public AIObjectiveGetItem Objective;
            public List<PendingRefillSource> Sources =
                new List<PendingRefillSource>();
            public long QueuedAtMs;
        }

        internal sealed class ManagerLease
        {
            public object Manager;
            public Item Owner;
            public int OriginalMin;
            public int OriginalMax;
            public int AppliedMin;
            public int AppliedMax;
            public long LastDemandMs;
            public long DemandCount;
        }
    }

    internal sealed class IOStorageReflectionApi
    {
        private Type managerType;
        private MethodInfo getActiveManagers;
        private PropertyInfo capacityProperty;
        private PropertyInfo itemProperty;
        private PropertyInfo preserveMinProperty;
        private PropertyInfo preserveMaxProperty;
        private MethodInfo getResolvedItemType;
        private MethodInfo getVirtualCount;
        private MethodInfo setPreserveBounds;
        private MethodInfo tryImmediateRefill;
        private MethodInfo getResolvedStoredCondition;
        private MethodInfo getResolvedStoredQuality;
        private MethodInfo tryConsumeVirtualCount;
        private MethodInfo tryRestoreVirtualCount;
        private MethodInfo finalizeSharedMutation;
        private readonly List<object> fallbackManagerCache = new List<object>();
        private long lastFallbackRefreshMs = long.MinValue;
        private const long FallbackRefreshIntervalMs = 2000;
        private int consecutiveFailures;

        public long FallbackScans { get; private set; }
        public long FallbackCacheHits { get; private set; }

        public bool Available { get; private set; }

        public bool TryInitialize()
        {
            if (Available) { return true; }

            try
            {
                Assembly assembly = AppDomain.CurrentDomain.GetAssemblies()
                    .FirstOrDefault(a => a.GetType("IOStorage.Shared.Components.SlotStackManager", false) != null);
                if (assembly == null) { return false; }

                managerType = assembly.GetType("IOStorage.Shared.Components.SlotStackManager", true);
                Type indexType = assembly.GetType("IOStorage.Shared.Systems.VirtualSourceIndex", true);

                const BindingFlags pub = BindingFlags.Public | BindingFlags.Instance;
                const BindingFlags anyStatic = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static;

                getActiveManagers = indexType.GetMethod("GetActiveManagers", anyStatic);
                capacityProperty = managerType.GetProperty("Capacity", pub);
                itemProperty = managerType.GetProperty("Item", pub);
                preserveMinProperty = managerType.GetProperty("PreserveMinPerSlot", pub);
                preserveMaxProperty = managerType.GetProperty("PreserveMaxPerSlotRuntime", pub);
                getResolvedItemType = managerType.GetMethod("GetResolvedItemType", pub, null,
                    new[] { typeof(int) }, null);
                getVirtualCount = managerType.GetMethod("GetVirtualCount", pub, null,
                    new[] { typeof(int) }, null);
                setPreserveBounds = managerType.GetMethod("SetRuntimePreserveBounds", pub, null,
                    new[] { typeof(int), typeof(int) }, null);
                tryImmediateRefill = managerType.GetMethod("TryImmediateRefill", pub);
                getResolvedStoredCondition = managerType.GetMethod(
                    "GetResolvedStoredCondition", pub, null,
                    new[] { typeof(int) }, null);
                getResolvedStoredQuality = managerType.GetMethod(
                    "GetResolvedStoredQuality", pub, null,
                    new[] { typeof(int) }, null);
                tryConsumeVirtualCount = managerType.GetMethods(pub)
                    .FirstOrDefault(method =>
                        method.Name == "TryConsumeVirtualCount" &&
                        method.GetParameters().Length >= 3);
                tryRestoreVirtualCount = managerType.GetMethods(pub)
                    .FirstOrDefault(method =>
                        method.Name == "TryRestoreVirtualCount" &&
                        method.GetParameters().Length >= 5);
                finalizeSharedMutation = managerType.GetMethods(pub)
                    .FirstOrDefault(method =>
                        method.Name == "FinalizeSharedResourceBridgeMutation");

                Available = managerType != null && getActiveManagers != null &&
                    capacityProperty != null && itemProperty != null &&
                    preserveMinProperty != null && preserveMaxProperty != null &&
                    getResolvedItemType != null && getVirtualCount != null &&
                    setPreserveBounds != null && tryImmediateRefill != null &&
                    getResolvedStoredCondition != null &&
                    getResolvedStoredQuality != null &&
                    tryConsumeVirtualCount != null &&
                    tryRestoreVirtualCount != null &&
                    finalizeSharedMutation != null;
                consecutiveFailures = 0;
                return Available;
            }
            catch
            {
                Available = false;
                return false;
            }
        }

        public IEnumerable<object> GetActiveManagers()
        {
            if (!Available) { yield break; }

            // Prefer IO Storage's own index, but merge a low-frequency real-item
            // fallback as well. The internal index intentionally excludes some
            // dynamically spawned or temporarily non-interactable carriers; using
            // it as an exclusive source would make those stores invisible as soon
            // as any other indexed manager exists.
            var merged = new HashSet<object>();

            try
            {
                object result = getActiveManagers.Invoke(null, null);
                if (result is IEnumerable enumerable)
                {
                    foreach (object value in enumerable)
                    {
                        if (value != null && managerType.IsInstanceOfType(value))
                        {
                            merged.Add(value);
                        }
                    }
                }
            }
            catch
            {
                // Continue with the real-item fallback.
            }

            long now = Environment.TickCount64;
            bool cacheFresh =
                lastFallbackRefreshMs != long.MinValue &&
                now >= lastFallbackRefreshMs &&
                now - lastFallbackRefreshMs < FallbackRefreshIntervalMs;

            if (cacheFresh)
            {
                FallbackCacheHits++;
            }
            else
            {
                Item[] items;
                try { items = Item.ItemList?.ToArray() ?? Array.Empty<Item>(); }
                catch { items = Array.Empty<Item>(); }

                fallbackManagerCache.Clear();
                foreach (Item item in items)
                {
                    object manager = FindManager(item);
                    if (manager != null)
                    {
                        fallbackManagerCache.Add(manager);
                    }
                }
                lastFallbackRefreshMs = now;
                FallbackScans++;
            }

            foreach (object manager in fallbackManagerCache.ToArray())
            {
                if (manager == null || !managerType.IsInstanceOfType(manager))
                {
                    continue;
                }

                Item owner = null;
                try { owner = GetManagerItem(manager); } catch { }
                if (owner != null && !owner.Removed)
                {
                    merged.Add(manager);
                }
            }

            foreach (object manager in merged)
            {
                yield return manager;
            }
        }

        public object FindManager(Item item)
        {
            if (item == null || item.Removed || managerType == null) { return null; }
            try
            {
                return item.Components.FirstOrDefault(component =>
                    component != null && managerType.IsInstanceOfType(component));
            }
            catch
            {
                return null;
            }
        }

        public Item GetManagerItem(object manager)
            => itemProperty.GetValue(manager) as Item;

        public int GetCapacity(object manager)
            => Math.Max(0, Convert.ToInt32(capacityProperty.GetValue(manager)));

        public int GetPreserveMin(object manager)
            => Math.Max(1, Convert.ToInt32(preserveMinProperty.GetValue(manager)));

        public int GetPreserveMax(object manager)
            => Convert.ToInt32(preserveMaxProperty.GetValue(manager));

        public Identifier GetResolvedItemType(object manager, int slot)
            => (Identifier)getResolvedItemType.Invoke(manager, new object[] { slot });

        public int GetVirtualCount(object manager, int slot)
            => Math.Max(0, Convert.ToInt32(getVirtualCount.Invoke(manager, new object[] { slot })));


        public float GetResolvedStoredCondition(object manager, int slot)
            => Convert.ToSingle(
                getResolvedStoredCondition.Invoke(
                    manager, new object[] { slot }),
                System.Globalization.CultureInfo.InvariantCulture);

        public int GetResolvedStoredQuality(object manager, int slot)
            => Convert.ToInt32(
                getResolvedStoredQuality.Invoke(
                    manager, new object[] { slot }));

        public bool TryConsumeVirtualCount(
            object manager,
            int slot,
            int amount,
            Identifier expectedType)
        {
            if (manager == null || amount <= 0) { return false; }
            ParameterInfo[] parameters = tryConsumeVirtualCount.GetParameters();
            object[] args = BuildArgs(
                parameters,
                slot,
                amount,
                expectedType,
                0f,
                0,
                "qyz-ai-cache-consume",
                "IOStorageAICacheBridge.cs");
            return Convert.ToBoolean(
                tryConsumeVirtualCount.Invoke(manager, args));
        }

        public bool TryRestoreVirtualCount(
            object manager,
            int slot,
            int amount,
            Identifier itemType,
            float condition,
            int quality)
        {
            if (manager == null || amount <= 0) { return false; }
            ParameterInfo[] parameters = tryRestoreVirtualCount.GetParameters();
            object[] args = BuildArgs(
                parameters,
                slot,
                amount,
                itemType,
                condition,
                quality,
                "qyz-ai-cache-restore",
                "IOStorageAICacheBridge.cs");
            return Convert.ToBoolean(
                tryRestoreVirtualCount.Invoke(manager, args));
        }

        public void FinalizeMutation(
            object manager,
            int slot,
            string tag)
        {
            if (manager == null || slot < 0) { return; }
            finalizeSharedMutation.Invoke(
                manager,
                new object[]
                {
                    new int[] { slot },
                    tag ?? ""
                });
        }

        private static object[] BuildArgs(
            ParameterInfo[] parameters,
            int slot,
            int amount,
            Identifier itemType,
            float condition,
            int quality,
            string caller,
            string callerFile)
        {
            object[] args = new object[parameters.Length];
            for (int i = 0; i < parameters.Length; i++)
            {
                string name = parameters[i].Name ?? "";
                Type type = parameters[i].ParameterType;

                if (i == 0) { args[i] = slot; }
                else if (i == 1) { args[i] = amount; }
                else if (i == 2 && type == typeof(Identifier))
                {
                    args[i] = itemType;
                }
                else if (type == typeof(float))
                {
                    args[i] = condition;
                }
                else if (type == typeof(int))
                {
                    args[i] = quality;
                }
                else if (type == typeof(string) &&
                         name.IndexOf(
                             "file",
                             StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    args[i] = callerFile ?? "";
                }
                else if (type == typeof(string))
                {
                    args[i] = caller ?? "";
                }
                else
                {
                    args[i] = parameters[i].HasDefaultValue
                        ? parameters[i].DefaultValue
                        : null;
                }
            }
            return args;
        }

        public bool SetPreserveBounds(object manager, int min, int max)
            => Convert.ToBoolean(setPreserveBounds.Invoke(manager, new object[] { min, max }));

        public bool TryImmediateRefill(object manager, int slot, string tag)
        {
            ParameterInfo[] p = tryImmediateRefill.GetParameters();
            object[] args = new object[p.Length];
            for (int i = 0; i < p.Length; i++)
            {
                if (i == 0) { args[i] = slot; }
                else if (i == 1) { args[i] = tag ?? ""; }
                else if (p[i].ParameterType == typeof(bool))
                {
                    args[i] = p[i].HasDefaultValue ? p[i].DefaultValue : true;
                }
                else
                {
                    args[i] = p[i].HasDefaultValue ? p[i].DefaultValue : null;
                }
            }
            return Convert.ToBoolean(tryImmediateRefill.Invoke(manager, args));
        }

        public void MarkFailure(Exception ex)
        {
            consecutiveFailures++;
            if (consecutiveFailures >= 3)
            {
                Available = false;
                consecutiveFailures = 0;
            }
        }
    }

    internal sealed class CacheMetrics
    {
        public string TimestampUtc { get; set; } = "";
        public bool IoStorageDetected { get; set; }
        public double PollIntervalSeconds { get; set; }
        public double IndexIntervalSeconds { get; set; }
        public long DemandTtlMs { get; set; }
        public int DemandPreserveMin { get; set; }
        public double MetricsIntervalSeconds { get; set; }
        public int MaxPrefetchPerPoll { get; set; }
        public int MaxHotSourcesPerDemand { get; set; }
        public long RefillRescanTimeoutMs { get; set; }
        public bool DirectPrefetchEnabled { get; set; }
        public bool AdaptivePrefetchEnabled { get; set; }
        public int HybridPrefetchManagerThreshold { get; set; }
        public long HybridPrefetchActivations { get; set; }
        public long HybridPrefetchAttempts { get; set; }
        public long HybridPrefetchSucceeded { get; set; }
        public long HybridPrefetchFallbackBumps { get; set; }
        public long Polls { get; set; }
        public long BotsObserved { get; set; }
        public long GetItemObjectives { get; set; }
        public long UnresolvedGetItemObjectives { get; set; }
        public long VirtualDemandMatches { get; set; }
        public long CacheMissNoVirtualSource { get; set; }
        public long SourceScopeRejections { get; set; }
        public long SourceTeamRejections { get; set; }
        public long SourceIllegitimateRejections { get; set; }
        public long ManagerBumps { get; set; }
        public long ImmediateRefillCalls { get; set; }
        public long ImmediateRefillQueued { get; set; }
        public long HotSourceTouches { get; set; }
        public long ObjectiveSearchResets { get; set; }
        public long RefillRescansScheduled { get; set; }
        public long RefillRescanAwaitPolls { get; set; }
        public long RefillReadySearchResets { get; set; }
        public long RefillTimeoutSearchResets { get; set; }
        public long ManagerRestores { get; set; }
        public long ManagerLeaseRebinds { get; set; }
        public long RoundGenerationTransitions { get; set; }
        public long PendingPrefetchCancelled { get; set; }
        public long PrefetchGenerationAbandons { get; set; }
        public long StaleSlotRejections { get; set; }
        public long PrefetchQueued { get; set; }
        public long PrefetchSucceeded { get; set; }
        public long PrefetchSkipped { get; set; }
        public long PrefetchUnsupportedObjective { get; set; }
        public long PrefetchSingleFlightHits { get; set; }
        public long PrefetchBudgetDeferrals { get; set; }
        public long PrefetchMissingPrefab { get; set; }
        public long PrefetchInventoryOrConditionRejected { get; set; }
        public long PrefetchInventoryRejected { get; set; }
        public long PrefetchConditionRejected { get; set; }
        public long PrefetchCooldownHits { get; set; }
        public long PrefetchBlockedObjectiveHits { get; set; }
        public long PrefetchObjectiveBlockedAfterValidation { get; set; }
        public long PrefetchConsumeFailures { get; set; }
        public long PrefetchVirtualConsumed { get; set; }
        public long PrefetchValidationRollbacks { get; set; }
        public long PrefetchCallbackFailures { get; set; }
        public long PrefetchQueueFailures { get; set; }
        public long PrefetchVirtualRestored { get; set; }
        public long PrefetchRestoreFailures { get; set; }
        public long PrefetchRestoreStaleTargetRejections { get; set; }
        public long CheckInventoryReflectionMissing { get; set; }
        public long CheckInventoryReflectionFailures { get; set; }
        public long IndexRebuilds { get; set; }
        public long FallbackManagerScans { get; set; }
        public long FallbackManagerCacheHits { get; set; }
        public int ManagerCount { get; set; }
        public int IndexedItemTypes { get; set; }
        public int VirtualSlots { get; set; }
        public long VirtualUnitsObserved { get; set; }
        public int ActiveLeases { get; set; }
        public long ReflectionFailures { get; set; }
        public double TotalPollMs { get; set; }
        public double PollAverageMs { get; set; }
        public double MaxPollMs { get; set; }
        public double MaxIndexMs { get; set; }
        public string LastError { get; set; } = "";
    }
}
