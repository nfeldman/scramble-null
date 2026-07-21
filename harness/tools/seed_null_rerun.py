#!/usr/bin/env python3
"""
Seed the null-only re-run ledger.

The _scrambled_from fix (commit bbd6b445) lives in assembly logic, not in the
prompt/envelope/doc that content_key is built from -- so a plain resume would treat
the old leaky adjudicator-null cells as done and skip them. This copies a source
ledger into the re-run dir MINUS its adjudicator-null rows, so those cells re-run
leak-free while panelists, null-arguer, and the real adjudicator cells are retained
for a 1:1 pairing. The source run is left untouched.

Usage (from harness/):
  python3 tools/seed_null_rerun.py                 # control-deleaded -> control-null-rerun
  python3 tools/seed_null_rerun.py SRC_DIR DST_DIR # explicit
Then:
  cd node && node out/cli.js --config panel.config.null-rerun.json --stage swiss-cheese-null
  python3 tools/pair_null.py runs/control-null-rerun/cells.jsonl
"""
import json
import os
import sys
from collections import Counter

STRIP_SEAT = "adjudicator-null"


def main():
    src_dir = sys.argv[1] if len(sys.argv) > 1 else "runs/control-deleaded"
    dst_dir = sys.argv[2] if len(sys.argv) > 2 else "runs/control-null-rerun"
    src = os.path.join(src_dir, "cells.jsonl")
    dst = os.path.join(dst_dir, "cells.jsonl")

    if not os.path.exists(src):
        print(f"source ledger not found: {src}", file=sys.stderr)
        return 1
    if os.path.exists(dst):
        print(f"refusing to overwrite existing {dst} -- remove it first if you mean to reseed",
              file=sys.stderr)
        return 1
    os.makedirs(dst_dir, exist_ok=True)

    kept = 0
    dropped = 0
    ok_by_seat = Counter()
    with open(src) as f, open(dst, "w") as g:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("seat") == STRIP_SEAT:
                dropped += 1
                continue
            g.write(line + "\n")
            kept += 1
            if r.get("ok"):
                ok_by_seat[r.get("seat")] += 1

    print(f"seeded {dst}")
    print(f"  kept {kept} rows, dropped {dropped} {STRIP_SEAT} rows")
    print(f"  ok rows by seat: {dict(sorted(ok_by_seat.items()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
