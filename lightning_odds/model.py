"""Straight-up model for single-zero Lightning Roulette.

Rules taken from Evolution's game page: 1 to 5 Lucky Numbers are struck per round,
a covered Lucky Number pays a random multiplier from 50x to 500x, and a
non-multiplied Straight Up bet pays 29:1. Everything else (how many numbers are
struck, how often each multiplier appears) is an assumption passed in by the caller.

Per the in-game help screen, multiplier m is the total return including the stake:
50x pays 49:1 and 500x pays 499:1 (profit m - 1, return m).
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

POCKETS = 37
BASE_PAYOUT = 29
MULTIPLIERS = (50, 100, 200, 300, 400, 500)


@dataclass(frozen=True)
class Scenario:
    name: str
    # P(number of Lucky Numbers = n), n = 1..5
    count_probs: Dict[int, Fraction]
    # P(multiplier = m) for a struck number
    mult_probs: Dict[int, Fraction]
    # how many numbers can be struck: 37 (zero included) or 36 (1-36 only)
    pool: int = 37

    def __post_init__(self):
        if sum(self.count_probs.values()) != 1:
            raise ValueError("count probabilities must sum to 1")
        if sum(self.mult_probs.values()) != 1:
            raise ValueError("multiplier probabilities must sum to 1")
        if min(self.mult_probs) < 50 or max(self.mult_probs) > 500:
            raise ValueError("multipliers must lie in 50..500")
        if not set(self.count_probs) <= {1, 2, 3, 4, 5}:
            raise ValueError("1 to 5 Lucky Numbers")

    @property
    def mean_count(self) -> Fraction:
        return sum(n * p for n, p in self.count_probs.items())

    @property
    def mean_multiplier(self) -> Fraction:
        return sum(m * p for m, p in self.mult_probs.items())

    @property
    def p_lucky(self) -> Fraction:
        """Chance that one given number from the pool (13, say) is struck by lightning."""
        return self.mean_count / self.pool


def uniform_counts() -> Dict[int, Fraction]:
    return {n: Fraction(1, 5) for n in range(1, 6)}


def straight_up_rtp(s: Scenario) -> Fraction:
    """Expected return per unit staked on one number (stake included)."""
    q = s.p_lucky
    win_plain = (1 - q) * (BASE_PAYOUT + 1)
    win_lucky = q * s.mean_multiplier
    return (win_plain + win_lucky) / POCKETS


def implied_mean_multiplier(target_rtp: Fraction, mean_count: Fraction, pool: int = POCKETS) -> Fraction:
    """Mean multiplier needed so a straight-up bet returns target_rtp."""
    q = mean_count / pool
    return (BASE_PAYOUT + 1) + (POCKETS * target_rtp - (BASE_PAYOUT + 1)) / q


def outcome_table(s: Scenario) -> List[Tuple[str, Fraction, int]]:
    """(label, probability, net profit per unit stake) for one straight-up bet."""
    q = s.p_lucky
    rows = [("lose", Fraction(POCKETS - 1, POCKETS), -1),
            ("win 29:1", (1 - q) / POCKETS, BASE_PAYOUT)]
    for m, p in sorted(s.mult_probs.items()):
        rows.append((f"win {m - 1}:1", q * p / POCKETS, m - 1))
    return rows


def moments(s: Scenario) -> Tuple[float, float]:
    """(mean net result, standard deviation) per unit stake."""
    rows = outcome_table(s)
    mean = sum(float(p) * x for _, p, x in rows)
    var = sum(float(p) * (x - mean) ** 2 for _, p, x in rows)
    return mean, var ** 0.5


def geometric_weights(ratio: float, mults: Sequence[int] = MULTIPLIERS) -> Dict[int, float]:
    raw = [ratio ** i for i in range(len(mults))]
    t = sum(raw)
    return {m: r / t for m, r in zip(mults, raw)}


def solve_geometric(target_mean: float, mults: Sequence[int] = MULTIPLIERS) -> Dict[int, float]:
    """Weights w_i ~ r^i over the multiplier ladder whose mean equals target_mean.

    A smaller r puts more weight on the low multipliers. Bisection on r.
    """
    lo, hi = 1e-6, 1.0
    if not (mults[0] <= target_mean <= sum(mults) / len(mults)):
        raise ValueError("target mean not reachable with decreasing weights")
    for _ in range(200):
        mid = (lo + hi) / 2
        w = geometric_weights(mid, mults)
        mean = sum(m * p for m, p in w.items())
        if mean < target_mean:
            lo = mid
        else:
            hi = mid
    return geometric_weights((lo + hi) / 2, mults)
