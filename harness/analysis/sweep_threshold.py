#!/usr/bin/env python3
"""Sweep the canonicalizer's similarity threshold and report where it is stable.

    python3 sweep_threshold.py --corpus          # labelled synthetic corpus (has gold)
    python3 sweep_threshold.py ../runs/cells.jsonl   # a real ledger (stability only)
    python3 sweep_threshold.py --corpus --medcpt     # compare string vs MedCPT

The corpus mode is a self-contained characterisation of the matcher: it carries
ground-truth clusters, so it reports accuracy, not just stability. The ledger mode is
the real sweep — it runs on whatever cells exist and reports how K and the labelling
move, because on real data there is no gold to check against.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from panel_analysis import canon as canon_mod
from panel_analysis import records, sweep as sweep_mod


def h1(t: str) -> None:
    print(f"\n{'=' * 78}\n{t}\n{'=' * 78}")


def bar(x: float, width: int = 24) -> str:
    if x != x:
        return " " * width
    return "█" * round(x * width) + "·" * (width - round(x * width))


def load_objections(args) -> tuple[list[dict], bool]:
    if args.corpus:
        from corpus_objections import corpus

        return corpus(), True
    cells = records.load(args.ledger)
    objs = []
    for c in cells:
        if c.ok and c.seat in ("P1", "P2", "P3", "P4", "P5", "P6"):
            for k, o in enumerate(c.objections()):
                b = dict(o)
                b["id"] = f"{c.seat}::{c.model_family}::r{c.replicate}::{o.get('id', k)}"
                objs.append(b)
    return objs, False


def report(name: str, points: list[sweep_mod.SweepPoint], gold: bool) -> None:
    h1(f"SWEEP — {name}")
    header = f"  {'thresh':>7} {'K':>4} {'stability':>26}"
    if gold:
        header += f" {'accuracy':>26} {'prec':>6} {'rec':>6}"
    print(header)
    for p in points:
        row = f"  {p.threshold:>7.2f} {p.k:>4} {bar(p.stability_to_prev)}"
        if gold:
            row += f" {bar(p.pair_accuracy)} {p.same_precision:>6.2f} {p.same_recall:>6.2f}"
        print(row)

    bands = sweep_mod.plateaus(points)
    if bands:
        widest = max(bands, key=lambda b: b[1] - b[0])
        print(f"\n  stability plateaus (labelling ~unchanged): {', '.join(f'{a:.2f}-{b:.2f}' for a, b in bands)}")
        print(f"  widest: {widest[0]:.2f}-{widest[1]:.2f} — inside it the exact threshold is a distinction without a difference")
    else:
        print("\n  NO plateau — the labelling changes at every step. Every recurrence rate is")
        print("  a function of the exact threshold, and no single value is defensible.")

    if gold:
        best = max(points, key=lambda p: (p.pair_accuracy if p.pair_accuracy == p.pair_accuracy else -1))
        band = [p for p in points if p.pair_accuracy >= best.pair_accuracy - 0.001]
        lo, hi = band[0].threshold, band[-1].threshold
        print(f"  peak pair-accuracy {best.pair_accuracy:.2f} over thresholds {lo:.2f}-{hi:.2f}")
        default_pt = min(points, key=lambda p: abs(p.threshold - canon_mod.SIMILARITY_THRESHOLD))
        print(f"  at the current default {canon_mod.SIMILARITY_THRESHOLD}: accuracy {default_pt.pair_accuracy:.2f}, "
              f"K={default_pt.k} (gold has {len(set(o['gold_cluster'] for o in objs))} clusters)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ledger", nargs="?", type=Path)
    ap.add_argument("--corpus", action="store_true", help="use the labelled synthetic corpus")
    ap.add_argument("--medcpt", action="store_true", help="also sweep the MedCPT bi-encoder")
    ap.add_argument("--medcpt-ce", action="store_true", help="also sweep the MedCPT cross-encoder (best, slower)")
    ap.add_argument("--lo", type=float, default=0.30)
    ap.add_argument("--hi", type=float, default=0.95)
    ap.add_argument("--step", type=float, default=0.05)
    args = ap.parse_args()
    if not args.corpus and not args.ledger:
        ap.error("give a ledger path or --corpus")

    global objs
    objs, gold = load_objections(args)
    n = int(round((args.hi - args.lo) / args.step)) + 1
    thresholds = [round(args.lo + i * args.step, 4) for i in range(n)]
    print(f"objections: {len(objs)} | thresholds: {args.lo}-{args.hi} step {args.step} | gold labels: {gold}")

    string_pts = sweep_mod.sweep(objs, thresholds, sim_fn=None, gold=gold)
    report("string matcher (difflib)", string_pts, gold)

    if args.medcpt:
        from panel_analysis.canon_medcpt import medcpt_similarity

        med_pts = sweep_mod.sweep(objs, thresholds, sim_fn=medcpt_similarity, gold=gold)
        report("MedCPT bi-encoder (embedding cosine)", med_pts, gold)

    if args.medcpt_ce:
        from panel_analysis.canon_medcpt import medcpt_ce_similarity

        ce_pts = sweep_mod.sweep(objs, thresholds, sim_fn=medcpt_ce_similarity, gold=gold)
        report("MedCPT cross-encoder (joint, sigmoid logit)", ce_pts, gold)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
