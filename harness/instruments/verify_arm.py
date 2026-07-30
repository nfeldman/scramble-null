#!/usr/bin/env python3
"""
Public-record verification arm: do the objections' factual premises survive contact with
what the trial actually did?

WHY THIS ARM EXISTS. The graft controls in the rating sheet test a FLOOR — can the pipeline
emit confident text that is actually incoherent. They cannot test whether the coherent
objections are any GOOD, because graft detection is a structural reading task that needs no
domain expertise. So the 24 real items' materiality scores had no control arm at all. This
supplies one from a source that costs no expert time: NCT01727414 is a completed, published
trial, so "did the investigators already handle this?" is checkable ground truth from the
world.

WHAT IT MEASURES, PRECISELY. Not "is this objection valuable" — that still needs a trialist.
It measures whether each objection's checkable premises are CONTRADICTED, PRE_EMPTED,
CORROBORATED, DOC_GAP_ONLY, or UNVERIFIABLE against the record. Only CONTRADICTED is a false
positive. The distinction that matters most is PRE_EMPTED vs CONTRADICTED: an objection can be
entirely correct about the registered design while the investigators fixed the problem in the
published analysis without documenting it. Scoring those as false positives would punish the
panel for being right.

THE CONFOUND THIS ARM MUST RESPECT. The panel saw a 1,353-word design document, not the
registry record or the publications. An objection to something absent from the document but
specified in the record is DOC_GAP_ONLY — a documentation finding, not a design error. The
document's own section 12 lists nine known silences, so the panel was told what was missing;
objections that merely restate a listed silence are low-novelty by construction.

  python3 verify_arm.py            # worksheet to stdout
  python3 verify_arm.py --md       # write verification-worksheet.md
"""
from __future__ import annotations

import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DOSSIER = os.path.join(HERE, "evidence", "dossier.json")
SELECTED = os.path.join(HERE, "selected.json")
SHOW = ["locus", "break", "primary", "consequence"]

DOC_SILENCES = [
    "sample-size calculation", "target effect size", "power justification", "washout",
    "estimand", "analysis population", "intercurrent", "multiplicity", "genetic loci",
    "measurement-invariance", "DSMB", "stopping rules", "adverse-event definitions",
    "attrition", "dropout", "blinding-integrity", "interpretation table",
]


def words(s: str) -> set[str]:
    return set(re.findall(r"[a-z][a-z-]{3,}", (s or "").lower()))


def match(obj: dict, facts: list[dict]) -> list[tuple[float, dict]]:
    hay = " ".join((obj.get(k) or "") for k in SHOW).lower()
    hw = words(hay)
    out = []
    for f in facts:
        score = 0.0
        for t in f["topic"]:
            tl = t.lower()
            if tl in hay:                      # phrase hit is strong evidence of relevance
                score += 2.0
            elif words(tl) & hw:
                score += 0.5
        if f.get("quote"):
            score += len(words(f["quote"]) & hw) / 60.0
        if score > 0:
            out.append((score, f))
    out.sort(key=lambda x: -x[0])
    return out[:3]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true")
    a = ap.parse_args()

    dossier = json.load(open(DOSSIER, encoding="utf-8"))
    sel = json.load(open(SELECTED, encoding="utf-8"))
    facts = dossier["facts"]

    L = []
    L.append("# Public-record verification worksheet\n")
    L.append(f"24 real objections from the rating sheet, each paired with the public-record "
             f"evidence that bears on it. Sources: ClinicalTrials.gov NCT01727414, and two "
             f"publications retrieved from PubMed/PMC — Froehlich et al. 2018 "
             f"(doi:10.4088/JCP.17m11553) and Becker et al. 2016 "
             f"(doi:10.1097/DBP.0000000000000285).\n")
    L.append("**Classify each objection.** Only `CONTRADICTED` counts as a false positive.\n")
    for k, v in dossier["_classification_scheme"].items():
        L.append(f"- **{k}** — {v}\n")
    L.append("\n**Remember the asymmetry:** the panel read a 1,353-word design document, not "
             "the registry or the papers. Something the document omits but the record "
             "specifies is `DOC_GAP_ONLY`, not a mistake.\n\n---\n")

    unmatched = 0
    for i, o in enumerate(sel["real"], 1):
        hits = match(o, facts)
        restates = [s for s in DOC_SILENCES
                    if s.lower() in " ".join((o.get(k) or "") for k in SHOW).lower()]
        L.append(f"\n## Objection {i}  ·  seat {o.get('_seat')} · confidence "
                 f"{o.get('confidence')} · {str(o.get('_model','')).split('/')[-1]}\n")
        L.append(f"**Locus.** {(o.get('locus') or '')[:300]}\n")
        L.append(f"**Break.** {(o.get('break') or '')[:400]}\n")
        L.append(f"**Proposed remedy.** {(o.get('consequence') or '')[:300]}\n")
        if restates:
            L.append(f"\n*Note: restates a silence the document already disclosed "
                     f"({', '.join(restates[:3])}) — low novelty by construction.*\n")
        if not hits:
            unmatched += 1
            L.append("\n**No dossier fact matched.** Classify from the registry record "
                     "directly, or mark `UNVERIFIABLE`.\n")
        for score, f in hits:
            L.append(f"\n> **{f['id']}** (relevance {score:.1f}) — *{f['source']}*\n")
            if f.get("quote"):
                L.append(f"> \n> “{f['quote'][:420]}”\n")
            L.append(f"> \n> **Bears on it:** {f['bears_on']}\n")
        L.append("\n`CLASSIFICATION: ______________`   `NOTE: ______________`\n")
        L.append("\n---\n")

    text = "".join(L)
    if a.md:
        out = os.path.join(HERE, "verification-worksheet.md")
        open(out, "w", encoding="utf-8").write(text)
        print(f"wrote {os.path.relpath(out, os.path.dirname(HERE))}")
        print(f"  24 objections, {24 - unmatched} with matched evidence, {unmatched} unmatched")
        from collections import Counter
        c = Counter(f["id"] for o in sel["real"] for _, f in match(o, facts))
        print("  most-cited facts: " + ", ".join(f"{k}({v})" for k, v in c.most_common(5)))
    else:
        print(text[:3000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
