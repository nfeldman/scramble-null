import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from panel_analysis import stats


class TestWilson(unittest.TestCase):
    def test_k8_n10_is_wide(self):
        """The calibration fact the whole replicate budget rests on."""
        lo, hi = stats.wilson_ci(8, 10)
        self.assertAlmostEqual(lo, 0.490, places=2)
        self.assertAlmostEqual(hi, 0.943, places=2)

    def test_degenerate_counts_do_not_claim_certainty(self):
        # Wald would return (0,0) and (1,1) here. That is the reason for Wilson:
        # 0/10 must not read as "never" and 10/10 must not read as "always".
        lo, hi = stats.wilson_ci(0, 10)
        self.assertEqual(lo, 0.0)
        self.assertGreater(hi, 0.25)
        lo, hi = stats.wilson_ci(10, 10)
        self.assertLess(lo, 0.75)
        self.assertAlmostEqual(hi, 1.0, places=9)

    def test_interval_narrows_with_n(self):
        w10 = lambda: stats.wilson_ci(8, 10)
        w100 = lambda: stats.wilson_ci(80, 100)
        self.assertGreater(w10()[1] - w10()[0], w100()[1] - w100()[0])

    def test_empty(self):
        self.assertEqual(stats.wilson_ci(0, 0), (0.0, 1.0))


class TestKrippendorff(unittest.TestCase):
    def test_perfect_agreement(self):
        self.assertAlmostEqual(stats.krippendorff_alpha_ordinal([[0, 0], [1, 1]]), 1.0, places=9)

    def test_systematic_disagreement_is_negative(self):
        # Hand-computed: Do=4, De=8/3, alpha = 1 - 1.5 = -0.5
        self.assertAlmostEqual(stats.krippendorff_alpha_ordinal([[0, 1], [0, 1]]), -0.5, places=9)

    def test_units_rated_once_are_dropped(self):
        self.assertAlmostEqual(
            stats.krippendorff_alpha_ordinal([[0, 0], [1, 1], [0], [1]]), 1.0, places=9
        )

    def test_no_ratings(self):
        self.assertTrue(math.isnan(stats.krippendorff_alpha_ordinal([[0], [1]])))

    def test_single_category_is_unit_by_convention(self):
        self.assertEqual(stats.krippendorff_alpha_ordinal([[2, 2], [2, 2]]), 1.0)

    def test_ordinal_metric_punishes_distance(self):
        """Demonstrated-vs-Speculative must cost more than Grounded-vs-Asserted."""
        near = stats.krippendorff_alpha_ordinal([[1, 2], [1, 2], [0, 0], [3, 3]])
        far = stats.krippendorff_alpha_ordinal([[0, 3], [0, 3], [0, 0], [3, 3]])
        self.assertGreater(near, far)


class TestConfidenceAlpha(unittest.TestCase):
    def test_stable_gate(self):
        a = stats.confidence_alpha(
            {"C1": ["Demonstrated", "Demonstrated"], "C2": ["Asserted", "Asserted"]}
        )
        self.assertAlmostEqual(a, 1.0, places=9)

    def test_flipping_gate_is_caught(self):
        a = stats.confidence_alpha(
            {"C1": ["Demonstrated", "Speculative"], "C2": ["Speculative", "Demonstrated"]}
        )
        self.assertLess(a, 0.0)

    def test_unknown_labels_ignored(self):
        a = stats.confidence_alpha({"C1": ["Demonstrated", "bogus", "Demonstrated"]})
        self.assertAlmostEqual(a, 1.0, places=9)


