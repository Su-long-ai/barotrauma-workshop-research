using System;
using QYZ.QuickBuyAll.V16;

namespace QYZ.QuickBuyAll.V17
{
    public enum StationTradePhase
    {
        PreShoppingSale,
        ConsumablePurchase,
        DurablePurchase,
        PostPurchaseSale,
        FinalConsumableReplan,
        FinalDurableReplan,
        Complete
    }

    /// <summary>
    /// Adapter-independent station transaction state machine.
    ///
    /// It does not execute Barotrauma transactions. The production adapter
    /// performs native sales/purchases and advances this state machine only
    /// after the game confirms the corresponding stage and a fresh balance /
    /// inventory snapshot has been taken.
    /// </summary>
    public sealed class StationTradeCycle
    {
        private SmartBuyContext pinnedBuyContext;

        public int StationIndex { get; }
        public StationTradePhase Phase { get; private set; } = StationTradePhase.PreShoppingSale;
        public bool FinalReplanUsed { get; private set; }

        public StationTradeCycle(int stationIndex)
        {
            StationIndex = stationIndex;
        }

        /// <summary>
        /// Call after any independent-surplus pre-sale is committed and the
        /// live player balance is refreshed. This is the only point where the
        /// profile's percentage reserve is converted into one fixed absolute
        /// reserve for the rest of the station cycle.
        /// </summary>
        public SmartBuyContext OpenConsumablePurchase(SmartBuyContext contextAfterPreSale)
        {
            RequirePhase(StationTradePhase.PreShoppingSale);
            if (contextAfterPreSale == null) { throw new ArgumentNullException(nameof(contextAfterPreSale)); }

            pinnedBuyContext = SmartTradePolicy.BuyContextFromSharedBudget(
                contextAfterPreSale,
                contextAfterPreSale.Balance);
            Phase = StationTradePhase.ConsumablePurchase;
            return pinnedBuyContext;
        }

        /// <summary>
        /// Call only after v1.6 consumable purchases are game-confirmed and the
        /// live balance/store balance are refreshed.
        /// </summary>
        public SmartTradeContext OpenDurablePurchase(int refreshedBalance, int merchantBalance)
        {
            RequirePhase(StationTradePhase.ConsumablePurchase);
            EnsurePinnedBudget();

            Phase = StationTradePhase.DurablePurchase;
            return SmartTradePolicy.ContextFromSharedBudget(
                pinnedBuyContext,
                refreshedBalance,
                merchantBalance,
                StationIndex);
        }

        /// <summary>
        /// Call only after v1.7 durable purchases are confirmed and a fresh
        /// inventory snapshot exists. Post-purchase sale planning may now treat
        /// replaced incumbents as genuinely redundant.
        /// </summary>
        public void OpenPostPurchaseSale()
        {
            RequirePhase(StationTradePhase.DurablePurchase);
            Phase = StationTradePhase.PostPurchaseSale;
        }

        public void CompleteWithoutFinalReplan()
        {
            RequirePhase(StationTradePhase.PostPurchaseSale);
            Phase = StationTradePhase.Complete;
        }

        /// <summary>
        /// Opens the single optional final acquisition pass after post-purchase
        /// sales are confirmed. The same absolute reserve remains pinned.
        /// </summary>
        public SmartBuyContext OpenFinalConsumableReplan(int refreshedBalance)
        {
            RequirePhase(StationTradePhase.PostPurchaseSale);
            EnsurePinnedBudget();
            if (FinalReplanUsed)
            {
                throw new InvalidOperationException("Final acquisition replan has already been used.");
            }

            FinalReplanUsed = true;
            Phase = StationTradePhase.FinalConsumableReplan;
            return SmartTradePolicy.BuyContextFromSharedBudget(
                pinnedBuyContext,
                refreshedBalance);
        }

        /// <summary>
        /// Call after the optional final v1.6 consumable replan is confirmed.
        /// Durable execution remains delegated to v1.7 and receives only cash
        /// above the same pinned reserve.
        /// </summary>
        public SmartTradeContext OpenFinalDurableReplan(int refreshedBalance, int merchantBalance)
        {
            RequirePhase(StationTradePhase.FinalConsumableReplan);
            EnsurePinnedBudget();

            Phase = StationTradePhase.FinalDurableReplan;
            return SmartTradePolicy.ContextFromSharedBudget(
                pinnedBuyContext,
                refreshedBalance,
                merchantBalance,
                StationIndex);
        }

        public void CompleteFinalReplan()
        {
            RequirePhase(StationTradePhase.FinalDurableReplan);
            Phase = StationTradePhase.Complete;
        }

        private void EnsurePinnedBudget()
        {
            if (pinnedBuyContext == null)
            {
                throw new InvalidOperationException("Station purchase budget has not been initialized.");
            }
        }

        private void RequirePhase(StationTradePhase expected)
        {
            if (Phase != expected)
            {
                throw new InvalidOperationException(
                    "Invalid station trade transition: expected " + expected + ", current " + Phase + ".");
            }
        }
    }
}
