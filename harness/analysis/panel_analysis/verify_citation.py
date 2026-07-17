"""Mechanical citation checking: does the pointer resolve, and does the figure exist?

This is the module the C1 episode argues for. A blind challenger flagged the
"20-40% at 1-week -> 5-10% at 1-year" ridgeline figure as a numeric error. It was not
an error: the Cepeda 2008 abstract states it verbatim. What settled it was not a
better argument or a more careful reviewer -- it was matching text against the primary
source. The guard that verified before applying rejected the change; the ungated
pipeline let a different overclaim through.

So: two checks, both mechanical, neither asking anyone's opinion.

  1. Does the pointer resolve? Fabricated and dead citations are the best-quantified
     failure of LLM research systems, and a conspectus whose pointers do not resolve
     fails its own traceability test.
  2. Does the figure the claim asserts actually appear in the source? This is the
     check that decides a numeric dispute without a second opinion.

The resolver is injectable so the logic is testable offline. Network access lives
behind `UrllibResolver`/`CrossrefResolver` and nowhere else -- everything above them is
a pure function over strings.

Standard library only.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Protocol

DOI_RE = re.compile(r"\b(10\.\d{4,9}/[-._;()/:a-zA-Z0-9]+)")
URL_RE = re.compile(r"https?://[^\s<>\"'\)\]]+")

#: Longest-first. "20%-40%" must match before "40%", or a range decomposes into two
#: unrelated percentages and a verbatim range match is reported as two partial ones.
FIGURE_PATTERNS = [
    r"\d+(?:\.\d+)?\s*%\s*-\s*\d+(?:\.\d+)?\s*%",
    r"\d+(?:\.\d+)?\s*-\s*\d+(?:\.\d+)?\s*%",
    r"\bi2\s*=\s*\d+(?:\.\d+)?\s*%?",
    r"\b\d+(?:\.\d+)?\s*-\s*(?:week|day|year|month|hour)s?",
    r"\b\d+(?:\.\d+)?\s*%",
    r"\bn\s*=\s*\d+",
    r"\b[dr]\s*=\s*-?\d*\.\d+",
    r"\bp\s*[<>=]\s*\d*\.\d+",
    r"\b\d+(?:\.\d+)?\s*(?:week|day|year|month|hour)s?\b",
]
FIGURE_RE = re.compile("|".join(f"(?:{p})" for p in FIGURE_PATTERNS), re.IGNORECASE)

_FOLD = dict.fromkeys(map(ord, "‐‑‒–—―−"), "-")
#: Heterogeneity is written I² about as often as I2, and a superscript that survives
#: normalization makes the two unmatchable.
_FOLD.update({ord("¹"): "1", ord("²"): "2", ord("³"): "3"})
_WS_RE = re.compile(r"\s+")
_TAG_RE = re.compile(r"<[^>]+>")


def normalize_text(s: str) -> str:
    """Fold the differences that make a verbatim match fail for no reason.

    Unicode dashes and superscripts to ASCII, whitespace collapsed, spaces around
    dashes and comparison operators removed, lowercased. Without the dash fold,
    "20–40%" in an abstract and "20-40%" in a claim are different strings, and the
    check reports a fabrication where there is only a typographer.

    Everything folded here is presentational. Nothing that could change a figure's
    meaning is touched -- the point is to make a true match findable, never to make a
    false one possible.
    """
    s = s.translate(_FOLD).lower()
    s = _WS_RE.sub(" ", s)
    s = re.sub(r"\s*-\s*", "-", s)
    s = re.sub(r"\s*([<>=])\s*", r"\1", s)
    s = re.sub(r"\s*%", "%", s)
    return s.strip()


def strip_markup(s: str) -> str:
    """Crossref abstracts arrive as JATS XML."""
    return _WS_RE.sub(" ", _TAG_RE.sub(" ", s)).strip()


def extract_dois(text: str) -> list[str]:
    out: list[str] = []
    for m in DOI_RE.finditer(text):
        d = m.group(1).rstrip(".,;)")
        if d not in out:
            out.append(d)
    return out


def extract_urls(text: str) -> list[str]:
    out: list[str] = []
    for m in URL_RE.finditer(text):
        u = m.group(0).rstrip(".,;")
        if u not in out:
            out.append(u)
    return out


def extract_figures(text: str) -> list[str]:
    """Pull the checkable numeric assertions out of a claim.

    Deliberately narrow. A figure is worth checking only if it is specific enough that
    its presence or absence in the source is unambiguous -- "most studies" is not
    checkable, "20-40%" is.
    """
    norm = normalize_text(text)
    out: list[str] = []
    for m in FIGURE_RE.finditer(norm):
        f = m.group(0).strip()
        if f not in out:
            out.append(f)
    return out


# --- resolution --------------------------------------------------------------


class Resolver(Protocol):
    def head(self, url: str) -> tuple[int | None, str | None]: ...
    def get_text(self, url: str) -> str | None: ...


@dataclass
class SourceCheck:
    url_or_doi: str
    resolved: bool
    status: int | None = None
    final_url: str | None = None
    note: str = ""

    def __str__(self) -> str:
        state = "OK  " if self.resolved else "DEAD"
        return f"{state} {self.url_or_doi} {self.note}".rstrip()


class UrllibResolver:
    """Real network access. Cached, because a fan-out cites the same source k times."""

    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout
        self._head_cache: dict[str, tuple[int | None, str | None]] = {}
        self._text_cache: dict[str, str | None] = {}

    def _request(self, url: str, method: str) -> urllib.request.Request:
        return urllib.request.Request(
            url,
            method=method,
            headers={"User-Agent": "panel-harness/0.1 (citation audit)", "Accept": "*/*"},
        )

    def head(self, url: str) -> tuple[int | None, str | None]:
        if url in self._head_cache:
            return self._head_cache[url]
        result: tuple[int | None, str | None]
        try:
            with urllib.request.urlopen(self._request(url, "HEAD"), timeout=self.timeout) as r:
                result = (r.status, r.url)
        except urllib.error.HTTPError as e:
            # Many publishers reject HEAD but serve GET. A 405 is not a dead link.
            result = (e.code, None) if e.code != 405 else self._head_via_get(url)
        except Exception as e:  # noqa: BLE001 - network failure of any shape is "unresolved"
            result = (None, None)
            self._head_cache[url] = result
            return result
        self._head_cache[url] = result
        return result

    def _head_via_get(self, url: str) -> tuple[int | None, str | None]:
        try:
            with urllib.request.urlopen(self._request(url, "GET"), timeout=self.timeout) as r:
                return (r.status, r.url)
        except urllib.error.HTTPError as e:
            return (e.code, None)
        except Exception:  # noqa: BLE001
            return (None, None)

    def get_text(self, url: str) -> str | None:
        if url in self._text_cache:
            return self._text_cache[url]
        try:
            with urllib.request.urlopen(self._request(url, "GET"), timeout=self.timeout) as r:
                text = r.read().decode("utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            text = None
        self._text_cache[url] = text
        return text


def check_source(url_or_doi: str, resolver: Resolver) -> SourceCheck:
    """Does this pointer resolve?"""
    raw = url_or_doi.strip()
    dois = extract_dois(raw)
    url = f"https://doi.org/{dois[0]}" if dois else raw
    if not url.startswith("http"):
        return SourceCheck(url_or_doi, resolved=False, note="not a URL or DOI")

    status, final = resolver.head(url)
    if status is None:
        return SourceCheck(url_or_doi, resolved=False, note="unreachable")
    if 200 <= status < 300:
        note = ""
        if final and final.rstrip("/") != url.rstrip("/"):
            note = f"redirected -> {final}"
        return SourceCheck(url_or_doi, resolved=True, status=status, final_url=final, note=note)
    return SourceCheck(url_or_doi, resolved=False, status=status, note=f"HTTP {status}")


def fetch_crossref_abstract(doi: str, resolver: Resolver) -> tuple[str | None, str | None]:
    """(title, abstract) from the Crossref REST API. Either may be None."""
    body = resolver.get_text(f"https://api.crossref.org/works/{doi}")
    if not body:
        return (None, None)
    try:
        msg = json.loads(body).get("message", {})
    except json.JSONDecodeError:
        return (None, None)
    titles = msg.get("title") or []
    title = titles[0] if titles else None
    abstract = msg.get("abstract")
    return (title, strip_markup(abstract) if abstract else None)


# --- the C1 check ------------------------------------------------------------


@dataclass
class FigureCheck:
    claim: str
    source: str
    figures: list[str] = field(default_factory=list)
    found: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    source_available: bool = True

    @property
    def verdict(self) -> str:
        if not self.source_available:
            return "no-source-text"
        if not self.figures:
            return "no-figures-to-check"
        if not self.missing:
            return "figures-match"
        if not self.found:
            return "figures-absent"
        return "figures-partial"

    def __str__(self) -> str:
        return f"{self.verdict}: {len(self.found)}/{len(self.figures)} figures present in {self.source}"


def check_claim_figures(claim: str, source_text: str | None, source_label: str = "source") -> FigureCheck:
    """Do the claim's numbers appear verbatim in the source?

    This is the whole of the C1 adjudication, mechanized. A challenger asserting that
    a figure is wrong is checked against the text rather than argued with: if the
    figure is present, the challenge is a false positive and goes to the ledger; if it
    is absent, the challenge stands.

    What this does NOT establish, and must not be read as establishing: that the
    figure means what the claim says it means. Presence is necessary, not sufficient.
    A number lifted from the wrong column of the right paper matches here and is still
    wrong -- that is the Cengiz misattribution class, where the citation resolves and
    the figure is real and the source's own results contradict the claim it is cited
    for. No string match reaches that. This check kills fabrications, not misreadings.
    """
    figures = extract_figures(claim)
    if source_text is None:
        return FigureCheck(claim=claim, source=source_label, figures=figures, source_available=False)

    # Match figure-to-figure, not figure-in-text. A raw substring test certifies "2%"
    # as present in a source that only says "12%", because "2%" is a substring of "12%"
    # — so a fabrication whose wrong number is a digit-substring of the real one reads as
    # figures-match, and a valid fabrication challenge is silently filed as a false
    # positive. Extracting the source's figures first gives each number a boundary.
    source_figs = set(extract_figures(source_text))
    found = [f for f in figures if f in source_figs]
    missing = [f for f in figures if f not in source_figs]
    return FigureCheck(
        claim=claim, source=source_label, figures=figures, found=found, missing=missing
    )


def audit_precedence_sources(parsed: dict, resolver: Resolver) -> list[SourceCheck]:
    """Resolve every source row in a precedence conspectus."""
    checks: list[SourceCheck] = []
    seen: set[str] = set()
    for claim in parsed.get("claims", []) or []:
        for src in claim.get("sources", []) or []:
            ref = str(src.get("url_or_doi", "")).strip()
            if ref and ref not in seen:
                seen.add(ref)
                checks.append(check_source(ref, resolver))
    return checks
