#!/usr/bin/env python3
"""Command-line interface for mckit.

    python cli.py --balance 1000000 --spend 40000 --years 30
    python cli.py --balance 1000000 --spend 40000 --years 30 --return 0.06 --vol 0.12
    python cli.py --balance 1000000 --years 30 --safe-rate
"""
import argparse

from mckit import Plan, simulate, safe_withdrawal_rate


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Monte Carlo retirement simulator.")
    parser.add_argument("--balance", type=float, required=True, help="starting portfolio")
    parser.add_argument("--spend", type=float, default=0.0, help="annual spend (year 1)")
    parser.add_argument("--years", type=int, required=True, help="retirement horizon")
    parser.add_argument("--return", dest="ret", type=float, default=0.06,
                        help="expected nominal annual return (default 0.06)")
    parser.add_argument("--vol", type=float, default=0.12,
                        help="annual return volatility (default 0.12)")
    parser.add_argument("--inflation", type=float, default=0.025, help="spending growth")
    parser.add_argument("--runs", type=int, default=10000, help="simulated paths")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed (reproducible)")
    parser.add_argument("--safe-rate", action="store_true",
                        help="solve the max 90%%-success withdrawal rate instead")
    args = parser.parse_args(argv)

    plan = Plan(
        initial_balance=args.balance,
        annual_spend=args.spend,
        years=args.years,
        annual_return=args.ret,
        annual_volatility=args.vol,
        inflation=args.inflation,
    )

    if args.safe_rate:
        rate = safe_withdrawal_rate(plan, seed=args.seed)
        print(f"Safe withdrawal rate (90% success): {rate * 100:.2f}%")
        print(f"  => first-year spend of {plan.initial_balance * rate:,.0f}")
        return 0

    result = simulate(plan, runs=args.runs, seed=args.seed)
    print(f"Plan: {args.balance:,.0f} start, {args.spend:,.0f}/yr for {args.years} yrs")
    print(f"      {args.ret*100:.1f}% return, {args.vol*100:.1f}% vol, "
          f"{args.inflation*100:.1f}% inflation\n")
    print(f"Success rate:    {result.success_rate * 100:.1f}%  ({result.runs} runs)")
    print("Ending balance percentiles:")
    for p in (10, 25, 50, 75, 90):
        print(f"  {p:>3}th:  {result.percentiles[p]:,.0f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
