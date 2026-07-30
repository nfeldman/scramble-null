#!/usr/bin/env python3
"""Tests for the viability gate — specifically that it does NOT repeat the 2026-07-30 abort."""
import sys, os, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_arm import viable, pair_state

F = "deepseek/deepseek-v4-pro"
ALL = ["panelists", "null-arguer", "adjudicator", "swiss-cheese-null"]


def cell(seat, rep, ok=True, fam=F):
    return {"model_family": fam, "seat": seat, "replicate": rep, "ok": ok}


class ViabilityGate(unittest.TestCase):
    def test_the_actual_2026_07_30_state_is_viable(self):
        """THE REGRESSION TEST. 91 real adjudications, 13 failed, scramble not yet run.
        The old rate gate aborted here at 12% and stranded the arm. The floor is 73 and 91
        replicates can still pair, so this must be VIABLE."""
        rows = [cell("adjudicator", r) for r in range(1, 92)]
        rows += [cell("adjudicator", r, ok=False) for r in range(92, 105)]
        ok, why = viable(rows, F, floor=73, replicates=104, stages_left=["swiss-cheese-null"])
        self.assertTrue(ok, f"must continue to the pairing stage: {why}")

    def test_aborts_only_when_the_floor_is_truly_unreachable(self):
        """40 replicates dead on a finished pair seat -> ceiling 64 < floor 73."""
        rows = [cell("adjudicator", r, ok=False) for r in range(1, 41)]
        ok, why = viable(rows, F, floor=73, replicates=104, stages_left=["swiss-cheese-null"])
        self.assertFalse(ok, why)
        self.assertIn("ceiling", why)

    def test_failures_on_a_stage_that_will_rerun_are_recoverable(self):
        """Same 40 failures, but the adjudicator stage is still queued -> retryable."""
        rows = [cell("adjudicator", r, ok=False) for r in range(1, 41)]
        ok, _ = viable(rows, F, floor=73, replicates=104,
                       stages_left=["adjudicator", "swiss-cheese-null"])
        self.assertTrue(ok)

    def test_a_high_failure_rate_alone_never_aborts(self):
        """50% failure on panelists is survivable; no pair seat is dead."""
        rows = [cell("P1", r, ok=(r % 2 == 0)) for r in range(1, 105)]
        ok, _ = viable(rows, F, floor=73, replicates=104, stages_left=ALL)
        self.assertTrue(ok, "a rate must not, by itself, stop a run")

    def test_other_families_do_not_contaminate(self):
        rows = [cell("adjudicator", r, ok=False, fam="google/x") for r in range(1, 105)]
        ok, _ = viable(rows, F, floor=73, replicates=104, stages_left=["swiss-cheese-null"])
        self.assertTrue(ok)

    def test_pair_state_counts_the_intersection(self):
        rows = [cell("adjudicator", r) for r in (1, 2, 3)] + \
               [cell("adjudicator-null", r) for r in (2, 3, 4)]
        self.assertEqual(pair_state(rows, F), (2, 3, 3))


if __name__ == "__main__":
    unittest.main(verbosity=2)