class TestFisher(unittest.TestCase):
    def test_tea_tasting(self):
        """Fisher's own example. If this drifts, the null-model p-values are fiction."""
        self.assertAlmostEqual(stats.fisher_exact_2x2(3, 1, 1, 3), 0.4857, places=4)

    def test_no_difference_is_p_one(self):
        self.assertAlmostEqual(stats.fisher_exact_2x2(5, 5, 5, 5), 1.0, places=9)

    def test_total_separation_is_tiny(self):
        self.assertLess(stats.fisher_exact_2x2(10, 0, 0, 10), 0.001)

    def test_symmetric_under_row_swap(self):
        self.assertAlmostEqual(
            stats.fisher_exact_2x2(7, 3, 2, 8), stats.fisher_exact_2x2(2, 8, 7, 3), places=12
        )

    def test_p_is_a_probability(self):
        for t in ((1, 9, 9, 1), (0, 10, 10, 0), (4, 6, 5, 5), (10, 10, 10, 10)):
            p = stats.fisher_exact_2x2(*t)
            self.assertGreaterEqual(p, 0.0)
            self.assertLessEqual(p, 1.0)

    def test_the_case_that_matters(self):
        """Composition pass: 4/10 real vs 4/10 scrambled is no evidence of anything."""
        self.assertGreater(stats.fisher_exact_2x2(4, 6, 4, 6), 0.05)

    def test_empty_table(self):
        self.assertTrue(math.isnan(stats.fisher_exact_2x2(0, 0, 0, 0)))


class TestJaccard(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(stats.jaccard({1, 2}, {1, 2}), 1.0)
        self.assertEqual(stats.jaccard({1}, {2}), 0.0)
        self.assertAlmostEqual(stats.jaccard({1, 2}, {2, 3}), 1 / 3)

    def test_two_empty_sets_agree(self):
        # Two seats that both raised nothing agree completely; treating that as
        # undefined would silently drop the quietest cells from the diagnostic.
        self.assertEqual(stats.jaccard(set(), set()), 1.0)


class TestMonoculture(unittest.TestCase):
    def test_identical_personas_show_no_lift(self):
        """Six hats, one head: persona_lift must not be positive."""
        cells = {}
        for seat in ("P1", "P2"):
            for r in (1, 2):
                cells[(seat, "m", r)] = {"C1", "C2"}
        d = stats.monoculture_diagnostic(cells)
        self.assertAlmostEqual(d["same_seat_same_model"], 1.0)
        self.assertAlmostEqual(d["diff_seat_same_model"], 1.0)
        self.assertAlmostEqual(d["persona_lift"], 0.0)

    def test_genuinely_distinct_personas_show_lift(self):
        cells = {
            ("P1", "m", 1): {"A", "B"},
            ("P1", "m", 2): {"A", "B"},
            ("P2", "m", 1): {"X", "Y"},
            ("P2", "m", 2): {"X", "Y"},
        }
        d = stats.monoculture_diagnostic(cells)
        self.assertAlmostEqual(d["same_seat_same_model"], 1.0)
        self.assertAlmostEqual(d["diff_seat_same_model"], 0.0)
        self.assertAlmostEqual(d["persona_lift"], 1.0)

    def test_model_lift_detects_cross_model_divergence(self):
        cells = {
            ("P1", "a", 1): {"A"},
            ("P1", "a", 2): {"A"},
            ("P1", "b", 1): {"Z"},
            ("P1", "b", 2): {"Z"},
        }
        d = stats.monoculture_diagnostic(cells)
        self.assertAlmostEqual(d["model_lift"], 1.0)

    def test_single_cell_is_nan_not_a_lie(self):
        d = stats.monoculture_diagnostic({("P1", "m", 1): {"A"}})
        self.assertTrue(math.isnan(d["same_seat_same_model"]))


class TestEntropy(unittest.TestCase):
    def test_unanimous_is_zero(self):
        self.assertEqual(stats.normalized_entropy(["Showable"] * 5), 0.0)

    def test_even_split_is_one(self):
        self.assertAlmostEqual(stats.normalized_entropy(["A", "B"]), 1.0)

    def test_lopsided_is_low(self):
        self.assertLess(stats.normalized_entropy(["A"] * 9 + ["B"]), 0.5)

    def test_singleton(self):
        self.assertEqual(stats.normalized_entropy(["A"]), 0.0)


if __name__ == "__main__":
    unittest.main()
