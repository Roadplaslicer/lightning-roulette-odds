"""python -m lightning_odds : print every table used in the README."""
from fractions import Fraction as F
from .model import (Scenario, uniform_counts, straight_up_rtp, implied_mean_multiplier,
                    outcome_table, moments, solve_geometric, MULTIPLIERS)
from .simulate import simulate
from .model import POCKETS

SPINS = 5_000_000


def scenarios():
    counts = uniform_counts()
    flat = {m: F(1, 6) for m in MULTIPLIERS}
    low = {50: F(40, 100), 100: F(30, 100), 200: F(15, 100), 300: F(8, 100), 400: F(4, 100), 500: F(3, 100)}
    return [Scenario("A flat (every multiplier equally likely)", counts, flat),
            Scenario("B low-heavy (40/30/15/8/4/3 %)", counts, low),
            Scenario("C tuned to 97.10% straight-up", counts, tuned(F(971, 1000))),
            Scenario("D tuned to 97.30% straight-up", counts, tuned(F(973, 1000)))]


def tuned(target):
    mean = implied_mean_multiplier(target, F(3))
    w = solve_geometric(float(mean))
    # normalise rounded fractions so they sum to exactly 1
    fw = {m: F(round(p * 10000), 10000) for m, p in w.items()}
    fw[50] += 1 - sum(fw.values())
    return fw


def main():
    print("Implied mean multiplier for a straight-up RTP (uniform 1-5 Lucky Numbers, mean 3)")
    for r in ("0.9710", "0.9730", "0.9500"):
        for pool in (37, 36):
            m = implied_mean_multiplier(F(r), F(3), pool)
            print(f"  RTP {r}  pool {pool}  mean multiplier {float(m):.2f}")
    print()
    for s in scenarios():
        rtp = straight_up_rtp(s)
        mean, sd = moments(s)
        sim = simulate(s, SPINS)
        se = sd / SPINS ** 0.5
        print(f"{s.name}")
        print(f"  mean multiplier {float(s.mean_multiplier):.2f}  P(number is lucky) {float(s.p_lucky):.4f}")
        lucky_share = s.p_lucky * s.mean_multiplier / POCKETS / rtp
        print(f"  P(lucky win on a spin) {float(s.p_lucky / POCKETS):.5f} (1 in {float(POCKETS / s.p_lucky):.0f})  share of return from lucky wins {float(lucky_share)*100:.1f}%")
        print(f"  exact straight-up RTP {float(rtp)*100:.3f}%  sd per spin {sd:.2f}")
        print(f"  simulated ({SPINS:,} spins, seed 2026) {sim['rtp']*100:.3f}%  (std. error {se*100:.2f} points)")
        print("  outcome            probability   net per unit")
        for lab, p, x in outcome_table(s):
            print(f"  {lab:<14} {float(p):>12.6f} {x:>10}")
        print()
    print(f"29:1 straight-up with no lightning: {30/37*100:.3f}%")
    print(f"European roulette straight-up RTP: {36/37*100:.3f}%")


if __name__ == "__main__":
    main()
