import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from panel_analysis.adjudicate import (
    Confidence,
    Disposition,
    NullVerdict,
    Precedence,
    Verdict,
    admissible_dispositions,
    admissible_verdicts,
    validate_adjudication,
)


class TestDispositionGate(unittest.TestCase):
    def test_only_demonstrated_can_block(self):
        for c in (Confidence.GROUNDED, Confidence.ASSERTED, Confidence.SPECULATIVE):
            self.assertNotIn(
                Disposition.BLOCKING,
                admissible_dispositions(c, NullVerdict.SURVIVES),
                f"{c.value} must never reach BLOCKING",
            )
        self.assertIn(
            Disposition.BLOCKING,
            admissible_dispositions(Confidence.DEMONSTRATED, NullVerdict.SURVIVES),
        )

    def test_repairable_requires_at_least_grounded(self):
        self.assertIn(Disposition.REPAIRABLE, admissible_dispositions(Confidence.GROUNDED, NullVerdict.SURVIVES))
        for c in (Confidence.ASSERTED, Confidence.SPECULATIVE):
            self.assertNotIn(Disposition.REPAIRABLE, admissible_dispositions(c, NullVerdict.SURVIVES))

    def test_asserted_and_speculative_are_open_questions_only(self):
        for c in (Confidence.ASSERTED, Confidence.SPECULATIVE):
            self.assertEqual(
                admissible_dispositions(c, NullVerdict.SURVIVES), {Disposition.OPEN_QUESTION}
            )

    def test_defeated_is_a_false_positive_regardless_of_confidence(self):
        for c in Confidence:
            self.assertEqual(
                admissible_dispositions(c, NullVerdict.DEFEATED), {Disposition.FALSE_POSITIVE}
            )

    def test_underdetermined_cannot_carry_standing(self):
        self.assertEqual(
            admissible_dispositions(Confidence.DEMONSTRATED, NullVerdict.UNDERDETERMINED),
            {Disposition.OPEN_QUESTION},
        )


class TestVerdictGate(unittest.TestCase):
    def test_settled_precedence_forecloses_everything(self):
        for p in (Precedence.LIKELY_SETTLED, Precedence.LIKELY_UNIDENTIFIABLE):
            self.assertEqual(admissible_verdicts([], p), {Verdict.POSSIBLY_VACUOUS})

    def test_contested_identifiability_cannot_reach_showable(self):
        v = admissible_verdicts([Disposition.MONITORABLE], Precedence.OPEN_BUT_CONTESTED)
        self.assertNotIn(Verdict.SHOWABLE, v)
        self.assertNotIn(Verdict.SHOWABLE_WITH_REPAIRS, v)

    def test_clean_ledger_is_showable(self):
        self.assertEqual(
            admissible_verdicts(
                [Disposition.MONITORABLE, Disposition.OPEN_QUESTION], Precedence.OPEN_AND_IDENTIFIABLE
            ),
            {Verdict.SHOWABLE},
        )

    def test_repairable_forces_named_repairs(self):
        self.assertEqual(
            admissible_verdicts([Disposition.REPAIRABLE], Precedence.OPEN_AND_IDENTIFIABLE),
            {Verdict.SHOWABLE_WITH_REPAIRS},
        )

    def test_blocking_removes_plain_showable(self):
        v = admissible_verdicts([Disposition.BLOCKING], Precedence.OPEN_AND_IDENTIFIABLE)
        self.assertNotIn(Verdict.SHOWABLE, v)

    def test_swiss_cheese_composite_does_NOT_block(self):
        """composite_found is severed from the verdict: the negative control showed the
        Swiss-cheese pass fires on 100% of incoherent input, so it must not manufacture
        standing. A composite with no BLOCKING disposition stays Showable."""
        clean = admissible_verdicts([Disposition.MONITORABLE], Precedence.OPEN_AND_IDENTIFIABLE)
        composed = admissible_verdicts(
            [Disposition.MONITORABLE], Precedence.OPEN_AND_IDENTIFIABLE, composite_found=True
        )
        self.assertEqual(clean, {Verdict.SHOWABLE})
        self.assertEqual(composed, clean)  # composite_found makes no difference now


