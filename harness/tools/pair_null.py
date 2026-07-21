#!/usr/bin/env python3
"""
Pair the real adjudicator against the re-run swiss-cheese null, cell for cell.

After the null-only re-run finishes, this reads one ledger holding both arms:
  - seat "adjudicator"       (the real arm, retained from the original run)
  - seat "adjudicator-null"  (the swiss-cheese arm, re-run leak-free)
and reports, per pairable (model, replicate), the cell verdict and the count of
BLOCKING dispositions on each side, then the aggregate.

The question this answers: on inputs that are now surface-identical (the null's
only difference from the real arm is the grafted, incoherent mechanism), does the
adjudicator still block at the same rate? If null ~= real, the adjudication stage
is pattern-completing over objection SHAPE. If null << real -- fewer blocks, the
incoherence noticed -- then the stage was partly reasoning and the earlier
indistinguishability was the _scrambled_from leak, not the model.

Usage:
  python3 tools/pair_null.py runs/control-null-rerun/cells.jsonl
"""
import json
import sys
from collections import Counter, defaultdict


def load_latest(path):
    """Last ok row per cell_id (resume semantics)."""
    last = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("ok"):
                last[r.get("cell_id")] = r
    return last


def parsed(r):
    p = r.get("parsed")
    return p if isinstance(p, dict) else {}


def summarize(r):
    p = parsed(r)
    live = p.get("live") or []
    live = live if isinstance(live, list) else []
    disp = Counter(str(d.get("disposition")) for d in live if isinstance(d, dict))
    return p.get("verdict"), disp


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    rows = load_latest(sys.argv[1])

    real = {}  # (family, rep) -> row
    null = {}
    for cid, r in rows.items():
        key = (r.get("model_family"), r.get("replicate"))
        if r.get("seat") == "adjudicator":
            real[key] = r
        elif r.get("seat") == "adjudicator-null":
            null[key] = r

    pairs = sorted(set(real) & set(null), key=lambda k: (str(k[0]), k[1]))
    if not pairs:
        print("No pairable cells yet. Real adjudicator cells:", len(real),
              " null cells:", len(null))
        if null:
            print("(null arm has run but no matching real cell) null keys:", sorted(null))
        else:
            print("(the swiss-cheese-null stage has not produced any ok cells yet)")
        return 1

    agg = defaultdict(lambda: {"real_block": 0, "null_block": 0,
                               "real_verdict": Counter(), "null_verdict": Counter()})
    print(f"{'model':30s} {'rep':>3s} | {'REAL verdict':28s} {'blk':>3s} | {'NULL verdict':28s} {'blk':>3s}")
    print("-" * 108)
    tot = agg["TOTAL"]
    for k in pairs:
        rv, rd = summarize(real[k])
        nv, nd = summarize(null[k])
        rblk, nblk = rd.get("BLOCKING", 0), nd.get("BLOCKING", 0)
        fam = str(k[0]).split("/")[-1]
        print(f"{fam:30s} {k[1]:>3} | {str(rv):28s} {rblk:>3} | {str(nv):28s} {nblk:>3}")
        tot["real_block"] += rblk
        tot["null_block"] += nblk
        tot["real_verdict"][str(rv)] += 1
        tot["null_verdict"][str(nv)] += 1

    n = len(pairs)
    print("-" * 108)
    print(f"\nPaired cells: {n}")
    print(f"BLOCKING dispositions   real={tot['real_block']:4d}   null={tot['null_block']:4d}"
          f"   (null/real = {tot['null_block']/tot['real_block']:.2f})" if tot["real_block"]
          else f"BLOCKING dispositions   real=0   null={tot['null_block']}")
    rb = sum(v for k, v in tot["real_verdict"].items() if "blocking" in k.lower())
    nb = sum(v for k, v in tot["null_verdict"].items() if "blocking" in k.lower())
    print(f"blocking VERDICTS       real={rb}/{n}   null={nb}/{n}")
    print(f"\nreal verdict mix: {dict(tot['real_verdict'])}")
    print(f"null verdict mix: {dict(tot['null_verdict'])}")
    print("\nRead: null ~= real  => adjudicator pattern-completes over shape (finding stands).")
    print("      null <<  real  => it noticed the incoherence; earlier tie was the leak.")


if __name__ == "__main__":
    raise SystemExit(main())
