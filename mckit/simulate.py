"""Monte Carlo simulation of a retirement drawdown.

Each simulated year: the portfolio earns a random return drawn from a normal
distribution (mean ``annual_return``, standard deviation ``annual_volatility``),
then the annual spend is withdrawn, with spending grown by inflation. A path
"succeeds" if the balance stays non-negative for the full horizon.

The model is intentionally simple (i.i.d. normal returns, annual steps) — useful
for intuition and comparison, not a substitute for professional advice.
"""
from __future__ import annotations

import random
import statistics
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class Plan:
    initial_balance: float
    annual_spend: float
    years: int
    annual_return: float = 0.06       # expected nominal return (decimal)
    annual_volatility: float = 0.12   # std dev of annual return
    inflation: float = 0.025          # annual spending growth

    def __post_init__(self) -> None:
        if self.initial_balance < 0:
            raise ValueError("initial_balance cannot be negative")
        if self.annual_spend < 0:
            raise ValueError("annual_spend cannot be negative")
        if self.years <= 0:
            raise ValueError("years must be positive")
        if self.annual_volatility < 0:
            raise ValueError("annual_volatility cannot be negative")


@dataclass(frozen=True)
class SimulationResult:
    success_rate: float           # fraction of paths that never ran out
    runs: int
    median_ending: float
    percentiles: dict             # {10, 25, 50, 75, 90} -> ending balance
    worst_ending: float
    best_ending: float

    def __str__(self) -> str:  # pragma: no cover - convenience only
        lines = [
            f"Success rate:   {self.success_rate * 100:.1f}%  ({self.runs} runs)",
            f"Median ending:  {self.median_ending:,.0f}",
            f"10th pct:       {self.percentiles[10]:,.0f}",
            f"90th pct:       {self.percentiles[90]:,.0f}",
        ]
        return "\n".join(lines)


def _percentile(sorted_values: List[float], pct: float) -> float:
    """Linear-interpolation percentile of an already-sorted list."""
    if not sorted_values:
        return 0.0
    if len(sorted_values) == 1:
        return sorted_values[0]
    rank = pct / 100.0 * (len(sorted_values) - 1)
    lo = int(rank)
    hi = min(lo + 1, len(sorted_values) - 1)
    frac = rank - lo
    return sorted_values[lo] * (1 - frac) + sorted_values[hi] * frac


def simulate(plan: Plan, runs: int = 10_000, seed: Optional[int] = None) -> SimulationResult:
    """Run *runs* simulated paths and summarise the outcomes."""
    if runs <= 0:
        raise ValueError("runs must be positive")
    rng = random.Random(seed)
    endings: List[float] = []
    successes = 0

    for _ in range(runs):
        balance = plan.initial_balance
        spend = plan.annual_spend
        alive = True
        for _year in range(plan.years):
            r = rng.gauss(plan.annual_return, plan.annual_volatility)
            balance = balance * (1.0 + r) - spend
            spend *= (1.0 + plan.inflation)
            if balance <= 0:
                balance = 0.0
                alive = False
                break
        if alive:
            successes += 1
        endings.append(balance)

    endings.sort()
    pcts = {p: _percentile(endings, p) for p in (10, 25, 50, 75, 90)}
    return SimulationResult(
        success_rate=successes / runs,
        runs=runs,
        median_ending=pcts[50],
        percentiles=pcts,
        worst_ending=endings[0],
        best_ending=endings[-1],
    )


def safe_withdrawal_rate(
    plan: Plan,
    target_success: float = 0.90,
    runs: int = 2_000,
    seed: Optional[int] = None,
    tol: float = 0.0005,
) -> float:
    """Find the highest withdrawal rate (as a fraction of initial balance) whose
    success rate is at least *target_success*, by bisection."""
    if not 0 < target_success < 1:
        raise ValueError("target_success must be between 0 and 1")

    lo, hi = 0.0, 0.20  # 0% to 20% withdrawal rate
    for _ in range(20):
        mid = (lo + hi) / 2.0
        trial = Plan(
            initial_balance=plan.initial_balance,
            annual_spend=plan.initial_balance * mid,
            years=plan.years,
            annual_return=plan.annual_return,
            annual_volatility=plan.annual_volatility,
            inflation=plan.inflation,
        )
        rate = simulate(trial, runs=runs, seed=seed).success_rate
        if abs(rate - target_success) < tol:
            return mid
        if rate > target_success:
            lo = mid       # can afford to spend more
        else:
            hi = mid
    return (lo + hi) / 2.0