class TestValidateAdjudication(unittest.TestCase):
    def base(self, **kw):
        args = dict(
            live=[{"objection_id": "P1-1", "disposition": "MONITORABLE"}],
            confidences={"P1-1": "Grounded"},
            null_verdicts={"P1-1": "SURVIVES"},
            verdict="Showable",
            precedence="OPEN-AND-IDENTIFIABLE",
        )
        args.update(kw)
        return validate_adjudication(**args)

    def test_conforming_adjudication_passes(self):
        self.assertEqual(self.base(), [])

    def test_promoting_an_asserted_worry_to_blocking_is_caught(self):
        """The failure that looks most like diligence."""
        errs = self.base(
            live=[{"objection_id": "P1-1", "disposition": "BLOCKING"}],
            confidences={"P1-1": "Asserted"},
            verdict="Underspecified-blocking",
        )
        self.assertTrue(any("not admissible" in e for e in errs))

    def test_verdict_outside_the_gate_is_caught(self):
        errs = self.base(verdict="Showable", precedence="LIKELY-SETTLED")
        self.assertTrue(any("verdict Showable is not admissible" in e for e in errs))

    def test_invented_objection_is_caught(self):
        errs = self.base(live=[{"objection_id": "GHOST-9", "disposition": "MONITORABLE"}])
        self.assertTrue(any("GHOST-9" in e for e in errs))

    def test_surviving_objection_silently_dropped_is_caught(self):
        errs = self.base(live=[])
        self.assertTrue(any("missing from the live ledger" in e for e in errs))

    def test_defeated_objection_need_not_be_live(self):
        errs = self.base(live=[], null_verdicts={"P1-1": "DEFEATED"})
        self.assertEqual([e for e in errs if "missing from the live ledger" in e], [])

    def test_prereg_fix_tied_to_asserted_objection_is_caught(self):
        errs = self.base(
            live=[{"objection_id": "P1-1", "disposition": "OPEN-QUESTION"}],
            confidences={"P1-1": "Asserted"},
            prereg_fixes=[{"objection_id": "P1-1", "fix": "define the estimand"}],
        )
        self.assertTrue(any("must tie to a Demonstrated or Grounded" in e for e in errs))

    def test_unknown_enum_values_do_not_crash(self):
        errs = self.base(live=[{"objection_id": "P1-1", "disposition": "VIBES"}])
        self.assertTrue(any("unknown disposition" in e for e in errs))


if __name__ == "__main__":
    unittest.main()


class TestMalformedUpstreamDoesNotCrash(unittest.TestCase):
    """adjudicate-1 (P1, adversarial review): Confidence()/NullVerdict() were unwrapped
    where Disposition/Precedence/Verdict were guarded, so a malformed upstream confidence
    string aborted the whole analysis run instead of being flagged on one line."""

    def test_unratable_confidence_is_flagged_not_raised(self):
        errs = validate_adjudication(
            live=[{"objection_id": "P1-1", "disposition": "MONITORABLE"}],
            confidences={"P1-1": "None"},          # missing key stringifies to "None"
            null_verdicts={"P1-1": "SURVIVES"},
            verdict="Showable", precedence="OPEN-AND-IDENTIFIABLE")
        self.assertTrue(any("unratable" in e for e in errs))

    def test_unratable_null_verdict_is_flagged_not_raised(self):
        errs = validate_adjudication(
            live=[{"objection_id": "P1-1", "disposition": "MONITORABLE"}],
            confidences={"P1-1": "Grounded"},
            null_verdicts={"P1-1": "bogus"},
            verdict="Showable", precedence="OPEN-AND-IDENTIFIABLE")
        self.assertTrue(any("unratable" in e for e in errs))

    def test_prereg_fix_with_unratable_confidence_is_flagged_not_raised(self):
        errs = validate_adjudication(
            live=[{"objection_id": "P1-1", "disposition": "OPEN-QUESTION"}],
            confidences={"P1-1": "None"}, null_verdicts={"P1-1": "SURVIVES"},
            verdict="Showable", precedence="OPEN-AND-IDENTIFIABLE",
            prereg_fixes=[{"objection_id": "P1-1", "fix": "x"}])
        self.assertTrue(any("unratable" in e for e in errs))
