import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from panel_analysis import canon


def obj(oid, locus, territory, distortion, primary=""):
    return {"id": oid, "locus": locus, "territory": territory, "distortion": distortion, "primary": primary}


class TestNormalizeLocus(unittest.TestCase):
    def test_section(self):
        self.assertEqual(canon.normalize_locus("§7, the sample-size logic"), "§7")
        self.assertEqual(canon.normalize_locus("§ 11 interpretation table"), "§11")

    def test_table(self):
        self.assertEqual(canon.normalize_locus("Table 3 in the appendix"), "table:3")

    def test_freeform_falls_back_to_tokens(self):
        self.assertEqual(canon.normalize_locus("the washout description"), "the washout description")

    def test_empty(self):
        self.assertEqual(canon.normalize_locus(""), "(unanchored)")


class TestBlocking(unittest.TestCase):
    def test_different_sections_never_merge(self):
        """Blocking is what stops a power objection merging with an ethics one."""
        a = obj("P1-1", "§7 power", [5], "biases the interaction downward")
        b = obj("P4-1", "§9 safety", [5], "biases the interaction downward")
        mapping, _ = canon.assign([a, b])
        self.assertNotEqual(mapping["P1-1"], mapping["P4-1"])

    def test_different_territories_never_merge(self):
        a = obj("P1-1", "§7", [5], "identical text here")
        b = obj("P2-1", "§7", [8], "identical text here")
        mapping, _ = canon.assign([a, b])
        self.assertNotEqual(mapping["P1-1"], mapping["P2-1"])


class TestAssign(unittest.TestCase):
    def test_identical_objections_collapse(self):
        a = obj("P1-1", "§7", [5], "the 0.50 SD target is expressed in the wrong SD")
        b = obj("P1-2", "§7", [5], "the 0.50 SD target is expressed in the wrong SD")
        mapping, c = canon.assign([a, b])
        self.assertEqual(mapping["P1-1"], mapping["P1-2"])
        self.assertEqual(len(c.entries), 1)

    def test_unrelated_objections_stay_apart(self):
        a = obj("P1-1", "§7", [5], "the target effect is in uninterpretable units")
        b = obj("P1-2", "§7", [5], "zzzz qqqq wholly unrelated wording about nothing at all")
        mapping, c = canon.assign([a, b])
        self.assertNotEqual(mapping["P1-1"], mapping["P1-2"])
        self.assertEqual(len(c.entries), 2)

    def test_assignment_is_order_independent(self):
        """Greedy clustering is order-dependent; the sort is what makes it reproducible."""
        a = obj("P1-1", "§7", [5], "the 0.50 SD target uses the wrong standard deviation")
        b = obj("P1-2", "§7", [5], "the 0.50 SD target uses the wrong standard deviation")
        c_ = obj("P1-3", "§7", [5], "multiplicity across seven moderators is uncorrected")
        m1, _ = canon.assign([a, b, c_])
        m2, _ = canon.assign([c_, b, a])
        same1 = m1["P1-1"] == m1["P1-2"]
        same2 = m2["P1-1"] == m2["P1-2"]
        self.assertEqual(same1, same2)

    def test_frozen_canon_assigns_rather_than_reclusters(self):
        first = [obj("P1-1", "§7", [5], "the target effect uses the wrong standard deviation")]
        _, frozen = canon.assign(first)
        ids_before = set(frozen.entries)

        later = [obj("P1-9", "§7", [5], "the target effect uses the wrong standard deviation")]
        mapping, grown = canon.assign(later, canon=frozen)
        self.assertEqual(set(grown.entries), ids_before, "must not mint a new id for the same objection")
        self.assertIn(mapping["P1-9"], ids_before)

    def test_grow_false_marks_unmatched_instead_of_inventing(self):
        _, frozen = canon.assign([obj("P1-1", "§7", [5], "the target effect uses the wrong SD")])
        novel = [obj("P2-1", "§3", [3], "collateral is corrupted by the exposure itself")]
        mapping, c = canon.assign(novel, canon=frozen, grow=False)
        self.assertEqual(mapping["P2-1"], "UNMATCHED")
        self.assertEqual(len(c.entries), 1)


class TestAgreement(unittest.TestCase):
    def test_identical_labellings(self):
        a = {"x": "C1", "y": "C1", "z": "C2"}
        self.assertEqual(canon.agreement(a, dict(a)), 1.0)

    def test_relabelled_but_structurally_identical(self):
        """Agreement is pairwise, so the two labellings need not share ids."""
        a = {"x": "C1", "y": "C1", "z": "C2"}
        b = {"x": "Q9", "y": "Q9", "z": "Q4"}
        self.assertEqual(canon.agreement(a, b), 1.0)

    def test_total_structural_disagreement(self):
        a = {"x": "C1", "y": "C1"}
        b = {"x": "Q1", "y": "Q2"}
        self.assertEqual(canon.agreement(a, b), 0.0)

    def test_partial(self):
        a = {"x": "C1", "y": "C1", "z": "C1"}
        b = {"x": "Q1", "y": "Q1", "z": "Q2"}
        # pairs: (x,y) same/same agree; (x,z) same/diff; (y,z) same/diff -> 1/3
        self.assertAlmostEqual(canon.agreement(a, b), 1 / 3)

    def test_too_few_shared_is_nan(self):
        import math

        self.assertTrue(math.isnan(canon.agreement({"x": "C1"}, {"x": "Q1"})))


if __name__ == "__main__":
    unittest.main()
