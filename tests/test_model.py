import unittest
from fractions import Fraction as F
from lightning_odds import Scenario, straight_up_rtp, implied_mean_multiplier, outcome_table, simulate, solve_geometric
from lightning_odds.model import uniform_counts, MULTIPLIERS
from lightning_odds.cli import tuned


def flat(pool=37):
    return Scenario("flat", uniform_counts(), {m: F(1, 6) for m in MULTIPLIERS}, pool)


class ModelTests(unittest.TestCase):
    def test_without_multipliers_29_to_1_returns_30_over_37(self):
        # formula check: a mean multiplier of 30 (total return) means lightning adds nothing
        self.assertEqual(implied_mean_multiplier(F(30, 37), F(3)), 30)

    def test_page_identity_n_times_m_minus_30(self):
        # N x (m - 30) = 37 x (37 x 0.971 - 30) = 219.3 for RTP 97.10%
        m = implied_mean_multiplier(F(971, 1000), F(3))
        self.assertEqual(3 * (m - 30), 37 * (37 * F(971, 1000) - 30))
        self.assertAlmostEqual(float(m), 103.1, places=1)

    def test_50x_pays_49_to_1(self):
        s = Scenario("x", {1: F(1)}, {50: F(1)})
        self.assertIn(("win 49:1", F(1, 37) * F(1, 37), 49), outcome_table(s))

    def test_one_lucky_number_needs_252x_to_match_european(self):
        self.assertEqual(implied_mean_multiplier(F(36, 37), F(1)), 252)

    def test_probabilities_sum_to_one(self):
        self.assertEqual(sum(p for _, p, _ in outcome_table(flat())), F(1, 37) + F(36, 37))

    def test_expected_value_matches_rtp(self):
        s = flat()
        ev = sum(p * (x + 1) for _, p, x in outcome_table(s))
        self.assertEqual(ev, straight_up_rtp(s))

    def test_flat_scenario_value(self):
        # q = 3/37, mean multiplier 775/3
        self.assertEqual(straight_up_rtp(flat()), (F(34, 37) * 30 + F(3, 37) * F(775, 3)) / 37)

    def test_implied_mean_roundtrip(self):
        for target in (F(971, 1000), F(973, 1000)):
            m = implied_mean_multiplier(target, F(3))
            s = Scenario("x", uniform_counts(), {50: 1 - (m - 50) / 450, 500: (m - 50) / 450})
            self.assertEqual(straight_up_rtp(s), target)

    def test_tuned_scenarios_hit_target(self):
        for target in (F(971, 1000), F(973, 1000)):
            s = Scenario("t", uniform_counts(), tuned(target))
            self.assertAlmostEqual(float(straight_up_rtp(s)), float(target), places=4)

    def test_solver_mean(self):
        w = solve_geometric(103.0)
        self.assertAlmostEqual(sum(m * p for m, p in w.items()), 103.0, places=6)

    def test_invalid_multiplier_rejected(self):
        with self.assertRaises(ValueError):
            Scenario("bad", uniform_counts(), {20: F(1)})

    def test_simulation_close_to_exact(self):
        s = flat()
        sim = simulate(s, 1_000_000, seed=7)
        self.assertLess(abs(sim["rtp"] - float(straight_up_rtp(s))), 0.06)
        self.assertAlmostEqual(sim["win_rate"], 1 / 37, delta=0.0005)

    def test_simulation_reproducible(self):
        s = flat()
        self.assertEqual(simulate(s, 20000, seed=1), simulate(s, 20000, seed=1))


if __name__ == "__main__":
    unittest.main()
