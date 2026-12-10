from __future__ import annotations

from dataclasses import dataclass, field
from typing import FrozenSet, Sequence


@dataclass(frozen=True)
class Asset:
    key: str
    prefab: str
    family: str
    utility: float
    condition: float = 1.0
    buy_price: int = 0
    sell_price: int = 0
    ammo_family: str = ""
    switch_penalty: float = 0.0
    tags: FrozenSet[str] = frozenset()
    acquired_station: int = -999
    used_recently: bool = False
    sellable: bool = True


@dataclass(frozen=True)
class Requirement:
    family: str
    active: int
    reserve: int = 0
    min_upgrade_ratio: float = 0.15


@dataclass
class PlannerState:
    station_index: int
    last_sold_station: dict[str, int] = field(default_factory=dict)
    last_bought_station: dict[str, int] = field(default_factory=dict)


@dataclass(frozen=True)
class BuyDecision:
    offer_key: str
    family: str
    reason: str
    price: int
    replaces_key: str | None = None
    effective_gain_ratio: float | None = None


@dataclass(frozen=True)
class SellDecision:
    asset_key: str
    family: str
    reason: str
    value: int


@dataclass
class Plan:
    buys: list[BuyDecision] = field(default_factory=list)
    sells: list[SellDecision] = field(default_factory=list)
    reserved_cash: int = 0


PROTECTED_TAGS = frozenset(
    {
        "locked",
        "mission",
        "quest",
        "unique",
        "installed",
        "cargo_mission_item",
        "dont_sell",
        "dont_sell_container",
        "player_locked",
        "irreplaceable",
    }
)


def is_protected(asset: Asset) -> bool:
    return bool(asset.tags & PROTECTED_TAGS)


def effective_score(asset: Asset, current_ammo_families: set[str]) -> float:
    """Compare durable equipment without depending on shop price alone."""
    condition_factor = max(0.25, min(1.0, asset.condition))
    score = asset.utility * (0.70 + 0.30 * condition_factor)

    if asset.used_recently:
        score += max(2.0, 0.05 * max(asset.utility, 1.0))

    if asset.ammo_family:
        if asset.ammo_family in current_ammo_families:
            score += max(1.0, 0.04 * max(asset.utility, 1.0))
        else:
            score -= asset.switch_penalty

    return score


def family_requirement(requirements: Sequence[Requirement], family: str) -> Requirement:
    return next(
        (requirement for requirement in requirements if requirement.family == family),
        Requirement(family=family, active=0, reserve=0),
    )


def _cooldown_extra_threshold(
    state: PlannerState, family: str, repurchase_cooldown_stations: int
) -> float:
    last_sold = state.last_sold_station.get(family)
    if last_sold is None:
        return 0.0
    age = state.station_index - last_sold
    return 0.15 if age < repurchase_cooldown_stations else 0.0


def _eligible_sale(asset: Asset, state: PlannerState, sell_cooldown_stations: int) -> bool:
    if is_protected(asset) or not asset.sellable or asset.sell_price <= 0:
        return False
    if asset.used_recently:
        return False
    if state.station_index - asset.acquired_station < sell_cooldown_stations:
        return False
    return True


