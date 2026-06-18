"""mckit — dependency-free Monte Carlo retirement simulator.

Simulates many portfolio paths under random annual returns to estimate the
probability of not running out of money, plus percentile ending balances.
"""
from .simulate import Plan, SimulationResult, simulate, safe_withdrawal_rate

__all__ = ["Plan", "SimulationResult", "simulate", "safe_withdrawal_rate"]
