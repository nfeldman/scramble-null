import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from panel_analysis import canon, sweep


def obj(oid, cluster, locus, terr, primary):
    return {"id": oid, "gold_cluster": cluster, "locus": locus, "territory": [terr],
            "primary": primary, "distortion": primary, "steelman": "", "oblique": ""}


# A tiny gold corpus: two clusters in one block, plus a singleton in another.
CORPUS = [
    obj("a0", "A", "§7", 5, "the units are wrong alpha beta"),
    obj("a1", "A", "§7", 5, "the units are wrong alpha beta gamma"),  # near a0 lexically
    obj("b0", "B", "§7", 5, "multiplicity zeta eta theta"),           # distinct, same block
    obj("c0", "C", "§3", 4, "something entirely different"),          # other block
]


class TestSweepMechanics(unittest.TestCase):
    def test_k_falls_as_threshold_drops(self):
        """Lower threshold merges more, so K is non-increasing as the threshold falls."""
        pts = sweep.sweep(CORPUS, [0.95, 0.7, 0.4, 0.1], gold=True)
        ks = [p.k for p in pts]
        self.assertEqual(ks, sorted(ks, reverse=True))

    def test_stability_is_nan_at_the_first_point(self):
        pts = sweep.sweep(CORPUS, [0.5, 0.6], gold=False)
        self.assertNotEqual(pts[0].stability_to_prev, pts[0].stability_to_prev)  # nan
        self.assertTrue(0.0 <= pts[1].stability_to_prev <= 1.0)

    def test_a_perfect_matcher_scores_accuracy_one(self):
        """A sim_fn that returns 1.0 exactly for same-gold and 0.0 otherwise must yield
        pair-accuracy 1.0 at any threshold in (0,1)."""
        by = {o["id"]: o for o in CORPUS}

        def oracle(sa, sb):
            # signatures are unique per objection here; map back via primary text
            ga = next(o["gold_cluster"] for o in CORPUS if o["primary"] in sa or sa in o["distortion"])
            gb = next(o["gold_cluster"] for o in CORPUS if o["primary"] in sb or sb in o["distortion"])
            return 1.0 if ga == gb else 0.0

        pts = sweep.sweep(CORPUS, [0.5], sim_fn=oracle, gold=True)
        self.assertAlmostEqual(pts[0].pair_accuracy, 1.0)
        self.assertAlmostEqual(pts[0].same_recall, 1.0)
        self.assertAlmostEqual(pts[0].same_precision, 1.0)

    def test_accuracy_only_scores_within_block_pairs(self):
        # c0 is in a different block; it can never be compared, so it never affects
        # accuracy. Removing it must not change the score.
        with_c = sweep.sweep(CORPUS, [0.5], gold=True)[0]
        without_c = sweep.sweep(CORPUS[:3], [0.5], gold=True)[0]
        self.assertAlmostEqual(with_c.pair_accuracy, without_c.pair_accuracy)


class TestPlateaus(unittest.TestCase):
    def test_a_flat_labelling_is_one_wide_plateau(self):
        pts = sweep.sweep(CORPUS, [0.3, 0.4, 0.5, 0.6, 0.7], gold=False)
        # With difflib these strings barely merge, so the labelling is stable throughout.
        bands = sweep.plateaus(pts)
        self.assertTrue(bands)
        widest = max(bands, key=lambda b: b[1] - b[0])
        self.assertGreaterEqual(widest[1] - widest[0], 0.29)

    def test_no_plateau_when_every_step_changes(self):
        # Construct points by hand with alternating instability.
        pts = [
            sweep.SweepPoint(0.3, 5, float("nan")),
            sweep.SweepPoint(0.4, 4, 0.5),
            sweep.SweepPoint(0.5, 3, 0.5),
        ]
        self.assertEqual(sweep.plateaus(pts, tol=0.98), [])


class TestPluggableMatcher(unittest.TestCase):
    def test_assign_accepts_a_custom_sim_fn(self):
        """The hook MedCPT plugs into, tested without MedCPT."""
        # A sim_fn that merges everything: every within-block pair collapses.
        merge_all = lambda a, b: 1.0
        mapping, c = canon.assign(CORPUS, threshold=0.5, sim_fn=merge_all)
        # a0,a1,b0 share a block -> one canonical; c0 is its own.
        self.assertEqual(len(c.entries), 2)

    def test_custom_sim_fn_of_zero_splits_everything(self):
        split_all = lambda a, b: 0.0
        mapping, c = canon.assign(CORPUS, threshold=0.5, sim_fn=split_all)
        self.assertEqual(len(c.entries), len(CORPUS))

    def test_default_is_still_difflib(self):
        m1, c1 = canon.assign(CORPUS, threshold=0.5)
        m2, c2 = canon.assign(CORPUS, threshold=0.5, sim_fn=canon.similarity)
        self.assertEqual(c1.entries.keys(), c2.entries.keys())


if __name__ == "__main__":
    unittest.main()
