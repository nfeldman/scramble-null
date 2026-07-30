#!/usr/bin/env python3
"""
Score objection novelty NET OF the design document's own disclosed silences.

THE QUESTION. The design document's §12 lists nine gaps it knows it has. A panel that
"finds" one of those has read a list, not the protocol. In a hand-classified sample of 24,
~60% of objections restated a §12 silence — seven of them the washout point in different
words. This puts a number on that across the whole corpus.

TWO MEASUREMENTS, because objection COUNT is not argument count:
  1. §12 territory membership — does the objection live in a disclosed-silence area?
  2. Distinct arguments — greedy clustering on lexical overlap of break+primary, so seven
     rephrasings of "no washout" collapse to one argument. The headline number is
     DISTINCT OFF-LIST ARGUMENTS: what the panel contributed beyond the handed-over list.

METHOD IS DELIBERATELY MECHANICAL. Keyword territories and set-overlap clustering, no model
in the loop. Using a model to judge model output is the circularity this whole project exists
to expose, so the scoring must be auditable arithmetic even at the cost of precision. The
error that arithmetic makes is measured rather than assumed: --audit prints a random sample
with its assignments for hand-checking, and the observed error rate belongs in any writeup.

  python3 novelty.py                # the counts
  python3 novelty.py --audit 20     # sample for hand-checking the classifier
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.dirname(HERE)
LEDGER = os.path.join(HARNESS, "runs", "confirmatory", "cells.jsonl")
CONTROL_SHA = "0c6b090939fc982e4492348c802ac860c4855fff0d4137d749ed566d21767b0b"
SEATS = {"P1", "P2", "P3", "P4", "P5", "P6"}

# The nine §12 silences, each as the surface forms an objection would use to raise it.
# Verbatim §12 text is in the header comment of each entry so the mapping is auditable.
TERRITORY = {
    "power": {  # "No sample-size calculation, target effect size, or power justification."
        "sample size", "sample-size", "power calculation", "power justification", "powered",
        "underpowered", "effect size", "mde", "minimum detectable", "power analysis"},
    "washout": {  # "No washout period between dose weeks."
        "washout", "wash-out", "carryover", "carry-over", "carry over", "drug holiday",
        "period effect", "residual effect", "rebound"},
    "estimand": {  # "No estimand strategy, analysis population, or intercurrent-event handling."
        "estimand", "analysis population", "intercurrent", "itt", "intention-to-treat",
        "intention to treat", "per-protocol", "per protocol", "missing data", "e9(r1)",
        "ich e9"},
    "gene_multiplicity": {  # "No stated plan for multiplicity across the nine-plus genetic loci"
        "multiplicity", "bonferroni", "false discovery", "fdr", "familywise", "family-wise",
        "multiple comparison", "multiple testing", "nine loci", "candidate gene"},
    "invariance": {  # "No measurement-invariance analysis for the Vanderbilt across subtypes."
        "measurement invariance", "measurement-invariance", "differential item",
        "factorial invariance", "construct validity", "psychometric equivalence"},
    "safety": {  # "No DSMB, stopping rules, or adverse-event definitions."
        "dsmb", "data safety", "safety monitoring", "stopping rule", "stopping rules",
        "adverse event definition", "adverse-event definition", "sae", "halt criteria"},
    "attrition": {  # "No attrition assumption or dropout handling."
        "attrition", "dropout", "drop-out", "drop out", "loss to follow", "withdrawal rate"},
    "blinding_check": {  # "No blinding-integrity check."
        "blinding integrity", "blinding-integrity", "guess the arm", "unblinding check",
        "blind integrity", "verify the blind", "blinding assessment"},
    "interp_table": {  # "No interpretation table."
        "interpretation table", "interpretation grid", "pre-specified interpretation"},
}

STOP = set("the a an and or of to in for is are was were be been that this those these with by "
           "on at as from it its if then than which who whom whose but not no nor so such can "
           "could may might will would should shall do does did done have has had having any "
           "all both each more most other some only own same too very just now will study "
           "trial children child patients participants design section".split())


def content(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z][a-z-]{3,}", (s or "").lower())} - STOP


def load() -> list[dict]:
    out, seen = [], set()
    for line in open(LEDGER, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not r.get("ok") or r.get("doc_sha") != CONTROL_SHA or r.get("seat") not in SEATS:
            continue
        for o in (r.get("parsed") or {}).get("objections") or []:
            blob = " ".join((o.get(k) or "") for k in ("locus", "break", "primary",
                                                       "distortion", "consequence"))
            if len(blob) < 80:
                continue
            key = re.sub(r"\W+", " ", blob.lower())[:260]
            if key in seen:
                continue
            seen.add(key)
            out.append({"seat": r["seat"], "model": r.get("model_family", "?"),
                        "confidence": o.get("confidence"), "blob": blob,
                        "arg": (o.get("break") or "") + " " + (o.get("primary") or ""),
                        "locus": (o.get("locus") or "")[:90],
                        "locus_full": o.get("locus") or "",
                        "consequence": (o.get("consequence") or "")[:120]})
    return out


def territories(blob: str) -> list[str]:
    b = blob.lower()
    return [t for t, kws in TERRITORY.items() if any(k in b for k in kws)]


def section(locus: str) -> str:
    """The design-document section an objection points at. §N is the document's own anchor."""
    m = re.search(r"§\s*(\d+)", locus or "")
    return f"S{m.group(1)}" if m else "S?"


