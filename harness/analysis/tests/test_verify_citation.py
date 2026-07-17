import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from panel_analysis import verify_citation as vc


class FakeResolver:
    """No network. The point of the Resolver protocol is that this exists."""

    def __init__(self, heads=None, texts=None):
        self.heads = heads or {}
        self.texts = texts or {}
        self.head_calls: list[str] = []

    def head(self, url):
        self.head_calls.append(url)
        return self.heads.get(url, (None, None))

    def get_text(self, url):
        return self.texts.get(url)


class TestNormalize(unittest.TestCase):
    def test_unicode_dashes_fold_to_ascii(self):
        """Without this, '20–40%' and '20-40%' are different strings and a correct
        figure is reported as a fabrication."""
        self.assertEqual(vc.normalize_text("20–40%"), vc.normalize_text("20-40%"))
        self.assertEqual(vc.normalize_text("20—40%"), "20-40%")
        self.assertEqual(vc.normalize_text("5−10 %"), "5-10%")

    def test_whitespace_and_case(self):
        self.assertEqual(vc.normalize_text("  N  =  4\n\n"), "n=4")

    def test_strip_markup(self):
        self.assertEqual(vc.strip_markup("<jats:p>Hello <b>world</b></jats:p>"), "Hello world")


class TestExtractors(unittest.TestCase):
    def test_doi(self):
        self.assertEqual(
            vc.extract_dois("see doi:10.1037/0033-2909.132.3.354 for details"),
            ["10.1037/0033-2909.132.3.354"],
        )

    def test_doi_trailing_punctuation_is_not_part_of_the_doi(self):
        self.assertEqual(vc.extract_dois("(10.1234/abc.def)."), ["10.1234/abc.def"])

    def test_urls(self):
        self.assertEqual(
            vc.extract_urls("see https://example.com/a?b=1 and http://x.org/y."),
            ["https://example.com/a?b=1", "http://x.org/y"],
        )

    def test_figures_range_is_one_figure_not_two(self):
        self.assertIn("20-40%", vc.extract_figures("retention of 20–40% at one week"))
        self.assertNotIn("40%", vc.extract_figures("retention of 20–40% at one week"))

    def test_figures_various(self):
        figs = vc.extract_figures("N = 4 studies, d = 0.51, I² = 92%, p < .001, 1-week delay")
        self.assertIn("n=4", figs)
        self.assertIn("d=0.51", figs)
        self.assertIn("i2=92%", figs)
        self.assertIn("p<.001", figs)
        self.assertIn("1-week", figs)

    def test_no_figures_in_vague_prose(self):
        self.assertEqual(vc.extract_figures("most studies broadly agree"), [])

    def test_figures_deduplicated(self):
        self.assertEqual(vc.extract_figures("52% and 52% again"), ["52%"])


class TestCheckSource(unittest.TestCase):
    def test_doi_is_resolved_through_doi_org(self):
        r = FakeResolver(heads={"https://doi.org/10.1037/x": (200, "https://doi.org/10.1037/x")})
        c = vc.check_source("10.1037/x", r)
        self.assertTrue(c.resolved)
        self.assertEqual(r.head_calls, ["https://doi.org/10.1037/x"])

    def test_dead_link(self):
        r = FakeResolver(heads={"https://example.com/gone": (404, None)})
        c = vc.check_source("https://example.com/gone", r)
        self.assertFalse(c.resolved)
        self.assertIn("404", c.note)

    def test_unreachable(self):
        c = vc.check_source("https://example.com/x", FakeResolver())
        self.assertFalse(c.resolved)
        self.assertEqual(c.note, "unreachable")

    def test_redirect_is_recorded_but_still_resolves(self):
        r = FakeResolver(heads={"https://a.test/x": (200, "https://b.test/y")})
        c = vc.check_source("https://a.test/x", r)
        self.assertTrue(c.resolved)
        self.assertIn("redirected", c.note)

    def test_garbage_reference(self):
        c = vc.check_source("Smith et al., personal communication", FakeResolver())
        self.assertFalse(c.resolved)
        self.assertEqual(c.note, "not a URL or DOI")


class TestCrossref(unittest.TestCase):
    def test_parses_title_and_abstract(self):
        body = '{"message": {"title": ["Spacing Effects"], "abstract": "<jats:p>Retention of 20-40%</jats:p>"}}'
        r = FakeResolver(texts={"https://api.crossref.org/works/10.1/x": body})
        title, abstract = vc.fetch_crossref_abstract("10.1/x", r)
        self.assertEqual(title, "Spacing Effects")
        self.assertEqual(abstract, "Retention of 20-40%")

    def test_missing_abstract_is_none_not_a_crash(self):
        r = FakeResolver(texts={"https://api.crossref.org/works/10.1/x": '{"message": {"title": ["T"]}}'})
        title, abstract = vc.fetch_crossref_abstract("10.1/x", r)
        self.assertEqual(title, "T")
        self.assertIsNone(abstract)

    def test_malformed_json(self):
        r = FakeResolver(texts={"https://api.crossref.org/works/10.1/x": "not json"})
        self.assertEqual(vc.fetch_crossref_abstract("10.1/x", r), (None, None))

    def test_unreachable_api(self):
        self.assertEqual(vc.fetch_crossref_abstract("10.1/x", FakeResolver()), (None, None))


