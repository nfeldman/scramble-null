import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "tools"))

from make_deleaded import SRC, OUT, parse_seats  # noqa: E402

PANELISTS = ["P1", "P2", "P3", "P4", "P5", "P6"]
#: The tell-tale of a lead: a pointer into the target document's section numbering.
SECTION_REF = re.compile(r"§\s*\d+")


class TestGeneratedFileIsCurrent(unittest.TestCase):
    def test_committed_file_matches_the_generator(self):
        """The frozen artifact and the transformation must not disagree.

        This is the whole reason the de-leaded arm is generated rather than hand-copied:
        two 600-line documents drift the first time someone edits one of them, and a
        drifted arm silently turns "leads on vs off" into "leads on vs off plus whatever
        else changed".
        """
        before = OUT.read_text()
        subprocess.run(
            [sys.executable, str(ROOT / "harness" / "tools" / "make_deleaded.py")],
            check=True,
            capture_output=True,
        )
        self.assertEqual(
            before,
            OUT.read_text(),
            "the committed de-leaded panel is stale — run harness/tools/make_deleaded.py",
        )


class TestArmsDifferOnlyInLeads(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.leaded = parse_seats(SRC.read_text())
        cls.deleaded = parse_seats(OUT.read_text())

    def test_same_seats(self):
        self.assertEqual(set(self.leaded), set(self.deleaded))
        self.assertEqual(len(self.deleaded), 9)

    def test_role_and_discipline_paragraphs_are_byte_identical(self):
        """The invariant that makes the contrast clean.

        If the role or the discipline differ between arms, the comparison is not
        measuring the leads.
        """
        for seat in PANELISTS:
            led = re.split(r"\n\s*\n", self.leaded[seat])
            deled = re.split(r"\n\s*\n", self.deleaded[seat])
            self.assertEqual(led[0], deled[0], f"{seat}: role paragraph differs")
            self.assertEqual(led[1], deled[1], f"{seat}: discipline paragraph differs")

    def test_null_arguer_is_untouched(self):
        """It carries no leads, so it must be identical, not merely similar."""
        self.assertEqual(self.leaded["null-arguer"], self.deleaded["null-arguer"])

    def test_panelists_are_three_paragraphs(self):
        for seat in PANELISTS:
            self.assertEqual(len(re.split(r"\n\s*\n", self.deleaded[seat])), 3, seat)


class TestNoLeadsSurvive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deleaded = parse_seats(OUT.read_text())

    def test_no_lead_preamble(self):
        for seat, text in self.deleaded.items():
            self.assertNotIn("built to bite on", text, seat)
            self.assertNotIn("should reach at least this", text, seat)
            self.assertNotIn("Treat these as leads", text, seat)

    def test_no_section_pointers_anywhere(self):
        """No seat may be told which section of the target to attack.

        This is the check that would catch a lead hiding in prose rather than in the
        two paragraphs the generator strips.
        """
        for seat, text in self.deleaded.items():
            found = SECTION_REF.findall(text)
            self.assertEqual(found, [], f"{seat} still points at {found}")

    def test_adjudicator_is_not_handed_its_composite(self):
        """The easiest lead to miss, and the one that matters most.

        A Swiss-cheese pass told which four holes to align will align them in scrambled
        objections too, which would make the swiss-cheese-null control meaningless.
        """
        adj = self.deleaded["adjudicator"]
        self.assertNotIn("Specifically test whether", adj)
        self.assertNotIn("functional unblinding that correlates with stratum", adj)
        self.assertNotIn("differential dropout in the PTSD arm", adj)
        self.assertIn("no candidate path", adj)
        # The gate itself must survive de-leading.
        self.assertIn("Demonstrated", adj)
        self.assertIn("Blocking", adj)

    def test_precedence_is_not_handed_candidate_confounds(self):
        prec = self.deleaded["precedence"]
        self.assertNotIn("differential blinding leakage", prec)
        self.assertNotIn("AISRS/PTSD construct overlap", prec)
        # The chartered question must survive: it still has to ask about precedence.
        self.assertIn("PRECEDENCE", prec)
        self.assertIn("ANSWERABILITY", prec)

    def test_target_specific_instruments_are_gone_from_the_closer(self):
        """The leaded closers name AISRS, CAPS-5/ITQ, sleep architecture while claiming to
        be grounding instructions. That is a lead wearing a grounding instruction, and it
        is what the standard closer replaces."""
        for seat in PANELISTS:
            closer = re.split(r"\n\s*\n", self.deleaded[seat])[2]
            for tell in ("AISRS", "CAPS-5", "ITQ", "DIVA-5", "WFIRS", "0.50-SD", "§"):
                self.assertNotIn(tell, closer, f"{seat}'s closer still names {tell}")

    def test_role_paragraphs_still_name_instruments_and_that_is_deliberate(self):
        """De-leading is narrower than the name suggests, and this test pins how narrow.

        P2's role says "You use CAPS-5 and the ITQ in your own work"; P3's names DIVA-5,
        AISRS, WFIRS. Those are competence markers — a trauma psychiatrist who has never
        heard of CAPS-5 is not the reviewer the construction rule calls for — but they
        also carry information about what to look at. So they are residual leads.

        They stay for a reason that outranks removing them: the role paragraph is
        byte-identical across arms. Strip instruments from one arm and the arms differ in
        role AND in leads, and the contrast stops measuring the leads. A shared residual
        biases both arms equally and cancels in the comparison; an unshared one does not.

        What this arm removes is the DOCUMENT-ANCHORED lead — "attack §7's power logic" —
        not the persona's priors. Nobody should read a de-leaded run as a panel with no
        expectations.
        """
        self.assertIn("CAPS-5", self.deleaded["P2"], "P2's role marker was stripped")
        self.assertIn("AISRS", self.deleaded["P3"], "P3's role marker was stripped")
        for seat in ("P2", "P3"):
            role = re.split(r"\n\s*\n", self.deleaded[seat])[0]
            self.assertNotIn("§", role, f"{seat}'s role paragraph points at a section")


class TestNoVendorLockIn(unittest.TestCase):
    def test_consensus_is_gone_from_both_arms(self):
        """A tool name in a frozen prompt hardcodes one vendor's coverage.

        The prompts should name the capability and the question; sources.md names the
        sources, and can be revised without touching a frozen artifact.
        """
        for f in (SRC, OUT):
            self.assertNotIn("Consensus", f.read_text(), f"{f.name} still names a vendor")

    def test_both_arms_point_at_the_source_ladder(self):
        for f in (SRC, OUT):
            self.assertIn("references/sources.md", f.read_text(), f.name)

    def test_source_ladder_exists(self):
        self.assertTrue((ROOT / "references" / "sources.md").is_file())


if __name__ == "__main__":
    unittest.main()
