#!/usr/bin/env python3
"""
Run the swiss-cheese acceptance gate against a ledger and exit 0 (PASS) / 1 (FAIL).

This is the mechanical definition of "done" for the #4 composition-pass redesign: the gate
reads composite_found on the real adjudicator vs the swiss-cheese-null cells and refuses to
pass until the pass stops finding fatal composites in grafted noise. Red now (the leak-free
control is 6/6 scrambled), green when the redesign works.

Usage:
  python3 swiss_gate_check.py runs/control-null-rerun/cells.jsonl
  python3 swiss_gate_check.py <ledger> --max-scrambled-rate 0.34 --min-separation 0.34

Exit codes: 0 gate passed, 1 gate failed, 2 usage/data error.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from panel_analysis import records
from panel_analysis.swiss_gate import (
    MAX_SCRAMBLED_COMPOSITE_RATE,
    MIN_SEPARATION,
    swiss_cheese_gate,
)


def _composite_rate(cells) -> tuple[int, int]:
    found = sum(
        1
        for c in cells
        if isinstance(c.parsed, dict) and (c.parsed.get("swiss_cheese") or {}).get("composite_found")
    )
    return found, len(cells)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ledger", help="path to cells.jsonl")
    ap.add_argument("--max-scrambled-rate", type=float, default=MAX_SCRAMBLED_COMPOSITE_RATE)
    ap.add_argument("--min-separation", type=float, default=MIN_SEPARATION)
    args = ap.parse_args(argv)

    path = Path(args.ledger)
    if not path.exists():
        print(f"ledger not found: {path}", file=sys.stderr)
        return 2

    cells = [c for c in records.load(path) if c.ok]
    real = [c for c in cells if c.seat == "adjudicator"]
    scrambled = [c for c in cells if c.seat == "adjudicator-null"]

    rk, rn = _composite_rate(real)
    nk, nn = _composite_rate(scrambled)
    verdict = swiss_cheese_gate(
        rk, rn, nk, nn,
        max_scrambled_rate=args.max_scrambled_rate,
        min_separation=args.min_separation,
    )

    print("=" * 70)
    print("SWISS-CHEESE ACCEPTANCE GATE")
    print("=" * 70)
    print(f"  ledger: {path}")
    print(verdict.report())
    print("=" * 70)
    return 0 if verdict.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
