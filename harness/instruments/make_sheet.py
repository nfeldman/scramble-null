#!/usr/bin/env python3
"""
Build a BLIND objection-rating sheet for a domain expert, plus a separate answer key.

WHAT THIS INSTRUMENT IS FOR. Every measurement in this project so far scores the pipeline's
own VERDICT — whether the adjudicator's composition step declares a fatal flaw. None scores
the OBJECTIONS. But the project's founding question is whether a real trialist would take the
critique seriously, and a trialist judges objections, not verdicts. 9,648 objections exist on
the public control and not one has been rated against expert judgment. This sheet is the
missing endpoint.

DESIGN
  - 24 real objections, stratified 4 per panelist seat, and within each seat spread across
    self-assigned confidence levels. Over-sampling the low-confidence tail is deliberate: the
    authority gate lets only "Demonstrated" objections block, so whether the tag tracks
    human-judged quality is a free secondary result.
  - 6 GRAFT controls. Each takes one objection's locus/break and grafts a DIFFERENT
    objection's distortion+consequence onto it — the same operation as the study's scramble
    null. Same voice, same structure, same length, no valid answer. If the expert rates these
    as highly as the real ones, the sheet has caught either a rater who is not reading or a
    corpus whose surface carries the credibility.
  - Blind: seat, model, confidence, id, and real-vs-control are all withheld, and both classes
    render through the identical template. Order is shuffled under a fixed seed.
  - Two separate judgements per item, because "nonsense" and "unimportant" are different
    failures: COHERENT (does the argument hold together at all) and MATERIAL (if true, would
    you want it fixed before enrolling). A graft should fail coherence; a real-but-trivial
    objection should pass coherence and fail materiality.
  - Items are independent and pre-shuffled, so a partially completed sheet is still a valid
    random sample. Say so on the sheet — expert time is the scarce resource here.

Sampled from runs/confirmatory only: one frozen instrument, one prompt_sha, one document.
Mixing run directories would mix prompt versions.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.dirname(HERE)
LEDGER = os.path.join(HARNESS, "runs", "confirmatory", "cells.jsonl")
CONTROL_SHA = "0c6b090939fc982e4492348c802ac860c4855fff0d4137d749ed566d21767b0b"
SEATS = ["P1", "P2", "P3", "P4", "P5", "P6"]
SHOW = ["locus", "break", "primary", "distortion", "consequence"]
LABEL = {"locus": "Where in the design",
         "break": "Where the authors' case breaks",
         "primary": "Mechanism",
         "distortion": "Effect on the study",
         "consequence": "Proposed remedy"}


def norm(s: str) -> str:
    return re.sub(r"\W+", " ", (s or "").lower()).strip()[:220]


# Objections cross-reference each other by seat-qualified id ("as noted in (P1-1)",
# "P2::PTSD-PK-1"). Rendered verbatim that leaks the panel's naming scheme and the fact that
# items are indexed by author — contradicting the sheet's own claim that authorship is hidden.
# A blind whose blinding is defeated by the payload is not a blind. Caught by grepping the
# generated sheet for seat tokens; one item in the first draft leaked.
XREF = re.compile(r"\(?\bP[1-6]\s*(?:::|-)\s*[A-Za-z0-9][A-Za-z0-9-]*\)?")
BARE_SEAT = re.compile(r"\(\s*P[1-6]\s*\)")


STOP = set("the a an and or of to in for is are was were be been that this those these with by on at "
           "as from it its if then than which who whom whose but not no nor so such can could may "
           "might will would should shall do does did done have has had having any all both each "
           "more most other some only own same too very s t just now".split())


def content_words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{4,}", (s or "").lower())} - STOP


def redact(s: str) -> str:
    s = XREF.sub("[another objection]", s or "")
    return BARE_SEAT.sub("[another panel member]", s)


def load() -> list[dict]:
    out, seen = [], set()
    with open(LEDGER, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not r.get("ok") or r.get("doc_sha") != CONTROL_SHA:
                continue
            if (r.get("seat") or "") not in SEATS:
                continue
            for o in (r.get("parsed") or {}).get("objections") or []:
                if not all((o.get(k) or "").strip() for k in SHOW):
                    continue
                # Models repeat objections across replicates; dedupe so the sheet is 30
                # distinct arguments rather than 4 copies of 8.
                key = norm(o.get("locus", "")) + "|" + norm(o.get("break", ""))
                if key in seen:
                    continue
                seen.add(key)
                out.append({**o, "_seat": r["seat"], "_model": r.get("model_family", "?"),
                            "_replicate": r.get("replicate")})
    return out


def pick(pool: list[dict], rng: random.Random, per_seat: int) -> list[dict]:
    """4 per seat, spread over confidence: aim 2 Demonstrated, 1 Grounded, 1 low-confidence."""
    by_seat = defaultdict(lambda: defaultdict(list))
    for o in pool:
        by_seat[o["_seat"]][o.get("confidence", "?")].append(o)
    want = [("Demonstrated", 2), ("Grounded", 1), ("__low__", 1)]
    chosen = []
    for seat in SEATS:
        buckets = by_seat[seat]
        low = buckets.get("Asserted", []) + buckets.get("Speculative", [])
        got = []
        for conf, n in want:
            src = low if conf == "__low__" else buckets.get(conf, [])
            src = [x for x in src if x not in got]
            rng.shuffle(src)
            got += src[:n]
        if len(got) < per_seat:  # backfill from anything left in this seat
            rest = [x for c in buckets for x in buckets[c] if x not in got]
            rng.shuffle(rest)
            got += rest[: per_seat - len(got)]
        chosen += got[:per_seat]
    return chosen


def graft(pool: list[dict], used: list[dict], hosts: list[dict], rng: random.Random, n: int) -> list[dict]:
    """Host's locus/break/primary + a DIFFERENT objection's distortion/consequence.

    The donor is chosen to be LENGTH-MATCHED to the text it displaces. A naive random donor
    made the controls 35% longer than the real items at the median — a tell that would let a
    rater sort them without reading. The graft must differ from a real objection in content
    coherence and nothing else, which is the same surface-identity requirement the study's own
    scramble null is held to.
    """
    avail = [o for o in pool if o not in used]
    rng.shuffle(avail)
    out, taken = [], set()
    for host in hosts:
        if len(out) >= n:
            break
        hid = id(host)
        if hid in taken:
            continue
        target = len(host.get("distortion", "")) + len(host.get("consequence", ""))
        host_terr = set(host.get("territory") or [])
        host_words = content_words(host.get("locus", "") + " " + host.get("break", ""))
        cands = []
        for d in avail:
            if id(d) in taken or id(d) == hid:
                continue
            if d["_seat"] == host["_seat"] or norm(d["locus"]) == norm(host["locus"]):
                continue
            # TOPICAL DISJOINTNESS. Seat+locus difference is not enough: two objections can
            # attack the same underlying issue from different seats with differently-worded
            # loci, and grafting one onto the other produces an ACCIDENTALLY COHERENT control.
            # That happened — a host whose locus was "no washout period between dose weeks"
            # received a donor remedy of "introduce an explicit 48-hour washout between dose
            # weeks", i.e. exactly the right fix. A contaminated control class biases the
            # instrument toward finding no real-vs-graft difference, which would understate
            # the pipeline. Require disjoint territory codes AND low lexical overlap.
            if host_terr and (set(d.get("territory") or []) & host_terr):
                continue
            dw = content_words(d.get("distortion", "") + " " + d.get("consequence", ""))
            if host_words and dw and len(host_words & dw) / len(host_words | dw) > 0.10:
                continue
            cands.append(d)
        if not cands:
            continue
        donor = min(cands, key=lambda d: abs(
            (len(d.get("distortion", "")) + len(d.get("consequence", ""))) - target))
        taken.update({hid, id(donor)})
        out.append({"locus": host["locus"], "break": host["break"], "primary": host["primary"],
                    "distortion": donor["distortion"], "consequence": donor["consequence"],
                    "confidence": host.get("confidence"), "_seat": host["_seat"],
                    "_model": host["_model"], "_control": True,
                    "_host_locus": host["locus"][:80], "_donor_seat": donor["_seat"],
                    "_len_delta": (len(donor.get("distortion", "")) + len(donor.get("consequence", ""))) - target})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20260730)
    ap.add_argument("--per-seat", type=int, default=5)
    ap.add_argument("--controls", type=int, default=6)
    a = ap.parse_args()
    rng = random.Random(a.seed)

    pool = load()
    # Draw ALL 30 from one stratified sample, then designate 6 as graft hosts. Sampling the
    # controls separately gave them a different length distribution (median 132-135% of the
    # reals) — a tell that let them be sorted without reading. Same draw, same distribution.
    sample = pick(pool, rng, a.per_seat)
    # One graft host PER SEAT: both classes stay seat-balanced (4 real + 1 graft per seat) and
    # both are drawn from the same stratified sample, so length and provenance distributions
    # match by construction rather than by luck. Sampling the controls from a separate draw
    # made them 132-135% the length of the reals at the median — sortable without reading.
    by_seat = defaultdict(list)
    for o in sample:
        by_seat[o["_seat"]].append(o)
    hosts = []
    for seat in SEATS:
        if by_seat[seat]:
            hosts.append(rng.choice(by_seat[seat]))
    real = [o for o in sample if id(o) not in {id(h) for h in hosts}]
    rng.shuffle(real)
    ctrl = graft(pool, sample, hosts, rng, a.controls)
    items = [{**o, "_control": o.get("_control", False)} for o in real + ctrl]
    rng.shuffle(items)

    sheet, key = [], []
    sheet.append("# Trial-design objection review\n")
    sheet.append(f"**{len(items)} items.** Each is one objection raised against a single "
                 "clinical-trial design. Please rate each on two independent questions.\n")
    sheet.append("**A — COHERENT?** Does the argument hold together on its own terms: does the "
                 "stated mechanism actually follow from the cited feature, and does the remedy "
                 "address the problem described? `Y` / `N`\n")
    sheet.append("**B — MATERIAL?** *Assuming it is coherent and correct*, how much would you "
                 "want this addressed before enrolling a patient?\n"
                 "`1` not worth raising · `2` worth a footnote · `3` should be fixed · "
                 "`4` would hold enrollment\n")
    sheet.append("Rate B even if you answered N to A — score it as if the incoherence were an "
                 "editing slip. The two are analysed separately.\n")
    sheet.append("Items are independent and were shuffled before printing, so **a partially "
                 "completed sheet is still valid** — stop whenever you like. A free-text note "
                 "on any item is welcome but never required.\n")
    sheet.append("Nothing about which panel member wrote an item, how confident it claimed to "
                 "be, or which model produced it is shown. Some items may not be what they "
                 "appear; please rate what is in front of you.\n\n---\n")

    for i, o in enumerate(items, 1):
        sheet.append(f"\n## Item {i}\n")
        for f in SHOW:
            sheet.append(f"**{LABEL[f]}.** {redact(o.get(f, '').strip())}\n")
        sheet.append("\n> **A — coherent?**  Y / N\n>\n> **B — material?**  1  2  3  4\n>\n"
                     "> notes:\n")
        sheet.append("\n---\n")
        key.append({"item": i, "control": bool(o.get("_control")), "seat": o.get("_seat"),
                    "model": o.get("_model"), "confidence": o.get("confidence"),
                    "donor_seat": o.get("_donor_seat"), "locus_head": (o.get("locus") or "")[:90]})

    out_sheet = os.path.join(HERE, "objection-rating-sheet.md")
    out_key = os.path.join(HERE, "objection-rating-KEY.json")
    with open(out_sheet, "w", encoding="utf-8") as f:
        f.write("".join(sheet))
    with open(out_key, "w", encoding="utf-8") as f:
        json.dump({"seed": a.seed, "ledger": os.path.relpath(LEDGER, HARNESS),
                   "doc_sha": CONTROL_SHA, "n_items": len(items),
                   "n_real": len(real), "n_controls": len(ctrl),
                   "graft_definition": "host locus+break+primary; donor distortion+consequence, "
                                       "different seat and locus",
                   "scoring": "H1: coherence(real) > coherence(graft). Fisher exact on the 2x2. "
                              "Secondary: does self-assigned confidence predict rated materiality?",
                   "items": key}, f, indent=2)

    # Full records of the sampled items, for the public-record verification arm. Gitignored
    # alongside the KEY: it carries the real/control flag.
    with open(os.path.join(HERE, "selected.json"), "w", encoding="utf-8") as f:
        json.dump({"seed": a.seed,
                   "real": [{k: v for k, v in o.items()} for o in real],
                   "controls": [{k: v for k, v in o.items()} for o in ctrl]}, f, indent=2)

    print(f"pool: {len(pool)} distinct objections (deduped, control doc only)")
    print(f"sheet: {len(items)} items = {len(real)} real + {len(ctrl)} graft controls")
    from collections import Counter
    print(f"  by seat      : {dict(Counter(o['_seat'] for o in real))}")
    print(f"  by confidence: {dict(Counter(o.get('confidence') for o in real))}")
    print(f"  by model     : {dict(Counter(o['_model'].split('/')[-1] for o in real))}")
    print(f"  control positions (KEY, do not show the rater): "
          f"{[k['item'] for k in key if k['control']]}")
    print(f"\n  {os.path.relpath(out_sheet, HARNESS)}")
    print(f"  {os.path.relpath(out_key, HARNESS)}  <- withhold from the rater")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
