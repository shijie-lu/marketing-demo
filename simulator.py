"""Monthly paid-media simulation with fixed, mock channel returns."""

from collections.abc import Mapping
from math import isfinite
from typing import NamedTuple

ROAS = {"Facebook": 3.2, "Google": 4.1, "TikTok": 2.4}
DEFAULT_MIX = {"Facebook": 35, "Google": 45, "TikTok": 20}
DEFAULT_BUDGET = 10_000


class Simulation(NamedTuple):
    spend: dict[str, float]
    revenue: dict[str, float]
    total: float
    blended: float | None


class ScenarioDifference(NamedTuple):
    spend: dict[str, float]
    revenue: float
    blended: float | None


def _valid_percent(value: int) -> bool:
    return type(value) is int and 0 <= value <= 100


def _validate_mix(shares: Mapping[str, int]) -> None:
    if not isinstance(shares, Mapping) or shares.keys() != ROAS.keys():
        raise ValueError("Allocation must include exactly Facebook, Google, and TikTok.")
    if not all(_valid_percent(value) for value in shares.values()) or sum(shares.values()) != 100:
        raise ValueError("Allocation must use whole percentages totaling 100.")


def rebalance(shares: Mapping[str, int], channel: str, value: int) -> dict[str, int]:
    """Allocate the remainder proportionally, splitting evenly if both peers had zero."""
    _validate_mix(shares)
    if channel not in ROAS or not _valid_percent(value):
        raise ValueError("Select a known channel and a whole percentage from 0 to 100.")
    first, second = [name for name in ROAS if name != channel]
    previous_total = shares[first] + shares[second]
    remaining = 100 - value
    if previous_total:
        first_share = round(remaining * shares[first] / previous_total)
    else:
        first_share = remaining // 2
    return {channel: value, first: first_share, second: remaining - first_share}


def simulate(budget: float, shares: Mapping[str, int]) -> Simulation:
    """Return channel spend, channel revenue, total revenue and blended ROAS in that order."""
    _validate_mix(shares)
    if isinstance(budget, bool) or not isinstance(budget, (int, float)) or not isfinite(budget) or budget < 0:
        raise ValueError("Monthly budget must be a finite, nonnegative number.")
    spend = {name: budget * shares[name] / 100 for name in ROAS}
    revenue = {name: spend[name] * rate for name, rate in ROAS.items()}
    total = sum(revenue.values())
    if not isfinite(total):
        raise ValueError("Monthly budget is too large to simulate.")
    return Simulation(spend, revenue, total, total / budget if budget else None)


def compare(current: Simulation, proposed: Simulation) -> ScenarioDifference:
    """Return changes from the current scenario to the proposed scenario."""
    blended = None
    if current.blended is not None and proposed.blended is not None:
        blended = proposed.blended - current.blended
    return ScenarioDifference(
        {name: proposed.spend[name] - current.spend[name] for name in ROAS},
        proposed.total - current.total,
        blended,
    )
