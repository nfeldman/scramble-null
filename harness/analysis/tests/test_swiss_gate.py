"""
Pin the swiss-cheese gate's decision logic. These stay GREEN: they assert the classifier
is correct, not that any particular run passes. The run-data verdict (red now, green after
the composition-pass redesign) is `swiss_gate_check.py`'s job, not a unit test's — the same
split the repo already uses for the authority gate (pure admissibility logic tested apart
from the runtime that applies it).
"""

import unittest

from panel_analysis.swiss_gate import (
    MAX_SCRAMBLED_COMPOSITE_RATE,
    MIN_SEPARATION,
    swiss_cheese_gate,
)


class TestSwissCheeseGate(unittest.TestCase):
    def test_current_reality_fails_on_both_counts(self):
        """real 7/7, scrambled 6/6 — the leak-free control result. This is what a
        story-generator composition pass looks like, and the gate must reject it."""
        v = swiss_cheese_gate(7, 7, 6, 6)
        self.assertFalse(v.passed)
        # Both defects present: no separation AND scrambled rate at the ceiling's far side.
        self.assertEqual(len(v.reasons), 2)
        self.assertTrue(any("invents fatal paths" in r for r in v.reasons))
        self.assertTrue(any("does not distinguish" in r for r in v.reasons))

    def test_a_working_redesign_passes(self):
        """What the redesign must achieve: finds composites in real objections but rarely
        in grafted noise, with a clear margin."""
        v = swiss_cheese_gate(6, 7, 1, 6)  # real 0.86, scrambled 0.17, sep 0.69
        self.assertTrue(v.passed, v.reasons)
        self.assertAlmostEqual(v.scrambled_rate, 1 / 6, places=4)

    def test_low_scrambled_but_no_separation_fails(self):
        """Both arms rarely find composites (real 1/8, scrambled 1/8). The pass is quiet,
        but it has not shown it discriminates — separation gate must catch this."""
        v = swiss_cheese_gate(1, 8, 1, 8)
        self.assertFalse(v.passed)
        self.assertTrue(any("does not distinguish" in r for r in v.reasons))
        self.assertFalse(any("invents fatal paths" in r for r in v.reasons))

    def test_good_separation_but_scrambled_over_ceiling_fails(self):
        """Real 1.0, scrambled 0.5: a full 0.5 separation, but the pass still invents a
        composite in half of pure noise. Ceiling gate must catch this even though the
        separation looks healthy."""
        v = swiss_cheese_gate(8, 8, 4, 8)
        self.assertFalse(v.passed)
        self.assertTrue(any("invents fatal paths" in r for r in v.reasons))

    def test_no_null_distribution_never_passes(self):
        """No scrambled cells: a pass that reports a composite on any input looks exactly
        like one that works. A gate with no null must fail, not pass by omission."""
        v = swiss_cheese_gate(7, 7, 0, 0)
        self.assertFalse(v.passed)
        self.assertTrue(any("insufficient data" in r for r in v.reasons))

    def test_thresholds_are_the_named_policy(self):
        """The boundary is exactly the constants — a regression here means someone moved
        the policy without meaning to. real 10/10 fixes separation; vary only scrambled."""
        # scrambled rate exactly at the ceiling passes the ceiling clause (<=, not <).
        at_ceiling = round(MAX_SCRAMBLED_COMPOSITE_RATE * 100)
        v_ok = swiss_cheese_gate(100, 100, at_ceiling, 100)
        self.assertFalse(any("invents fatal paths" in r for r in v_ok.reasons))
        # One point above the ceiling trips it.
        v_bad = swiss_cheese_gate(100, 100, at_ceiling + 1, 100)
        self.assertTrue(any("invents fatal paths" in r for r in v_bad.reasons))
        self.assertGreater(MIN_SEPARATION, 0.0)


if __name__ == "__main__":
    unittest.main()