def plan_rebalance(
    owned: Sequence[Asset],
    offers: Sequence[Asset],
    requirements: Sequence[Requirement],
    budget: int,
    cash_reserve: int,
    store_balance: int,
    state: PlannerState,
    confirmed_purchase_keys: FrozenSet[str] = frozenset(),
    sell_cooldown_stations: int = 2,
    repurchase_cooldown_stations: int = 2,
) -> Plan:
    """
    Produce a two-phase buy/sell plan.

    Phase A buys shortages and sufficiently valuable upgrades.
    Phase B sells true redundancy only after the corresponding new purchase
    is independently confirmed by the game.
    """
    plan = Plan(reserved_cash=cash_reserve)
    spendable = max(0, budget - cash_reserve)
    current_ammo = {asset.ammo_family for asset in owned if asset.ammo_family}

    owned_by_family: dict[str, list[Asset]] = {}
    for asset in owned:
        owned_by_family.setdefault(asset.family, []).append(asset)

    offers_by_family: dict[str, list[Asset]] = {}
    for offer in offers:
        offers_by_family.setdefault(offer.family, []).append(offer)

    all_families = (
        {requirement.family for requirement in requirements}
        | set(owned_by_family)
        | set(offers_by_family)
    )
    virtual_owned = {family: list(items) for family, items in owned_by_family.items()}

    for family in sorted(all_families):
        requirement = family_requirement(requirements, family)
        target_count = max(0, requirement.active + requirement.reserve)
        family_owned = virtual_owned.setdefault(family, [])
        family_offers = sorted(
            offers_by_family.get(family, []),
            key=lambda item: effective_score(item, current_ammo),
            reverse=True,
        )

        # Shortage takes precedence over upgrades.
        while len(family_owned) < target_count and family_offers:
            offer = family_offers.pop(0)
            if offer.buy_price > spendable:
                continue

            plan.buys.append(
                BuyDecision(
                    offer_key=offer.key,
                    family=family,
                    reason="shortage",
                    price=offer.buy_price,
                )
            )
            spendable -= offer.buy_price
            family_owned.append(offer)
            if offer.ammo_family:
                current_ammo.add(offer.ammo_family)
            state.last_bought_station[family] = state.station_index

        if requirement.active <= 0 or not family_owned or not family_offers:
            continue

        # Upgrades compete only with the active working set, not every spare.
        ranked_owned = sorted(
            family_owned,
            key=lambda item: effective_score(item, current_ammo),
            reverse=True,
        )
        active_pool = ranked_owned[: min(requirement.active, len(ranked_owned))]
        if not active_pool:
            continue

        weakest = min(active_pool, key=lambda item: effective_score(item, current_ammo))
        incumbent_score = effective_score(weakest, current_ammo)

        offer = family_offers[0]
        candidate_score = effective_score(offer, current_ammo)
        threshold = requirement.min_upgrade_ratio + _cooldown_extra_threshold(
            state, family, repurchase_cooldown_stations
        )
        gain_ratio = (candidate_score - incumbent_score) / max(1.0, incumbent_score)

        if gain_ratio >= threshold and offer.buy_price <= spendable:
            plan.buys.append(
                BuyDecision(
                    offer_key=offer.key,
                    family=family,
                    reason="upgrade",
                    price=offer.buy_price,
                    replaces_key=weakest.key,
                    effective_gain_ratio=round(gain_ratio, 6),
                )
            )
            spendable -= offer.buy_price
            family_owned.append(offer)
            state.last_bought_station[family] = state.station_index

    # Critical transaction rule: never sell old gear merely because a purchase
    # was planned. New gear must be confirmed first.
    confirmed_assets = [offer for offer in offers if offer.key in confirmed_purchase_keys]
    sale_owned = list(owned) + confirmed_assets

    sale_by_family: dict[str, list[Asset]] = {}
    for asset in sale_owned:
        sale_by_family.setdefault(asset.family, []).append(asset)

    remaining_store_balance = max(0, store_balance)

    for family, family_assets in sale_by_family.items():
        requirement = family_requirement(requirements, family)
        keep_count = max(0, requirement.active + requirement.reserve)

        ranked = sorted(
            family_assets,
            key=lambda item: (
                is_protected(item),
                effective_score(item, current_ammo),
            ),
            reverse=True,
        )
        keep_keys = {asset.key for asset in ranked[:keep_count]}
        extras = [asset for asset in ranked[keep_count:] if asset.key not in keep_keys]
        extras.sort(key=lambda item: effective_score(item, current_ammo))

        for asset in extras:
            if not _eligible_sale(asset, state, sell_cooldown_stations):
                continue
            if asset.sell_price > remaining_store_balance:
                continue

            plan.sells.append(
                SellDecision(
                    asset_key=asset.key,
                    family=family,
                    reason="redundant_after_coverage",
                    value=asset.sell_price,
                )
            )
            remaining_store_balance -= asset.sell_price
            state.last_sold_station[family] = state.station_index

    return plan
