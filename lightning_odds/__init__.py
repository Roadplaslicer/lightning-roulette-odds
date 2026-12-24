"""Exact straight-up maths for Lightning Roulette under stated multiplier assumptions."""
from .model import (
    Scenario, straight_up_rtp, implied_mean_multiplier, outcome_table,
    geometric_weights, solve_geometric, moments,
)
from .simulate import simulate

__all__ = ["Scenario", "straight_up_rtp", "implied_mean_multiplier", "outcome_table",
           "geometric_weights", "solve_geometric", "moments", "simulate"]
