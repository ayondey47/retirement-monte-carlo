# Retirement Monte Carlo

[![tests](https://github.com/ayondey47/retirement-monte-carlo/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/retirement-monte-carlo/actions/workflows/tests.yml)

A dependency-free **Monte Carlo** simulator for retirement drawdown. It runs
thousands of portfolio paths under random annual returns and reports the
**probability of not running out of money**, percentile ending balances, and the
**safe withdrawal rate** for a target success level.

## Install

Python 3.10+ standard library only (`random`, `statistics`).

```bash
git clone https://github.com/ayondey47/retirement-monte-carlo.git
cd retirement-monte-carlo
```

## Usage

```bash
# $1M, spending $40k/yr (inflation-adjusted), 30-year horizon
python cli.py --balance 1000000 --spend 40000 --years 30 --seed 1
```

```
Success rate:    73.6%  (10000 runs)
Ending balance percentiles:
   10th:  0
   25th:  0
   50th:  948,789
   75th:  2,140,512
   90th:  3,770,194
```

```bash
# Solve the highest withdrawal rate with 90% success
python cli.py --balance 1000000 --years 30 --safe-rate
#   Safe withdrawal rate (90% success): 3.46%
```

Tune the market assumptions with `--return`, `--vol`, and `--inflation`. Pass
`--seed` for reproducible runs.

## Library use

```python
from mckit import Plan, simulate, safe_withdrawal_rate

plan = Plan(initial_balance=1_000_000, annual_spend=40_000, years=30,
            annual_return=0.06, annual_volatility=0.12, inflation=0.025)

r = simulate(plan, runs=10_000, seed=1)
r.success_rate        # 0.736
r.percentiles[50]     # median ending balance

safe_withdrawal_rate(plan, target_success=0.90)   # ~0.035
```

Each simulated year draws a return from `Normal(return, vol)`, applies it, then
withdraws inflation-adjusted spending; a path succeeds if the balance never hits
zero. The model uses i.i.d. normal annual returns — good for intuition and
comparison, **not** financial advice.

## Tests

```bash
python -m pytest
```

12 tests cover the deterministic zero-volatility case (exact compounding),
guaranteed failure when overspending, seed reproducibility, ordered percentiles,
the monotonic "more spending ⇒ lower success" property, and that the safe
withdrawal rate is higher for shorter horizons.

## License

MIT — see [LICENSE](LICENSE).
