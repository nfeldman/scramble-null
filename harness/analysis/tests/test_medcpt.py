"""MedCPT integration tests.

Split in two: the plumbing (graceful absence, degradation) runs everywhere; the
behavioural tests (does it actually separate the diagnostic pairs) are skipped unless
torch + the weights are present, so `python -m unittest` stays green on a machine with
no ML stack while still verifying the real model when it is there.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from panel_analysis import canon_medcpt


def _ce_available() -> bool:
    return canon_medcpt.available(cross_encoder=True)


class TestGracefulAbsence(unittest.TestCase):
    def test_available_never_raises(self):
        # Returns a bool whether or not torch is installed; must not throw.
        self.assertIsInstance(canon_medcpt.available(), bool)
        self.assertIsInstance(canon_medcpt.available(cross_encoder=True), bool)


@unittest.skipUnless(_ce_available(), "MedCPT weights / torch not available")
class TestCrossEncoderBehaviour(unittest.TestCase):
    """The claims from the head-to-head, pinned so a model or transformers upgrade that
    silently changes them is caught."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from corpus_objections import corpus, gold_pairs
        from panel_analysis.canon import signature

        cls.sig = staticmethod(signature)
        cls.byid = {o["id"]: o for o in corpus()}
        cls.pairs = gold_pairs()
        # staticmethod, or `cls.sim = fn` binds self as a phantom first argument.
        cls.sim = staticmethod(canon_medcpt.medcpt_ce_similarity)

    def test_similarity_is_bounded(self):
        s = self.sim(self.sig(self.byid["A00"]), self.sig(self.byid["A01"]))
        self.assertGreaterEqual(s, 0.0)
        self.assertLessEqual(s, 1.0)

    def test_symmetric(self):
        a, b = self.sig(self.byid["A00"]), self.sig(self.byid["C07"])
        self.assertAlmostEqual(self.sim(a, b), self.sim(b, a), places=5)

    def test_beats_difflib_on_pair_accuracy(self):
        from panel_analysis import sweep
        from corpus_objections import corpus

        objs = corpus()
        dl = sweep.sweep(objs, [0.4], gold=True)[0]
        ce = sweep.sweep(objs, [0.6], sim_fn=self.sim, gold=True)[0]
        self.assertGreater(ce.pair_accuracy, dl.pair_accuracy)
        # The head-to-head number, within tolerance for model nondeterminism.
        self.assertGreaterEqual(ce.pair_accuracy, 0.80)

    def test_makes_no_false_merges_on_the_corpus(self):
        """Precision 1.0 was the decisive property: every merge it makes is correct, so
        it understates recurrence rather than fabricating it — the safe direction."""
        from panel_analysis import sweep
        from corpus_objections import corpus

        ce = sweep.sweep(corpus(), [0.6], sim_fn=self.sim, gold=True)[0]
        self.assertAlmostEqual(ce.same_precision, 1.0, places=6)

    def test_recognizes_same_mechanism_different_vocab(self):
        # The wins difflib cannot get: paraphrases with near-zero lexical overlap that
        # the cross-encoder scores high. These are the whole point.
        for a, b in [("A00", "A03"), ("C07", "C08"), ("D10", "D11")]:
            s = self.sim(self.sig(self.byid[a]), self.sig(self.byid[b]))
            self.assertGreater(s, 0.6, f"{a} vs {b}")

    def test_misses_the_single_hardest_paraphrase(self):
        # A00 vs A04 — same mechanism, maximally colloquial rewording ("the trial cannot
        # show its numbers add up"). The cross-encoder misses it: this is recall < 1.0
        # made concrete. Pinned so the honest limitation is not quietly lost — the matcher
        # under-counts recurrence on the hardest paraphrases, which is the safe direction.
        s = self.sim(self.sig(self.byid["A00"]), self.sig(self.byid["A04"]))
        self.assertLess(s, 0.5)


if __name__ == "__main__":
    unittest.main()
