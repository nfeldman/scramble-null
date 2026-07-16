import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import crossover
import tailrisk


class TestAnalytic(unittest.TestCase):
    def test_z_quantile_round_trips(self):
        for p in (0.01, 0.1, 0.5, 0.8, 0.975, 0.999):
            self.assertAlmostEqual(crossover.phi(crossover.z_quantile(p)), p, places=7)

    def test_z975(self):
        self.assertAlmostEqual(crossover.z_quantile(0.975), 1.959964, places=5)

    def test_interaction_is_exactly_twice_as_noisy_as_the_main_effect(self):
        """P1's lead objection, as an identity.

        Independent of sigma, rho and n: pairing buys precision on tau and the
        between-groups contrast of the paired differences does not inherit it.
        """
        for n in (16, 64, 250, 1000):
            self.assertAlmostEqual(crossover.se_ratio_interaction_vs_main(n), 2.0, places=9)

    def test_four_x_rule(self):
        """Same-size interaction needs 4x the n; half-size needs 16x."""
        n_main = crossover.required_n_per_arm(0.5, 1.0, 0.5) / 4.0  # main effect equivalent
        n_same = crossover.required_n_per_arm(0.5, 1.0, 0.5)
        n_half = crossover.required_n_per_arm(0.25, 1.0, 0.5)
        self.assertAlmostEqual(n_same / n_main, 4.0, places=6)
        self.assertAlmostEqual(n_half / n_same, 4.0, places=6)
        self.assertAlmostEqual(n_half / n_main, 16.0, places=6)

    def test_required_n_agrees_with_power(self):
        for rho in (0.3, 0.5, 0.7):
            for gamma in (0.3, 0.5):
                n = crossover.required_n_per_arm(gamma, 1.0, rho, power=0.80)
                p = crossover.power_interaction(gamma, 1.0, rho, round(n), round(n))
                self.assertAlmostEqual(p, 0.80, places=2)

    def test_power_is_monotone_in_effect_and_rho(self):
        self.assertLess(
            crossover.power_interaction(0.2, 1.0, 0.5, 64, 64),
            crossover.power_interaction(0.5, 1.0, 0.5, 64, 64),
        )
        # Higher rho shrinks the difference-score variance, so power rises.
        self.assertLess(
            crossover.power_interaction(0.5, 1.0, 0.3, 64, 64),
            crossover.power_interaction(0.5, 1.0, 0.7, 64, 64),
        )

    def test_the_two_readings_of_a_target_coincide_only_at_rho_half(self):
        self.assertAlmostEqual(crossover.target_in_both_units(0.5, 1.0, 0.5)["ratio_between_readings"], 1.0, places=9)
        self.assertGreater(crossover.target_in_both_units(0.5, 1.0, 0.3)["ratio_between_readings"], 1.0)
        self.assertLess(crossover.target_in_both_units(0.5, 1.0, 0.7)["ratio_between_readings"], 1.0)


