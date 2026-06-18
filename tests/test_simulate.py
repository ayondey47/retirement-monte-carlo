import pytest

from mckit import Plan, simulate, safe_withdrawal_rate


def test_no_spend_no_volatility_grows_deterministically():
    # 0% vol, 6% return, no spending => exact compounding, 100% success.
    plan = Plan(initial_balance=1000, annual_spend=0, years=10,
                annual_return=0.06, annual_volatility=0.0, inflation=0.0)
    result = simulate(plan, runs=50, seed=1)
    assert result.success_rate == 1.0
    expected = 1000 * 1.06 ** 10
    assert result.median_ending == pytest.approx(expected, rel=1e-9)


def test_overspending_always_fails():
    # Spend more than the whole portfolio in year one, no growth.
    plan = Plan(initial_balance=1000, annual_spend=2000, years=10,
                annual_return=0.0, annual_volatility=0.0)
    result = simulate(plan, runs=100, seed=1)
    assert result.success_rate == 0.0
    assert result.worst_ending == 0.0


def test_reproducible_with_seed():
    plan = Plan(initial_balance=1_000_000, annual_spend=45000, years=30)
    a = simulate(plan, runs=500, seed=42)
    b = simulate(plan, runs=500, seed=42)
    assert a.success_rate == b.success_rate
    assert a.median_ending == b.median_ending


def test_different_seeds_differ():
    plan = Plan(initial_balance=1_000_000, annual_spend=45000, years=30)
    a = simulate(plan, runs=500, seed=1)
    b = simulate(plan, runs=500, seed=2)
    assert a.median_ending != b.median_ending


def test_higher_spend_lowers_success():
    base = Plan(initial_balance=1_000_000, annual_spend=30000, years=30)
    high = Plan(initial_balance=1_000_000, annual_spend=70000, years=30)
    assert simulate(base, runs=1000, seed=7).success_rate >= \
        simulate(high, runs=1000, seed=7).success_rate


def test_percentiles_are_ordered():
    plan = Plan(initial_balance=1_000_000, annual_spend=40000, years=30)
    r = simulate(plan, runs=2000, seed=3)
    p = r.percentiles
    assert p[10] <= p[25] <= p[50] <= p[75] <= p[90]
    assert r.worst_ending <= p[10]
    assert r.best_ending >= p[90]


def test_median_matches_percentile_50():
    plan = Plan(initial_balance=500_000, annual_spend=20000, years=20)
    r = simulate(plan, runs=1000, seed=9)
    assert r.median_ending == r.percentiles[50]


def test_safe_withdrawal_rate_in_range():
    plan = Plan(initial_balance=1_000_000, annual_spend=0, years=30)
    rate = safe_withdrawal_rate(plan, target_success=0.90, runs=800, seed=5)
    assert 0.0 < rate < 0.20


def test_safe_rate_higher_for_shorter_horizon():
    short = Plan(initial_balance=1_000_000, annual_spend=0, years=10)
    long = Plan(initial_balance=1_000_000, annual_spend=0, years=40)
    r_short = safe_withdrawal_rate(short, runs=800, seed=11)
    r_long = safe_withdrawal_rate(long, runs=800, seed=11)
    assert r_short > r_long


def test_invalid_plan_rejected():
    with pytest.raises(ValueError):
        Plan(initial_balance=-1, annual_spend=0, years=10)
    with pytest.raises(ValueError):
        Plan(initial_balance=1000, annual_spend=0, years=0)


def test_invalid_runs_rejected():
    plan = Plan(initial_balance=1000, annual_spend=0, years=10)
    with pytest.raises(ValueError):
        simulate(plan, runs=0)


def test_safe_rate_target_validated():
    plan = Plan(initial_balance=1000, annual_spend=0, years=10)
    with pytest.raises(ValueError):
        safe_withdrawal_rate(plan, target_success=1.5)