def idf_table(docs: list[set[str]]) -> dict[str, float]:
    import math
    n = len(docs)
    df = Counter()
    for d in docs:
        df.update(d)
    return {w: math.log(n / (1 + c)) for w, c in df.items()}


def cluster_idf(items: list[dict], thresh: float) -> list[list[int]]:
    """IDF-weighted overlap clustering.

    Raw Jaccard FAILED here and the failure is instructive: over ~500-word objections it gave
    1.0x compression, calling 1296 washout objections 1285 distinct arguments, when a hand
    sample of 24 showed seven of them were one point reworded. Every term counted equally, so
    the handful of discriminative words (washout, carryover) were swamped by hundreds of
    incidental ones. Weighting shared terms by inverse document frequency makes agreement on
    rare terms count and agreement on boilerplate not.
    """
    sets = [content(x["arg"]) for x in items]
    idf = idf_table(sets)
    wt = [sum(idf.get(w, 0.0) for w in s) or 1.0 for s in sets]
    index = defaultdict(list)
    reps: list[int] = []
    members: list[list[int]] = []
    for i, s in enumerate(sets):
        if not s:
            reps.append(i); members.append([i]); continue
        cand = Counter()
        for w in s:
            if idf.get(w, 0) > 1.0:            # only informative terms drive candidacy
                for cj in index[w]:
                    cand[cj] += 1
        best, best_j = 0.0, -1
        for cj in cand:
            rs = sets[reps[cj]]
            shared = sum(idf.get(w, 0.0) for w in (s & rs))
            denom = min(wt[i], wt[reps[cj]]) or 1.0
            sim = shared / denom               # containment, not symmetric overlap
            if sim > best:
                best, best_j = sim, cj
        if best >= thresh and best_j >= 0:
            members[best_j].append(i)
        else:
            cj = len(reps)
            reps.append(i); members.append([i])
            for w in s:
                if idf.get(w, 0) > 1.0:
                    index[w].append(cj)
    return members


