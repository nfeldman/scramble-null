"""Canonicalization: deciding when two objections are the same objection.

This is the weak link in the whole harness, and it should be labelled as such rather
than hidden behind a number. Every recurrence rate depends on matching objections
across replicates, and a matcher that splits one objection into two halves the
apparent rate of both. The statistics downstream inherit this module's errors and
present them with confidence intervals, which is precisely how a measurement artifact
comes to look like a finding.

The strategy here is deliberately conservative:

  1. Block on (section, territory). Only objections aimed at the same locus and the
     same concern territory are ever compared, so the matcher cannot merge a power
     objection with an ethics objection because both mention the PTSD stratum.
  2. Within a block, greedy-assign on token similarity against a frozen exemplar.
  3. Freeze the canon after the first pass. Later replicates are *assigned* to
     existing canonical ids rather than re-clustered — assignment is far more stable
     than clustering, and re-clustering every time would make the canon a moving
     target that silently rewrites earlier rates.

Two things this does not do, both of which matter:

  - It has no semantic model. Two objections that describe the same mechanism in
    disjoint vocabulary will not match. An LLM adjudicating "same objection?" pairwise
    within each block does better, and the right use of this module is as the cheap
    deterministic baseline you compare that against.
  - It does not measure itself. Run `agreement` below against a second labelling
    (a different threshold, or a model's pairwise judgments) before trusting any
    recurrence rate, because an unmeasured matcher is an unmeasured error term.
"""

from __future__ import annotations

import difflib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

SECTION_RE = re.compile(r"§\s*(\d+)")
TABLE_RE = re.compile(r"\btable\s+(\w+)", re.IGNORECASE)
WORD_RE = re.compile(r"[a-z0-9]+")

#: Similarity at or above which two objections in the same block are the same
#: objection. Arbitrary, and the single most consequential arbitrary number here.
#: Sweep it and report how the recurrence rates move before you believe any of them.
SIMILARITY_THRESHOLD = 0.62


def normalize_locus(locus: str) -> str:
    """Reduce a locus to a comparable block key.

    Section numbers are the panel's own addressing scheme, and they are unstable:
    they renumber whenever the study document is edited. That is a real hazard for
    pooling across document versions, which is why the ledger's content_key pins the
    document SHA — objections from two document versions are never in the same run.
    """
    m = SECTION_RE.search(locus)
    if m:
        return f"§{m.group(1)}"
    m = TABLE_RE.search(locus)
    if m:
        return f"table:{m.group(1).lower()}"
    tokens = WORD_RE.findall(locus.lower())
    return " ".join(tokens[:4]) if tokens else "(unanchored)"


def signature(objection: dict) -> str:
    """The text the matcher compares.

    `distortion` and `primary` carry the mechanism; `steelman` and `oblique` carry
    rhetoric that varies far more across replicates than the underlying claim does,
    so including them would depress similarity for objections that are in fact
    identical.
    """
    parts = [str(objection.get("distortion", "")), str(objection.get("primary", ""))]
    return " ".join(WORD_RE.findall(" ".join(parts).lower()))


def block_key(objection: dict) -> tuple[str, int]:
    territory = objection.get("territory") or [0]
    return (normalize_locus(str(objection.get("locus", ""))), int(min(territory)))


#: A similarity function maps two signature strings to [0, 1]. difflib is the default
#: and the always-available baseline; MedCPT (canon_medcpt.py) is a drop-in alternative
#: behind this same type, never a silent replacement — you measure it against this one
#: with `agreement`.
SimFn = "Callable[[str, str], float]"


def similarity(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


@dataclass
class Canon:
    """The frozen canonical objection set."""

    entries: dict[str, dict] = field(default_factory=dict)
    _counter: int = 0

    def next_id(self, key: tuple[str, int]) -> str:
        self._counter += 1
        return f"C{self._counter:03d}"

    def to_json(self) -> str:
        return json.dumps(
            {"entries": self.entries, "counter": self._counter, "threshold": SIMILARITY_THRESHOLD},
            indent=2,
        )

    @staticmethod
    def load(path: Path) -> "Canon":
        data = json.loads(Path(path).read_text())
        c = Canon(entries=data["entries"])
        c._counter = data["counter"]
        return c

    def save(self, path: Path) -> None:
        Path(path).write_text(self.to_json())


def assign(
    objections: Iterable[dict],
    canon: Canon | None = None,
    threshold: float = SIMILARITY_THRESHOLD,
    grow: bool = True,
    sim_fn=None,
) -> tuple[dict[str, str], Canon]:
    """Assign each objection to a canonical id.

    Returns (objection_id -> canonical_id, canon). With `grow=False` an objection that
    matches nothing gets the sentinel "UNMATCHED" instead of minting a new canonical
    id — use that when scoring a held-out replicate against a frozen canon, so a
    matcher failure shows up as unmatched rather than as a brand-new finding.

    `sim_fn(a, b) -> [0,1]` overrides the string matcher; pass MedCPT's cosine here. The
    threshold's meaning is relative to whichever function is in use, so a threshold tuned
    for difflib does not transfer to MedCPT and vice versa — sweep each on its own.

    Deterministic: objections are sorted by id first, because greedy assignment is
    order-dependent and an order-dependent canon is not reproducible.
    """
    canon = canon or Canon()
    mapping: dict[str, str] = {}
    sim = sim_fn or similarity

    for obj in sorted(objections, key=lambda o: str(o.get("id", ""))):
        oid = str(obj.get("id", ""))
        key = block_key(obj)
        sig = signature(obj)

        best_id, best_score = None, 0.0
        for cid, entry in canon.entries.items():
            if tuple(entry["block"]) != key:
                continue
            score = sim(sig, entry["exemplar"])
            if score > best_score:
                best_id, best_score = cid, score

        if best_id is not None and best_score >= threshold:
            mapping[oid] = best_id
            canon.entries[best_id]["members"].append(oid)
        elif grow:
            cid = canon.next_id(key)
            canon.entries[cid] = {
                "block": list(key),
                "exemplar": sig,
                "locus": obj.get("locus", ""),
                "territory": obj.get("territory", []),
                "gloss": str(obj.get("primary", ""))[:200],
                "members": [oid],
            }
            mapping[oid] = cid
        else:
            mapping[oid] = "UNMATCHED"

    return mapping, canon


def agreement(a: dict[str, str], b: dict[str, str]) -> float:
    """Rand-style agreement between two canonical labellings of the same objections.

    Fraction of objection *pairs* that both labellings agree about — same cluster in
    both, or different in both. Pairwise rather than label-matching because the two
    labellings need not share ids.

    This is the number that tells you whether the recurrence rates mean anything. If
    two defensible matchers disagree about a fifth of pairs, then a recurrence rate of
    0.8 and one of 0.6 are not distinguishable, and no confidence interval computed
    downstream will say so.
    """
    shared = sorted(set(a) & set(b))
    if len(shared) < 2:
        return float("nan")
    agree = total = 0
    for i in range(len(shared)):
        for j in range(i + 1, len(shared)):
            x, y = shared[i], shared[j]
            same_a = a[x] == a[y]
            same_b = b[x] == b[y]
            agree += same_a == same_b
            total += 1
    return agree / total
