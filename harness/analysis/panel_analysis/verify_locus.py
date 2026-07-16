"""Mechanical chain-of-custody checking.

The panel's rule is that every objection points to a specific locus in the study
document, quoted or referenced, and that an objection with no locus is inadmissible.
As written, compliance is self-reported: the seat says it is quoting §7 and nobody
checks.

This module checks. It is the cheapest verification in the harness and it replaces an
agent's self-report with a string match — which is the whole lesson of the C1 episode,
where a challenger's confident numeric correction was settled by matching text against
the primary source rather than by asking anyone's opinion.

An objection whose quote does not appear in the document is not necessarily wrong. It
is unanchored, which under the panel's own rule routes it to
concerns-I-could-not-anchor rather than into the ledger where it could acquire
standing.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass

QUOTE_RE = re.compile(r'["“]([^"”]{12,400})["”]')
SECTION_RE = re.compile(r"§\s*(\d+)")
WS_RE = re.compile(r"\s+")

#: Below this, a claimed quote is treated as not present in the document. Set at the
#: level where reflowed whitespace and an elided clause still match but a paraphrase
#: does not.
MATCH_THRESHOLD = 0.86


def _norm(s: str) -> str:
    return WS_RE.sub(" ", s).strip().lower()


@dataclass
class LocusCheck:
    objection_id: str
    locus: str
    section: str | None
    section_exists: bool | None
    quotes_checked: int
    quotes_matched: int
    best_ratio: float
    anchored: bool
    notes: list[str]


def document_sections(doc: str) -> set[str]:
    """Section numbers the study document actually defines."""
    out: set[str] = set()
    for m in re.finditer(r"^#{1,6}\s*§?\s*(\d+)[.\s]", doc, re.MULTILINE):
        out.add(m.group(1))
    for m in re.finditer(r"^§\s*(\d+)", doc, re.MULTILINE):
        out.add(m.group(1))
    return out


def best_match_ratio(needle: str, haystack_lines: list[str]) -> float:
    """Best similarity of `needle` against any line or adjacent line pair."""
    n = _norm(needle)
    if not n:
        return 0.0
    best = 0.0
    for i, line in enumerate(haystack_lines):
        for candidate in (line, " ".join(haystack_lines[i : i + 2]), " ".join(haystack_lines[i : i + 3])):
            r = difflib.SequenceMatcher(None, n, _norm(candidate)).ratio()
            if r > best:
                best = r
                if best >= 0.999:
                    return best
    return best


def check_objection(objection: dict, doc: str, sections: set[str] | None = None) -> LocusCheck:
    sections = document_sections(doc) if sections is None else sections
    doc_norm = _norm(doc)
    lines = [l for l in doc.splitlines() if l.strip()]

    locus = str(objection.get("locus", ""))
    notes: list[str] = []

    m = SECTION_RE.search(locus)
    section = m.group(1) if m else None
    section_exists: bool | None = None
    if section is not None:
        section_exists = section in sections
        if not section_exists:
            notes.append(f"cites §{section}, which the document does not define")

    # Quotes may live in the locus or in the steelman, which is where a seat most
    # often reproduces the sentence it is steelmanning.
    candidates = QUOTE_RE.findall(locus) + QUOTE_RE.findall(str(objection.get("steelman", "")))
    matched = 0
    best = 0.0
    for q in candidates:
        if _norm(q) in doc_norm:
            matched += 1
            best = 1.0
            continue
        r = best_match_ratio(q, lines)
        best = max(best, r)
        if r >= MATCH_THRESHOLD:
            matched += 1
        else:
            notes.append(f"quoted text not found in document (best ratio {r:.2f}): {q[:70]!r}")

    # A quote is stronger evidence of anchoring than a section number, so when both
    # are present the quote decides: citing §7 correctly while quoting a sentence that
    # is not in §7 is exactly the failure worth catching.
    if candidates:
        anchored = matched == len(candidates)
    elif section is not None:
        anchored = section_exists is True
    else:
        notes.append("no section reference and no quoted text — nothing to verify against")
        anchored = False

    return LocusCheck(
        objection_id=str(objection.get("id", "?")),
        locus=locus,
        section=section,
        section_exists=section_exists,
        quotes_checked=len(candidates),
        quotes_matched=matched,
        best_ratio=best,
        anchored=anchored,
        notes=notes,
    )


def check_all(objections: list[dict], doc: str) -> list[LocusCheck]:
    sections = document_sections(doc)
    return [check_objection(o, doc, sections) for o in objections]
