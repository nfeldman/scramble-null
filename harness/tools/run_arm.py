#!/usr/bin/env python3
"""
Stage sequencer for a study arm, with a viability gate.

WHY THIS IS IN THE REPO. Both bad abort gates in the 2026-07-30 repair lived in throwaway
shell scripts under the session scratchpad. The harness itself has a typecheck, 67 tests, and
guards that throw — none of which reach an ad-hoc driver in /tmp. The orchestration layer was
where the money actually got decided, and it was the one layer with no discipline applied to
it. Putting the sequencer here, with a test, is the substrate fix; rewriting the scratchpad
script was only the instance fix.

WHY A VIABILITY GATE AND NOT A FAILURE RATE. The scratchpad driver aborted when a stage
exceeded a 5% failure rate. The adjudicator stage came in at 12% — 91 of 104 cells succeeded
— and the gate stopped the run before `swiss-cheese-null`, the stage that pairs with those 91.
Net effect: $89 spent, 91 half-pairs, ZERO analysable pairs. Two errors compounded:

  1. It keyed on a RATE, when the question is whether enough cells landed to analyse. A 12%
     failure rate with a 73-pair floor and 104 replicates is not a threat.
  2. It protected against spending on the CHEAPEST remaining stage, after the expensive half
     had already been bought. Aborting late costs more than continuing.

The rule that generalises: **an abort must be justified by the study's own completion
criterion, not by a rate that sounds alarming.** A gate may only stop a run when the run can
no longer clear its floor even if everything remaining succeeds. That is checkable, and it is
the same discipline as the harness's consecutive-failure breaker: measure the thing that ends
the study, not the thing that is easy to count.

  python3 tools/run_arm.py --config node/panel.config.deepseek-repair.json \
      --family deepseek/deepseek-v4-pro --floor 73 --replicates 104
  python3 tools/run_arm.py ... --dry-run     # print the plan and the gate, spend nothing
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.dirname(HERE)
NODE = os.path.join(HARNESS, "node")
DEFAULT_STAGES = ["panelists", "null-arguer", "adjudicator", "swiss-cheese-null"]
# The two seats whose intersection the frozen analysis reads. A gate that strands one of these
# destroys the arm regardless of how many cells landed elsewhere.
PAIR_SEATS = ("adjudicator", "adjudicator-null")


def read_ledger(path: str) -> list[dict]:
    rows = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        rows.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
    except FileNotFoundError:
        pass
    return rows


def pair_state(rows: list[dict], family: str) -> tuple[int, int, int]:
    """(complete pairs, real cells, scramble cells) for one model family."""
    real, scr = set(), set()
    for r in rows:
        if r.get("model_family") != family or not r.get("ok"):
            continue
        if r.get("seat") == PAIR_SEATS[0]:
            real.add(r.get("replicate"))
        elif r.get("seat") == PAIR_SEATS[1]:
            scr.add(r.get("replicate"))
    return len(real & scr), len(real), len(scr)


def viable(rows: list[dict], family: str, floor: int, replicates: int,
           stages_left: list[str]) -> tuple[bool, str]:
    """Can this arm still clear `floor` complete pairs if everything remaining succeeds?

    The ceiling on pairs is the number of replicates that could still end up with BOTH cells.
    A replicate already failed on a pair seat, with that stage finished, can never recover
    within this run — so it is subtracted. Everything else is still reachable.
    """
    pairs, real, scr = pair_state(rows, family)
    done_seats = {s for s in PAIR_SEATS
                  if s not in {"adjudicator" if x == "adjudicator" else "adjudicator-null"
                               for x in stages_left for _ in [0]}}
    # A replicate is unrecoverable only if a pair seat FAILED and that seat will not run again.
    will_run = set()
    if "adjudicator" in stages_left:
        will_run.add("adjudicator")
    if "swiss-cheese-null" in stages_left:
        will_run.add("adjudicator-null")
    dead = set()
    for r in rows:
        if r.get("model_family") != family or r.get("ok"):
            continue
        if r.get("seat") in PAIR_SEATS and r.get("seat") not in will_run:
            dead.add(r.get("replicate"))
    ceiling = replicates - len(dead)
    if ceiling < floor:
        return False, (f"ceiling {ceiling} pairs < floor {floor} "
                       f"({len(dead)} replicates unrecoverable; currently {pairs} pairs)")
    return True, (f"ceiling {ceiling} >= floor {floor} (currently {pairs} pairs, "
                  f"real={real} scramble={scr})")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="path relative to node/, or absolute")
    ap.add_argument("--family", required=True)
    ap.add_argument("--floor", type=int, required=True,
                    help="pre-registered minimum complete pairs")
    ap.add_argument("--replicates", type=int, required=True)
    ap.add_argument("--stages", nargs="*", default=DEFAULT_STAGES)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    cfg_path = a.config if os.path.isabs(a.config) else os.path.join(NODE, os.path.basename(a.config))
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    ledger = os.path.join(NODE, cfg["outputDir"], "cells.jsonl")

    print(f"arm      : {a.family}")
    print(f"config   : {os.path.relpath(cfg_path, HARNESS)}")
    print(f"ledger   : {os.path.relpath(ledger, HARNESS)}")
    print(f"floor    : {a.floor} complete pairs of {a.replicates} replicates")
    print(f"stages   : {' -> '.join(a.stages)}")
    ok, why = viable(read_ledger(ledger), a.family, a.floor, a.replicates, list(a.stages))
    print(f"viability: {'OK' if ok else 'NOT VIABLE'} — {why}")
    if a.dry_run:
        print("\n--dry-run: nothing spent.")
        return 0
    if not ok:
        print("\nRefusing to start: the floor is already unreachable.", file=sys.stderr)
        return 2

    remaining = list(a.stages)
    for stage in a.stages:
        remaining = remaining[1:]
        print(f"\n{'='*62}\n==> stage: {stage}\n{'='*62}")
        subprocess.run(["node", "out/cli.js", "--config", os.path.basename(cfg_path),
                        "--stage", stage], cwd=NODE)
        rows = read_ledger(ledger)
        pairs, real, scr = pair_state(rows, a.family)
        print(f"==> after {stage}: pairs={pairs} real={real} scramble={scr}")
        ok, why = viable(rows, a.family, a.floor, a.replicates, remaining)
        if not ok:
            # The ONLY condition that justifies stopping: the floor is now unreachable even
            # if every remaining cell succeeds. A high failure rate on a survivable stage is
            # not that condition, and treating it as one is what stranded the 2026-07-30 arm.
            print(f"\n!! ABORT — {why}", file=sys.stderr)
            print("!! Cells are resumable; fix the cause and re-run to retry failures.",
                  file=sys.stderr)
            return 1
        print(f"    viability: {why}")

    pairs, real, scr = pair_state(read_ledger(ledger), a.family)
    print(f"\n{'='*62}\n==> FINAL: pairs={pairs} (real={real} scramble={scr}) floor={a.floor}")
    return 0 if pairs >= a.floor else 1


if __name__ == "__main__":
    raise SystemExit(main())
