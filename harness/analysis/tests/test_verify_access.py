import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from panel_analysis import verify_access as va


def cell(tool_log=None, tools=True, cell_id="precedence::m::r1"):
    return {
        "cell_id": cell_id,
        "tools_offered": ["search_literature", "fetch_article"] if tools else [],
        "tool_log": tool_log or [],
    }


def read(*ids):
    return {"name": "fetch_article", "ok": True, "args": {}, "directly_read_ids": list(ids), "summary": "full text"}


def snippet(*ids):
    return {"name": "search_literature", "ok": True, "args": {"query": "q"}, "snippet_ids": list(ids), "summary": "3 hits"}


def conspectus(*sources, verdict="OPEN-AND-IDENTIFIABLE", searched=("q",)):
    return {
        "verdict": verdict,
        "claims": [{"claim": "c", "confidence": "Corroborated", "sources": list(sources)}],
        "searched": list(searched),
        "could_not_reach": [],
    }


def src(ref, access):
    return {"title": "t", "url_or_doi": ref, "access": access}


class TestNormalize(unittest.TestCase):
    def test_doi_case_and_resolver_prefix_fold(self):
        """Without this, fetching a DOI and citing its resolver URL reads as unverified."""
        forms = [
            "10.4088/JCP.17m11553",
            "10.4088/jcp.17m11553",
            "doi:10.4088/JCP.17M11553",
            "https://doi.org/10.4088/JCP.17m11553",
            "https://dx.doi.org/10.4088/jcp.17m11553",
        ]
        self.assertEqual(len({va.normalize_id(f) for f in forms}), 1)

    def test_pmcid_extracted_from_a_url(self):
        self.assertEqual(
            va.normalize_id("https://pmc.ncbi.nlm.nih.gov/articles/PMC6558969/"), "pmc6558969"
        )
        self.assertEqual(va.normalize_id("PMC6558969"), "pmc6558969")


class TestAccessClaims(unittest.TestCase):
    def test_directly_read_and_actually_fetched(self):
        c = cell([read("PMC13230649", "10.1177/abc")])
        checks = va.check_access_claims(c, conspectus(src("10.1177/abc", "directly-read")))
        self.assertEqual([x.verdict for x in checks], ["ok"])

    def test_the_failure_this_exists_to_catch(self):
        """Claimed directly-read; only ever saw an abstract in a search result."""
        c = cell([snippet("10.1177/abc")])
        checks = va.check_access_claims(c, conspectus(src("10.1177/abc", "directly-read")))
        self.assertEqual(checks[0].verdict, "OVERCLAIMED")
        self.assertIn("never fetched", checks[0].note)

    def test_never_touched_at_all_is_overclaimed(self):
        c = cell([snippet("10.9999/other")])
        checks = va.check_access_claims(c, conspectus(src("10.1177/abc", "directly-read")))
        self.assertEqual(checks[0].verdict, "OVERCLAIMED")

    def test_matching_survives_a_different_spelling_of_the_same_id(self):
        c = cell([read("PMC13230649", "41679734", "10.1177/10870547261416173")])
        checks = va.check_access_claims(
            c, conspectus(src("https://doi.org/10.1177/10870547261416173", "directly-read"))
        )
        self.assertEqual(checks[0].verdict, "ok")

    def test_snippet_claim_is_never_an_overclaim(self):
        c = cell([snippet("10.1177/abc")])
        checks = va.check_access_claims(c, conspectus(src("10.1177/abc", "snippet")))
        self.assertEqual(checks[0].verdict, "ok (snippet)")

    def test_understating_access_is_reported_but_not_a_fault(self):
        c = cell([read("10.1177/abc")])
        checks = va.check_access_claims(c, conspectus(src("10.1177/abc", "snippet")))
        self.assertEqual(checks[0].verdict, "understated")

    def test_missing_access_status_is_malformed(self):
        c = cell([read("10.1177/abc")])
        checks = va.check_access_claims(c, conspectus(src("10.1177/abc", "")))
        self.assertEqual(checks[0].verdict, "malformed")

    def test_no_tools_means_unverifiable_not_ok(self):
        """A cell without tools must never read as having passed the check."""
        c = cell([], tools=False)
        checks = va.check_access_claims(c, conspectus(src("10.1177/abc", "directly-read")))
        self.assertEqual(checks[0].verdict, "unverifiable")


