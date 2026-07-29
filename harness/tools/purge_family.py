#!/usr/bin/env python3
"""
Remove every row for one model family from a ledger, so an arm can be re-run clean.

  python3 tools/purge_family.py runs/confirmatory/cells.jsonl deepseek/deepseek-v4-pro

Why a whole-family purge rather than a resume:

  `content_key = sha(doc_sha + prompt.sha + envelope_sha)` does NOT include the objection
  pool, and `Ledger.isDone` skips any row already written `ok`. So resuming an arm that
  lost panelist seats leaves its existing adjudications in place and mixes them with fresh
  ones computed over a DIFFERENT pool. In the 2026-07-29 confirmatory run that would have
  meant 13 pairs adjudicated over 3-4 of 6 seats sitting alongside 91 computed over 6 —
  a difference `paired_d` cannot see, because it checks only that both cells exist and are
  ok. The panel-completeness guard in plan.ts now rejects partial panels at assembly time,
  but a clean arm is cheaper to defend than a filtered one.

Writes a timestamped .bak beside the ledger before touching anything, and prints what it
removed broken down by seat so the deletion is auditable rather than trusted.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from collections import Counter


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    ledger, family = argv[1], argv[2]
    if not os.path.exists(ledger):
        print(f"no ledger at {ledger}", file=sys.stderr)
        return 1

    kept: list[str] = []
    removed_ok: Counter[str] = Counter()
    removed_fail: Counter[str] = Counter()
    malformed = 0

    with open(ledger, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            try:
                r = json.loads(s)
            except json.JSONDecodeError:
                # Preserve anything unparseable rather than silently dropping it.
                kept.append(s)
                malformed += 1
                continue
            if r.get("model_family") == family:
                (removed_ok if r.get("ok") else removed_fail)[r.get("seat", "?")] += 1
            else:
                kept.append(s)

    total = sum(removed_ok.values()) + sum(removed_fail.values())
    if total == 0:
        print(f"no rows for {family} in {ledger} — nothing to do")
        return 0

    bak = f"{ledger}.bak"
    n = 1
    while os.path.exists(bak):
        n += 1
        bak = f"{ledger}.bak{n}"
    shutil.copy2(ledger, bak)

    with open(ledger, "w", encoding="utf-8") as f:
        for s in kept:
            f.write(s + "\n")

    print(f"purged {family} from {ledger}")
    print(f"  backup: {bak}")
    print(f"  removed {total} rows ({sum(removed_ok.values())} ok, {sum(removed_fail.values())} failed)")
    for seat in sorted(set(removed_ok) | set(removed_fail)):
        print(f"    {seat:20s} ok={removed_ok[seat]:4d}  failed={removed_fail[seat]:4d}")
    print(f"  kept {len(kept)} rows" + (f" ({malformed} unparseable, preserved)" if malformed else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
