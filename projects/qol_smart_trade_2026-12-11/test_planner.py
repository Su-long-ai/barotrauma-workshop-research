import unittest

from planner import Asset, PlannerState, Requirement, plan_rebalance


def asset(key, family, utility, **kwargs):
    return Asset(key=key, prefab=key, family=family, utility=utility, **kwargs)


class SmartTradePlannerTests(unittest.TestCase):
    def test_upgrade_buys_but_does_not_pre_sell_old_item(self):
        owned = [
            asset("smg1", "weapon", 50, sell_price=100, acquired_station=1),
            asset("smg2", "weapon", 52, sell_price=100, acquired_station=1),
        ]
        offers = [
            asset(
                "rifle",
                "weapon",
                75,
                buy_price=500,
                sell_price=250,
                ammo_family="rifle",
                switch_penalty=3,
                acquired_station=10,
            )
        ]
        plan = plan_rebalance(
            owned,
            offers,
            [Requirement("weapon", active=1, reserve=1)],
            budget=1000,
            cash_reserve=200,
            store_balance=1000,
            state=PlannerState(10),
        )
        self.assertEqual([decision.reason for decision in plan.buys], ["upgrade"])
        self.assertEqual(plan.sells, [])

    def test_confirmed_upgrade_allows_worst_redundant_item_to_sell(self):
        owned = [
            asset("smg1", "weapon", 50, sell_price=100, acquired_station=1),
            asset("smg2", "weapon", 52, sell_price=100, acquired_station=1),
        ]
        offers = [
            asset("rifle", "weapon", 75, buy_price=500, sell_price=250, acquired_station=10)
        ]
        plan = plan_rebalance(
            owned,
            offers,
            [Requirement("weapon", active=1, reserve=1)],
            budget=1000,
            cash_reserve=200,
            store_balance=1000,
            state=PlannerState(13),
            confirmed_purchase_keys=frozenset({"rifle"}),
        )
        self.assertEqual([decision.asset_key for decision in plan.sells], ["smg1"])

    def test_protected_asset_is_never_auto_sold(self):
        owned = [
            asset(
                "unique",
                "weapon",
                10,
                sell_price=500,
                acquired_station=1,
                tags=frozenset({"unique"}),
            ),
            asset("normal", "weapon", 20, sell_price=100, acquired_station=1),
        ]
        plan = plan_rebalance(
            owned,
            [],
            [Requirement("weapon", active=0, reserve=0)],
            1000,
            0,
            1000,
            PlannerState(10),
        )
        self.assertNotIn("unique", [decision.asset_key for decision in plan.sells])

    def test_recent_purchase_cooldown_blocks_sale(self):
        owned = [
            asset("old", "tool", 20, sell_price=50, acquired_station=1),
            asset("new", "tool", 40, sell_price=100, acquired_station=12),
        ]
        plan = plan_rebalance(
            owned,
            [],
            [Requirement("tool", active=1)],
            1000,
            0,
            1000,
            PlannerState(13),
            sell_cooldown_stations=2,
        )
        self.assertNotIn("new", [decision.asset_key for decision in plan.sells])

    def test_cash_reserve_is_not_spent(self):
        plan = plan_rebalance(
            [],
            [asset("med", "medical", 50, buy_price=600)],
            [Requirement("medical", active=1)],
            budget=700,
            cash_reserve=200,
            store_balance=1000,
            state=PlannerState(1),
        )
        self.assertEqual(plan.buys, [])

    def test_store_balance_caps_sales(self):
        owned = [
            asset("x1", "junk", 1, sell_price=600, acquired_station=1),
            asset("x2", "junk", 1, sell_price=400, acquired_station=1),
        ]
        plan = plan_rebalance(
            owned,
            [],
            [Requirement("junk", active=0)],
            1000,
            0,
            500,
            PlannerState(10),
        )
        self.assertEqual([decision.asset_key for decision in plan.sells], ["x2"])

    def test_unsellable_item_is_filtered(self):
        owned = [
            asset("blocked", "junk", 1, sell_price=100, acquired_station=1, sellable=False)
        ]
        plan = plan_rebalance(
            owned,
            [],
            [Requirement("junk", active=0)],
            1000,
            0,
            500,
            PlannerState(10),
        )
        self.assertEqual(plan.sells, [])

    def test_ammo_ecosystem_switch_cost_blocks_marginal_upgrade(self):
        owned = [
            asset("smg", "weapon", 50, ammo_family="smg", sell_price=100, acquired_station=1)
        ]
        offers = [
            asset("odd", "weapon", 58, buy_price=100, ammo_family="odd", switch_penalty=10)
        ]
        plan = plan_rebalance(
            owned,
            offers,
            [Requirement("weapon", active=1, min_upgrade_ratio=0.10)],
            1000,
            0,
            1000,
            PlannerState(10),
        )
        self.assertEqual(plan.buys, [])

    def test_shortage_buys_even_without_upgrade_comparison(self):
        plan = plan_rebalance(
            [],
            [asset("wrench", "tool", 20, buy_price=30)],
            [Requirement("tool", active=1, reserve=1)],
            1000,
            0,
            1000,
            PlannerState(1),
        )
        self.assertEqual(len(plan.buys), 1)
        self.assertEqual(plan.buys[0].reason, "shortage")

    def test_recent_sale_raises_repurchase_threshold(self):
        owned = [asset("old", "weapon", 100, ammo_family="x", acquired_station=1)]
        offers = [asset("slightly", "weapon", 118, buy_price=10, ammo_family="x")]
        state = PlannerState(10, last_sold_station={"weapon": 9})
        plan = plan_rebalance(
            owned,
            offers,
            [Requirement("weapon", active=1, min_upgrade_ratio=0.10)],
            1000,
            0,
            1000,
            state,
        )
        self.assertEqual(plan.buys, [])


if __name__ == "__main__":
    unittest.main()