class TestSearchClaims(unittest.TestCase):
    def test_clean(self):
        c = cell([snippet("10.1/a")])
        self.assertEqual(va.check_search_claims(c, conspectus(searched=("methylphenidate PTSD",))), [])

    def test_fabricated_searched_list(self):
        """Claims searches; the log has none."""
        c = cell([read("10.1/a")])
        p = va.check_search_claims(c, conspectus(searched=("a", "b")))
        self.assertTrue(any("fabricated" in x for x in p))

    def test_verdict_resting_on_no_search(self):
        c = cell([])
        p = va.check_search_claims(c, conspectus(verdict="LIKELY-SETTLED", searched=()))
        self.assertTrue(any("rests on no search at all" in x for x in p))

    def test_searched_but_did_not_report_it(self):
        c = cell([snippet("10.1/a")])
        p = va.check_search_claims(c, conspectus(searched=()))
        self.assertTrue(any("reported none in `searched`" in x for x in p))

    def test_no_tools_is_flagged_once(self):
        p = va.check_search_claims(cell([], tools=False), conspectus())
        self.assertEqual(len(p), 1)
        self.assertIn("unverifiable", p[0])


class TestSummary(unittest.TestCase):
    def test_counts_by_tool(self):
        c = cell([snippet("a"), snippet("b"), read("c")])
        s = va.summarize_tool_use(c)
        self.assertIn("search_literature×2", s)
        self.assertIn("fetch_article×1", s)

    def test_reports_failures(self):
        c = cell([{"name": "search_trials", "ok": False, "args": {}, "summary": "failed"}])
        self.assertIn("1 failed", va.summarize_tool_use(c))

    def test_empty(self):
        self.assertEqual(va.summarize_tool_use(cell([])), "no tool calls")


if __name__ == "__main__":
    unittest.main()


class TestNormalizeIdRobustness(unittest.TestCase):
    """tools/verify-1 and -2 (adversarial review): DOI resolver URLs with query strings /
    fragments must fold to the bare DOI, and a DOI suffix 'pmc<n>' must not collide with a
    real PMCID."""

    def test_doi_query_and_fragment_fold_to_bare(self):
        base = va.normalize_id("10.1177/10870547261416173")
        for variant in [
            "https://doi.org/10.1177/10870547261416173?utm_source=x",
            "https://doi.org/10.1177/10870547261416173#sec2",
            "doi:10.1177/10870547261416173.",
        ]:
            self.assertEqual(va.normalize_id(variant), base, variant)

    def test_doi_ending_in_pmc_digits_does_not_become_a_pmcid(self):
        self.assertNotEqual(va.normalize_id("10.1000/pmc12345"), "pmc12345")
        self.assertEqual(va.normalize_id("PMC12345"), "pmc12345")

    def test_honest_directly_read_with_query_string_is_not_overclaimed(self):
        cell = {"cell_id": "precedence::m::r1", "tools_offered": ["fetch_article"],
                "tool_log": [{"name": "fetch_article", "ok": True, "args": {},
                              "directly_read_ids": ["10.1177/10870547261416173"]}]}
        parsed = {"claims": [{"claim": "c", "sources": [
            {"url_or_doi": "https://doi.org/10.1177/10870547261416173?utm_source=x", "access": "directly-read"}]}]}
        checks = va.check_access_claims(cell, parsed)
        self.assertEqual(checks[0].verdict, "ok")
