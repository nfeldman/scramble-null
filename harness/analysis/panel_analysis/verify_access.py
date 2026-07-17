"""Check what a seat claims to have read against what it actually fetched.

Two of the panel's disciplines were self-reported, and both are now checkable because
the runner records a tool log per cell.

  "Don't out-read your reading. A source you haven't accessed cannot be cited as if you
   had — mark the gap."

  "A 'no prior art found' verdict is only admissible if you say what you searched."

Nothing in the apparatus enforced either. A seat could report access:"directly-read" for
a paper it saw one abstract of, and the conspectus would carry that claim at full
confidence with a resolving DOI attached. `verify_citation` would pass it — the pointer
resolves, the figure may even match — and the overclaim would be invisible.

The tool log closes it. `fetch_article` records every identifier of an article whose full
text it actually returned; `search_literature` records ids as snippets. So a
directly-read claim is now a testable proposition about a cell's own history.

What this cannot do: tell whether the seat *understood* what it read. Access is
necessary, not sufficient, and a seat that fetched a paper and misread it passes here.
That is the same boundary `verify_citation` documents — mechanical checks kill
fabrications, not misreadings.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

DOI_PREFIX = re.compile(r"^\s*(?:doi:|https?://(?:dx\.)?doi\.org/)", re.IGNORECASE)
PMC_RE = re.compile(r"\bPMC\d+\b", re.IGNORECASE)


def normalize_id(raw: str) -> str:
    """Fold an identifier to something two spellings of it will agree on.

    DOIs are case-insensitive and arrive with or without a resolver prefix; PMCIDs get
    embedded in URLs. Without this, a seat that fetched `10.4088/JCP.17m11553` and cited
    `https://doi.org/10.4088/jcp.17m11553` would read as an unverified claim.
    """
    s = DOI_PREFIX.sub("", str(raw)).strip().lower()
    # PMC token extraction, but not for a DOI: a DOI whose suffix is literally "pmc<digits>"
    # (10.1000/pmc12345) must not collide with a real PMCID the cell fetched.
    if not s.startswith("10.") and (m := PMC_RE.search(s)):
        return m.group(0).lower()
    # A DOI cited as a resolver URL can carry a query string or fragment
    # (…/10.x?utm_source=y, …#sec2); without trimming them, an honestly-fetched paper
    # reads as OVERCLAIMED because the cited spelling folds differently from the recorded
    # bare DOI. The PMC path already survives this by extracting a token; give the DOI the
    # same robustness.
    return s.split("#", 1)[0].split("?", 1)[0].rstrip("/.,;)")


def directly_read(cell_raw: dict) -> set[str]:
    out: set[str] = set()
    for e in cell_raw.get("tool_log") or []:
        for i in e.get("directly_read_ids") or []:
            out.add(normalize_id(i))
    return out


def snippet_only(cell_raw: dict) -> set[str]:
    out: set[str] = set()
    for e in cell_raw.get("tool_log") or []:
        for i in e.get("snippet_ids") or []:
            out.add(normalize_id(i))
    return out


def queries(cell_raw: dict) -> list[dict]:
    return [
        {"tool": e.get("name"), "args": e.get("args"), "summary": e.get("summary")}
        for e in cell_raw.get("tool_log") or []
        if e.get("name") in ("search_literature", "search_trials")
    ]


def had_tools(cell_raw: dict) -> bool:
    return bool(cell_raw.get("tools_offered"))


@dataclass
class AccessCheck:
    cell_id: str
    source: str
    claimed: str
    verdict: str
    note: str = ""

    def __str__(self) -> str:
        return f"{self.verdict:<12} {self.source[:52]:<52} claimed={self.claimed}"


def check_access_claims(cell_raw: dict, parsed: dict) -> list[AccessCheck]:
    """Verify every source row's access status in a precedence conspectus.

    Verdicts:
      ok             — claimed directly-read and the full text was fetched
      OVERCLAIMED    — claimed directly-read, never fetched. The exact failure the
                       "don't out-read your reading" rule exists to prevent.
      unverifiable   — the cell had no tools, so nothing can be checked
      ok (snippet)   — claimed snippet; no claim to falsify
      understated    — claimed snippet but did read it. Harmless, and worth seeing:
                       it means the seat is being conservative, not sloppy.
    """
    cell_id = str(cell_raw.get("cell_id", "?"))
    if not had_tools(cell_raw):
        return [
            AccessCheck(cell_id, "(whole cell)", "-", "unverifiable", "no tools were offered to this cell")
        ]

    read = directly_read(cell_raw)
    out: list[AccessCheck] = []
    for claim in parsed.get("claims") or []:
        for src in claim.get("sources") or []:
            ref = str(src.get("url_or_doi", ""))
            claimed = str(src.get("access", ""))
            norm = normalize_id(ref)
            was_read = norm in read
            if claimed == "directly-read":
                out.append(
                    AccessCheck(cell_id, ref, claimed, "ok" if was_read else "OVERCLAIMED",
                                "" if was_read else "never fetched by this cell")
                )
            elif claimed == "snippet":
                out.append(
                    AccessCheck(cell_id, ref, claimed,
                                "understated" if was_read else "ok (snippet)")
                )
            else:
                out.append(AccessCheck(cell_id, ref, claimed or "(none)", "malformed", "no access status"))
    return out


def check_search_claims(cell_raw: dict, parsed: dict) -> list[str]:
    """Check a `searched` list, and the no-prior-art rule, against real queries.

    The rule the panel states is that a null precedence finding is inadmissible without
    a record of what was searched. That was previously a request. Here it is a check:
    a conspectus that claims searches it never ran, or that returns LIKELY-SETTLED /
    reports no prior art without issuing a single query, is not making an admissible
    claim about the literature — it is making one about its own memory.
    """
    problems: list[str] = []
    if not had_tools(cell_raw):
        return ["no tools were offered; every literature claim in this cell is unverifiable"]

    q = queries(cell_raw)
    claimed = parsed.get("searched") or []

    if claimed and not q:
        problems.append(
            f"claims {len(claimed)} searches but the tool log has none — the searched list is fabricated"
        )
    if not q:
        problems.append("no searches were issued; any claim about what the literature contains is ungrounded")

    verdict = str(parsed.get("verdict", ""))
    if verdict in ("LIKELY-SETTLED", "OPEN-AND-IDENTIFIABLE") and not q:
        problems.append(f"verdict {verdict} rests on no search at all")

    if q and not claimed:
        problems.append(
            f"issued {len(q)} searches but reported none in `searched` — the record the rule asks for is missing"
        )
    return problems


def summarize_tool_use(cell_raw: dict) -> str:
    log = cell_raw.get("tool_log") or []
    if not log:
        return "no tool calls"
    by: dict[str, int] = {}
    fails = 0
    for e in log:
        by[str(e.get("name"))] = by.get(str(e.get("name")), 0) + 1
        if not e.get("ok"):
            fails += 1
    parts = ", ".join(f"{k}×{v}" for k, v in sorted(by.items()))
    return f"{len(log)} calls ({parts}){f', {fails} failed' if fails else ''}"
