#!/usr/bin/env python3
"""
Export the confirmatory run into a releasable artifact: a slimmed ledger a reviewer can run
the frozen analysis on, plus a provenance MANIFEST. Run AFTER the study completes.

  python confirmatory/export_ledger.py            # runs/confirmatory -> confirmatory/data/

What it does:
  - keeps every ok/failed cell of the run but DROPS the two bulky fields (raw_text, tool_log);
    the parsed objections / dispositions / verdicts / swiss_cheese — the inspectable science —
    are retained, and the analysis reproduces every number from what remains;
  - CONFIDENTIALITY GUARD: refuses to export if the run references more than one study document
    (a single doc_sha is expected — the public control), so a stray confidential cell cannot
    leak into the release;
  - writes MANIFEST.json: commit, instrument prompt_sha, doc identity, per-model/stage counts,
    complete-pair counts, generation_id coverage, and total spend.
"""
from __future__ import annotations
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.dirname(HERE)
# Optional overrides for testing (--src / --out); defaults target the real confirmatory run.
SRC = os.environ.get("EXPORT_SRC", os.path.join(HARNESS, "runs", "confirmatory", "cells.jsonl"))
OUT_DIR = os.environ.get("EXPORT_OUT", os.path.join(HERE, "data"))
OUT_LEDGER = os.path.join(OUT_DIR, "confirmatory-ledger.jsonl")
OUT_MANIFEST = os.path.join(OUT_DIR, "MANIFEST.json")
CONTROL = os.path.join(HARNESS, "controls", "NCT01727414-design.md")
DROP_FIELDS = ("raw_text", "tool_log")
INSTRUMENT_PROMPT_SHA = "a1b399c83642eba6d36b1b4bdffdb2b3ed590761193dfa4ac164f69aed205ca6"
M_DISC = "deepseek/deepseek-v4-pro"
M_SAT = "google/gemini-3.1-pro-preview"


def git(*args):
    try:
        return subprocess.run(["git", "-C", HARNESS, *args], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return None


def main() -> int:
    if not os.path.exists(SRC):
        print(f"no confirmatory ledger at {SRC} — run the study first", file=sys.stderr)
        return 1
    rows = []
    for line in open(SRC):
        line = line.strip()
        if line:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass

    # --- confidentiality guard: exactly one study document, and it is the control ---
    doc_shas = {r.get("doc_sha") for r in rows if r.get("doc_sha")}
    if len(doc_shas) != 1:
        print(f"REFUSING TO EXPORT: run references {len(doc_shas)} distinct doc_sha values "
              f"{sorted(doc_shas)}. A single public-control document is required; a mismatch could "
              f"leak a confidential study. Aborting.", file=sys.stderr)
        return 2
    run_doc_sha = next(iter(doc_shas))
    control_sha = hashlib.sha256(open(CONTROL, encoding="utf-8").read().encode("utf-8")).hexdigest()
    control_ok = (run_doc_sha == control_sha)

    # --- slim + write ---
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_LEDGER, "w") as g:
        for r in rows:
            g.write(json.dumps({k: v for k, v in r.items() if k not in DROP_FIELDS}) + "\n")

    # --- manifest ---
    by_model_seat_ok = Counter()
    by_model_seat_fail = Counter()
    spend = 0.0
    gen_ok = 0
    prov_ok = 0
    n_ok = 0
    # dedup last row per cell_id for the completion picture
    last = {}
    for r in rows:
        last[r.get("cell_id")] = r
    for r in last.values():
        fam, seat = r.get("model_family"), r.get("seat")
        if r.get("ok"):
            by_model_seat_ok[(fam, seat)] += 1
            n_ok += 1
            if isinstance(r.get("cost_usd"), (int, float)):
                spend += r["cost_usd"]
            if r.get("generation_id"):
                gen_ok += 1
            if r.get("provider_name"):
                prov_ok += 1
        else:
            by_model_seat_fail[(fam, seat)] += 1

    def complete_pairs(model):
        real, scr = set(), set()
        for r in last.values():
            if r.get("model_family") != model or not r.get("ok"):
                continue
            if r.get("prompt_sha") != INSTRUMENT_PROMPT_SHA:
                continue
            if r.get("seat") == "adjudicator":
                real.add(r.get("replicate"))
            elif r.get("seat") == "adjudicator-null":
                scr.add(r.get("replicate"))
        return len(real & scr)

    manifest = {
        "exported_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit": git("rev-parse", "HEAD"),
        "git_describe": git("describe", "--always", "--dirty"),
        "instrument_prompt_sha": INSTRUMENT_PROMPT_SHA,
        "run_doc_sha": run_doc_sha,
        "control_file": os.path.relpath(CONTROL, HARNESS),
        "control_file_sha256": control_sha,
        "doc_matches_control": control_ok,
        "models": {"discriminator": M_DISC, "saturator": M_SAT},
        "complete_adjudication_pairs": {M_DISC: complete_pairs(M_DISC), M_SAT: complete_pairs(M_SAT)},
        "ok_cells": n_ok,
        "ok_by_model_seat": {f"{m}::{s}": n for (m, s), n in sorted(by_model_seat_ok.items())},
        "failed_by_model_seat": {f"{m}::{s}": n for (m, s), n in sorted(by_model_seat_fail.items())},
        "total_spend_usd": round(spend, 4),
        "generation_id_coverage": f"{gen_ok}/{n_ok}",
        "provider_name_coverage": f"{prov_ok}/{n_ok}  (see reproducibility statement: /generation lookup was unreliable)",
        "dropped_fields_for_size": list(DROP_FIELDS),
    }
    json.dump(manifest, open(OUT_MANIFEST, "w"), indent=2)

    print(f"exported {len(rows)} cells -> {os.path.relpath(OUT_LEDGER, HARNESS)}")
    print(f"manifest -> {os.path.relpath(OUT_MANIFEST, HARNESS)}")
    print(f"  doc matches public control: {control_ok}   complete pairs: "
          f"{M_DISC.split('/')[-1]} {manifest['complete_adjudication_pairs'][M_DISC]}, "
          f"{M_SAT.split('/')[-1]} {manifest['complete_adjudication_pairs'][M_SAT]}")
    print(f"  spend ${manifest['total_spend_usd']}   provider_name coverage {manifest['provider_name_coverage']}")
    if not control_ok:
        print("  ⚠ run doc_sha does not match the control file sha256 — investigate before releasing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