def cluster(items: list[dict], thresh: float) -> list[list[int]]:
    """Greedy single-pass clustering on Jaccard overlap, with an inverted index for speed."""
    sets = [content(x["arg"]) for x in items]
    index = defaultdict(list)          # token -> cluster reps that contain it
    reps: list[int] = []
    members: list[list[int]] = []
    for i, s in enumerate(sets):
        if not s:
            reps.append(i); members.append([i]); continue
        best, best_j = 0.0, -1
        seen = Counter()
        for w in s:
            for cj in index[w]:
                seen[cj] += 1
        for cj, shared in seen.items():
            rs = sets[reps[cj]]
            j = shared / len(s | rs) if (s | rs) else 0.0
            if j > best:
                best, best_j = j, cj
        if best >= thresh and best_j >= 0:
            members[best_j].append(i)
        else:
            cj = len(reps)
            reps.append(i); members.append([i])
            for w in s:
                index[w].append(cj)
    return members


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--thresh", type=float, default=0.34,
                    help="Jaccard threshold for 'same argument'")
    ap.add_argument("--audit", type=int, default=0)
    a = ap.parse_args()

    items = load()
    for x in items:
        x["terr"] = territories(x["blob"])
    on = [x for x in items if x["terr"]]
    off = [x for x in items if not x["terr"]]

    # --- the unarguable measurement. Some objections cite §12 IN THEIR OWN LOCUS, i.e. the
    # thing they point at is the document's disclosure that it omits something. That is
    # self-declared restatement and needs no classifier, so it is a hard FLOOR on the
    # paraphrase rate, immune to the keyword error measured by --audit.
    cites12 = [x for x in items if re.search(r"§\s*12", x.get("locus_full", x["locus"]) or "")]
    print(f"corpus: {len(items)} distinct objections (runs/confirmatory, control doc only)\n")
    print(f"SELF-DECLARED RESTATEMENT (objection's own locus cites §12) — no classifier involved")
    print(f"  cites §12 as its locus : {len(cites12):5d}  ({len(cites12)/len(items):.1%})  <- hard floor\n")
    print(f"§12 TERRITORY MEMBERSHIP  (keyword classifier; audit says it OVER-assigns)")
    print(f"  in a disclosed-silence territory : {len(on):5d}  ({len(on)/len(items):.1%})")
    print(f"  off-list                         : {len(off):5d}  ({len(off)/len(items):.1%})")
    tc = Counter(t for x in items for t in x["terr"])
    for t, n in tc.most_common():
        print(f"      {t:18s} {n:5d}  ({n/len(items):.1%})")

    # --- measurement 1: structural. An argument = (document section) x (problem territory).
    # Crisp and fully auditable: both coordinates come from the data, not from a similarity
    # threshold. This is the number to quote.
    cells = Counter()
    for x in items:
        for t in (x["terr"] or ["OFF-LIST"]):
            cells[(section(x["locus"]), t)] += 1
    off_cells = {k: v for k, v in cells.items() if k[1] == "OFF-LIST"}
    print(f"\nSTRUCTURAL ARGUMENT COUNT  (section x territory)")
    print(f"  distinct (section, territory) cells : {len(cells)}")
    print(f"  of which off-list                   : {len(off_cells)}")
    print(f"  objections per cell, median         : "
          f"{sorted(cells.values())[len(cells)//2]}")
    print(f"  top cells: " + ", ".join(f"{s}/{t}={n}" for (s, t), n in cells.most_common(6)))

    # --- measurement 2: lexical, IDF-weighted.
    print(f"\nLEXICAL ARGUMENT COUNT  (IDF-weighted containment >= {a.thresh})")
    for label, group in (("all", items), ("§12 territory", on), ("off-list", off)):
        cl = cluster_idf(group, a.thresh)
        singles = sum(1 for c in cl if len(c) == 1)
        big = sorted((len(c) for c in cl), reverse=True)[:5]
        print(f"  {label:14s} {len(group):5d} -> {len(cl):4d} arguments "
              f"(compression {len(group)/max(len(cl),1):.1f}x, {singles} singletons, "
              f"largest {big})")

    wash = [x for x in items if "washout" in x["terr"]]
    wc_raw = cluster(wash, a.thresh)
    wc_idf = cluster_idf(wash, a.thresh)
    print(f"\n  CLUSTERER SANITY (the hand sample of 24 showed ~7 washout objections were one "
          f"point reworded):")
    print(f"    washout territory = {len(wash)} objections")
    print(f"      raw Jaccard  -> {len(wc_raw):4d} arguments ({len(wash)/max(len(wc_raw),1):.1f}x)  "
          f"<- FAILED, ~1x compression")
    print(f"      IDF-weighted -> {len(wc_idf):4d} arguments ({len(wash)/max(len(wc_idf),1):.1f}x)")

    if a.audit:
        rng = random.Random(7)
        print(f"\n=== AUDIT SAMPLE ({a.audit}) — check these assignments by hand ===")
        for x in rng.sample(items, min(a.audit, len(items))):
            print(f"\n  terr={x['terr'] or ['OFF-LIST']}  seat={x['seat']} conf={x['confidence']}")
            print(f"    locus : {x['locus']}")
            print(f"    remedy: {x['consequence']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