class TestC1Regression(unittest.TestCase):
    """The episode this module exists for.

    A blind Sonnet challenger flagged the "20-40% at 1-week -> 5-10% at 1-year"
    ridgeline figure as a numeric error. It is not an error; the Cepeda 2008 abstract
    states it verbatim. The revision guard verified against the primary source and
    rejected the change. These tests assert the mechanical check reaches the same
    verdict without anyone's opinion -- and that it would have caught a real error too.
    """

    # Paraphrased in the abstract's shape, with the figures verbatim and the
    # typographer's en-dashes intact, which is exactly the condition that breaks a
    # naive string match.
    ABSTRACT = (
        "Retention was measured at multiple delays. Recall was approximately 20–40% "
        "at a 1-week retention interval, declining to roughly 5–10% at a 1-year "
        "retention interval across N = 4 studies."
    )

    def test_the_correct_figure_is_upheld(self):
        check = vc.check_claim_figures(
            "Retention falls from 20-40% at 1-week to 5-10% at 1-year.", self.ABSTRACT
        )
        self.assertEqual(check.verdict, "figures-match")
        self.assertEqual(check.missing, [])
        self.assertIn("20-40%", check.found)
        self.assertIn("5-10%", check.found)

    def test_a_genuinely_wrong_figure_is_caught(self):
        check = vc.check_claim_figures(
            "Retention falls from 60-80% at 1-week to 5-10% at 1-year.", self.ABSTRACT
        )
        self.assertEqual(check.verdict, "figures-partial")
        self.assertIn("60-80%", check.missing)
        self.assertIn("5-10%", check.found)

    def test_wholly_fabricated_figures(self):
        check = vc.check_claim_figures("The effect was d = 0.99 with p < .0001.", self.ABSTRACT)
        self.assertEqual(check.verdict, "figures-absent")

    def test_no_source_text_is_not_a_pass(self):
        """An unfetchable source must never read as verification."""
        check = vc.check_claim_figures("Retention falls 20-40%.", None)
        self.assertEqual(check.verdict, "no-source-text")
        self.assertFalse(check.source_available)

    def test_unfalsifiable_claim_is_marked_as_such(self):
        check = vc.check_claim_figures("Spacing generally helps retention.", self.ABSTRACT)
        self.assertEqual(check.verdict, "no-figures-to-check")

    def test_presence_is_not_meaning(self):
        """The Cengiz class: figure real, source real, claim still wrong.

        The abstract's N = 4 is present, so the check passes -- while the claim
        attributes it to something the source never said. No string match reaches
        this, and the docstring says so; the test pins the limitation so nobody later
        reads a green check as endorsement.
        """
        check = vc.check_claim_figures(
            "N = 4 studies found spacing HARMS retention.", self.ABSTRACT
        )
        self.assertEqual(check.verdict, "figures-match")


class TestAuditPrecedence(unittest.TestCase):
    def test_audits_every_unique_source(self):
        parsed = {
            "claims": [
                {"claim": "a", "sources": [{"url_or_doi": "https://a.test/1"}, {"url_or_doi": "https://a.test/2"}]},
                {"claim": "b", "sources": [{"url_or_doi": "https://a.test/1"}]},
            ]
        }
        r = FakeResolver(heads={"https://a.test/1": (200, None), "https://a.test/2": (404, None)})
        checks = vc.audit_precedence_sources(parsed, r)
        self.assertEqual(len(checks), 2, "duplicate source must be audited once")
        self.assertTrue(checks[0].resolved)
        self.assertFalse(checks[1].resolved)

    def test_empty_conspectus(self):
        self.assertEqual(vc.audit_precedence_sources({"claims": []}, FakeResolver()), [])

    def test_missing_keys_do_not_crash(self):
        self.assertEqual(vc.audit_precedence_sources({}, FakeResolver()), [])


if __name__ == "__main__":
    unittest.main()


class TestFigureBoundaryRegression(unittest.TestCase):
    """verify_citation-1 (P0, adversarial review): a substring match certified a wrong
    number as present because it is a digit-substring of the real one."""

    def test_substring_number_is_not_a_match(self):
        for claim, source in [("prevalence 2%", "prevalence of 12%"),
                              ("d = 0.3", "effect d=0.32 reported"),
                              ("n=12 patients", "cohort n=1240 patients")]:
            c = vc.check_claim_figures(claim, source)
            self.assertEqual(c.verdict, "figures-absent", f"{claim!r} vs {source!r}")

    def test_the_C1_regression_still_passes(self):
        abstract = "Recall was 20–40% at a 1-week interval, 5–10% at 1-year, across N = 4 studies."
        c = vc.check_claim_figures("20-40% at 1-week to 5-10% at 1-year", abstract)
        self.assertEqual(c.verdict, "figures-match")