class TestThreats(unittest.TestCase):
    def test_clean_design_is_unbiased_and_holds_nominal_type_one(self):
        r = crossover.simulate(n_per_arm=64, gamma=0.0, reps=3000, seed=1)
        self.assertAlmostEqual(r.bias, 0.0, delta=0.02)
        self.assertAlmostEqual(r.empirical_rejection_rate, 0.05, delta=0.02)

    def test_monte_carlo_power_matches_the_analytic_result(self):
        mc = crossover.simulate(n_per_arm=64, rho=0.5, tau=-0.5, gamma=0.4, reps=4000, seed=2)
        analytic = crossover.power_interaction(0.4, 1.0, 0.5, 64, 64)
        self.assertAlmostEqual(mc.empirical_rejection_rate, analytic, delta=0.03)

    def test_non_invariance_manufactures_an_interaction_from_a_true_null(self):
        """P3, quantified: bias = tau*(loading_ptsd - loading_ctrl), with gamma = 0.

        No differential drug effect exists anywhere in this DGP. The estimate is
        nonzero anyway, purely because the outcome scale does not mean the same thing
        in the two strata.
        """
        tau, lp = -0.5, 1.2
        r = crossover.simulate(n_per_arm=64, tau=tau, gamma=0.0, loading_ptsd=lp, reps=4000, seed=3)
        expected = tau * (lp - 1.0)  # -0.1
        self.assertAlmostEqual(r.mean_gamma_hat, expected, delta=0.02)
        self.assertLess(r.mean_gamma_hat, -0.05)  # signed, not just nonzero

    def test_the_phantom_interaction_scales_with_the_drug_working(self):
        """The better the treatment, the larger the artifact. Direction and magnitude."""
        weak = crossover.simulate(n_per_arm=64, tau=-0.2, gamma=0.0, loading_ptsd=1.2, reps=3000, seed=4)
        strong = crossover.simulate(n_per_arm=64, tau=-0.8, gamma=0.0, loading_ptsd=1.2, reps=3000, seed=4)
        self.assertLess(abs(weak.mean_gamma_hat), abs(strong.mean_gamma_hat))

    def test_invariant_loadings_manufacture_nothing(self):
        r = crossover.simulate(n_per_arm=64, tau=-0.5, gamma=0.0, loading_ptsd=1.0, reps=3000, seed=5)
        self.assertAlmostEqual(r.mean_gamma_hat, 0.0, delta=0.02)

    def test_leakage_lands_on_the_interaction_one_for_one(self):
        r = crossover.simulate(n_per_arm=64, gamma=0.0, leakage=0.25, reps=4000, seed=6)
        self.assertAlmostEqual(r.mean_gamma_hat, 0.25, delta=0.02)

    def test_differential_mnar_dropout_biases_the_completer_estimate(self):
        clean = crossover.simulate(n_per_arm=64, gamma=0.3, reps=3000, seed=7)
        biased = crossover.simulate(
            n_per_arm=64, gamma=0.3, dropout_ctrl=-2.5, dropout_ptsd=-1.0, dropout_slope=1.2,
            reps=3000, seed=7,
        )
        self.assertAlmostEqual(clean.bias, 0.0, delta=0.02)
        self.assertGreater(abs(biased.bias), 0.05)
        self.assertLess(biased.mean_retained, clean.mean_retained)

    def test_mar_dropout_without_slope_does_not_bias(self):
        """Differential dropout alone is survivable; MNAR dropout is not."""
        r = crossover.simulate(
            n_per_arm=64, gamma=0.3, dropout_ctrl=-2.5, dropout_ptsd=-1.0, dropout_slope=0.0,
            reps=3000, seed=8,
        )
        self.assertAlmostEqual(r.bias, 0.0, delta=0.03)


class TestTailRisk(unittest.TestCase):
    def test_expected_events(self):
        self.assertAlmostEqual(tailrisk.expected_events(0.01, 24.6), 0.246)

    def test_p_at_least_one(self):
        self.assertAlmostEqual(tailrisk.p_at_least(1, 0.25), 1 - 2.718281828459045**-0.25, places=9)

    def test_p_at_least_is_monotone(self):
        self.assertGreater(tailrisk.p_at_least(1, 0.5), tailrisk.p_at_least(2, 0.5))
        self.assertGreater(tailrisk.p_at_least(1, 1.0), tailrisk.p_at_least(1, 0.5))

    def test_rare_event_cannot_trigger_its_stopping_rule(self):
        """P4's objection, as a probability rather than a metaphor."""
        lam = tailrisk.expected_events(0.0005, 24.6)  # serious cardiac, ~25 person-years
        self.assertLess(tailrisk.p_at_least(1, lam), 0.02)

    def test_poisson_ci_brackets_the_count(self):
        for k in (1, 3, 10):
            lo, hi = tailrisk.poisson_ci(k)
            self.assertLess(lo, k)
            self.assertGreater(hi, k)

    def test_poisson_ci_zero_count(self):
        lo, hi = tailrisk.poisson_ci(0)
        self.assertEqual(lo, 0.0)
        self.assertAlmostEqual(hi, 3.689, places=2)  # standard rule-of-three-ish upper bound

    def test_poisson_ci_known_value(self):
        # Exact Garwood interval for k=5 is approximately (1.623, 11.668)
        lo, hi = tailrisk.poisson_ci(5)
        self.assertAlmostEqual(lo, 1.623, places=2)
        self.assertAlmostEqual(hi, 11.668, places=2)


if __name__ == "__main__":
    unittest.main()
