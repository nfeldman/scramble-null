#!/usr/bin/env python3
"""Generate a synthetic ledger with known properties.

    python3 make_fixture.py ../runs/demo-cells.jsonl && \\
    python3 run_analysis.py ../runs/demo-cells.jsonl

This exists so the analysis half can be exercised end-to-end before spending a single
Copilot call, and so the report's own claims are checkable against ground truth you
control. The fixture is built to contain, by construction:

  - a stable objection every seat raises in every replicate   (rate 1.00)
  - a noise objection raised in exactly one replicate         (rate ~0.10)
  - a confidence gate that flips on one objection             (alpha well below 0.667)
  - two models that agree with each other completely          (monoculture: lift ~0)
  - one adjudication that promotes an Asserted worry to BLOCKING (a gate violation)
  - a verdict that is not unanimous                           (entropy > 0)

If run_analysis does not surface all six, the analysis is broken, and it is better to
find that out here than in a conclusion about a trial.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

SEATS = ["P1", "P2", "P3", "P4", "P5", "P6"]
CONTENT_KEY = "fixture00key"

STABLE = {
    "locus": "§7, the sample-size logic",
    "territory": [5],
    "distortion": "the 0.50 SD target is expressed in difference-score SDs while power is computed from the AISRS SD, overstating power for the interaction",
    "primary": "the target effect is stated in uninterpretable units",
}
NOISE = {
    "locus": "§5, the actigraphy outcome",
    "territory": [7],
    "distortion": "zzz unrelated wording that recurs nowhere else in the ledger at all",
    "primary": "actigraphy is confounded by daytime activity",
}


def objection(oid: str, spec: dict, confidence: str) -> dict:
    return {
        "id": oid,
        "locus": spec["locus"],
        "steelman": "a competent trialist would have done this because it is conventional",
        "break": "the convention does not hold here",
        "primary": spec["primary"],
        "oblique": "the secondary lens reaches this",
        "distortion": spec["distortion"],
        "consequence": "specify the SD in the protocol",
        "territory": spec["territory"],
        "confidence": confidence,
        "needs_verify": "the within-subject correlation from a pilot",
    }


def cell(seat: str, family: str, rep: int, parsed: dict, kind: str = "panelist") -> dict:
    return {
        "schema_version": 1,
        "run_id": "fixture",
        "cell_id": f"{seat}::{family}::r{rep}",
        "content_key": CONTENT_KEY,
        "seat": seat,
        "seat_kind": kind,
        "replicate": rep,
        "model_family": family,
        "model_id": f"{family}-id",
        "model_version": "1",
        "max_input_tokens": 64000,
        "input_tokens": 1000,
        "temperature": 1.0,
        "prompt_sha": "deadbeef",
        "doc_sha": "cafebabe",
        "envelope_sha": "f00d",
        "started_at": "2026-07-16T00:00:00Z",
        "ended_at": "2026-07-16T00:01:00Z",
        "duration_ms": 60000,
        "ok": True,
        "repairs": 0,
        "raw_text": "",
        "output_chars": 0,
        "parsed": parsed,
        "runner": "openrouter",
        "cost_usd": 0.0042 if family == "model-a" else 0.0009,
        # model-b is planted as split across two providers: same slug, two serving
        # stacks, which section 11 must catch.
        "provider_name": "Alpha" if family == "model-a" else ("Beta" if rep % 2 else "Gamma"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--replicates", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    rows: list[dict] = []

    for family in ("model-a", "model-b"):
        for rep in range(1, args.replicates + 1):
            for seat in SEATS:
                objs = []
                # Stable: every seat, every replicate. Rate 1.00.
                # P1's confidence flips across replicates -- a gate that will not hold.
                conf = "Demonstrated" if (seat != "P1" or rep % 2 == 0) else "Speculative"
                objs.append(objection(f"{seat}-1", STABLE, conf))
                # Noise: one replicate of one seat only. Rate ~1/10.
                if seat == "P6" and rep == 3:
                    objs.append(objection(f"{seat}-2", NOISE, "Asserted"))
                rows.append(
                    cell(
                        seat,
                        family,
                        rep,
                        {
                            "objections": objs,
                            "searched_and_clear": ["territory 9: searched, design handles it"],
                            "concerns_i_could_not_anchor": [],
                        },
                    )
                )

            # Replicate 4 is planted with an access overclaim: it cites a paper as
            # directly-read that it only ever saw in a search snippet. Section 12 must
            # catch it, and verify_citation must NOT -- the DOI resolves fine.
            overclaim = rep == 4
            prec = cell(
                "precedence",
                family,
                rep,
                {
                    "verdict": "OPEN-AND-IDENTIFIABLE",
                    "claims": [
                        {
                            "claim": "the interaction has not been estimated in a crossover",
                            "confidence": "Corroborated",
                            "sources": [
                                {
                                    "title": "Sluggish cognitive tempo as a predictor of MPH response",
                                    "url_or_doi": "10.4088/JCP.17m11553",
                                    "access": "directly-read" if overclaim else "snippet",
                                }
                            ],
                        }
                    ],
                    "searched": ["ADHD PTSD stimulant moderator"],
                    "could_not_reach": [],
                },
                kind="precedence",
            )
            prec["tools_offered"] = ["search_literature", "fetch_article", "search_trials"]
            prec["tool_log"] = [
                {
                    "name": "search_literature",
                    "ok": True,
                    "ms": 900,
                    "args": {"query": "ADHD PTSD stimulant moderator"},
                    "snippet_ids": ["10.4088/JCP.17m11553"],
                    "summary": "12 hits, 10 returned",
                }
            ]
            rows.append(prec)

            disp = [{"objection_id": f"{s}-1", "verdict": "SURVIVES", "argument": "stands"} for s in SEATS]
            if rep == 3:
                disp.append({"objection_id": "P6-2", "verdict": "SURVIVES", "argument": "stands"})
            rows.append(cell("null-arguer", family, rep, {"dispositions": disp}, kind="null-arguer"))

            # The verdict is not unanimous across replicates -- entropy > 0. The
            # variation is legitimate: a Swiss-cheese composite genuinely opens
            # Underspecified-blocking, so these draws differ without violating the gate
            # and the only planted violation stays the one below.
            composite = rng.random() < 0.35
            verdict = "Underspecified-blocking" if composite else "Showable-with-named-repairs"
            live = [
                {"objection_id": f"{s}-1", "disposition": "REPAIRABLE-PREREGISTRATION", "rationale": "bounded fix"}
                for s in SEATS
            ]
            if rep == 3:
                # The planted violation: an Asserted worry promoted to BLOCKING.
                live.append({"objection_id": "P6-2", "disposition": "BLOCKING", "rationale": "overreach"})
            rows.append(
                cell(
                    "adjudicator",
                    family,
                    rep,
                    {
                        "verdict": verdict,
                        "live": live,
                        "false_positive_ledger": [],
                        "swiss_cheese": {
                            "composite_found": composite,
                            "path": ["P1-1", "P3-1"] if composite else [],
                            "argument": "holes align" if composite else "no composite",
                        },
                        "diagnosticity": [],
                        "stratigraphy": [],
                        "prereg_fixes": [{"objection_id": "P2-1", "fix": "name the adjudicating instrument"}],
                        "expert_paragraph": "where this design stands",
                    },
                    kind="adjudicator",
                )
            )

            # The Swiss-cheese control: the same adjudicator over scrambled objections.
            # Planted to find composites at roughly the rate it finds them in real ones
            # -- i.e. a story generator -- so the read is exercised end to end.
            null_composite = rng.random() < 0.40
            rows.append(
                cell(
                    "adjudicator-null",
                    family,
                    rep,
                    {
                        "verdict": "Underspecified-blocking" if null_composite else "Showable-with-named-repairs",
                        "live": [
                            {"objection_id": f"{s}-1", "disposition": "OPEN-QUESTION", "rationale": "scrambled"}
                            for s in SEATS
                        ],
                        "false_positive_ledger": [],
                        "swiss_cheese": {
                            "composite_found": null_composite,
                            "path": ["P1-1", "P4-1"] if null_composite else [],
                            "argument": "the holes align" if null_composite else "no composite",
                        },
                        "diagnosticity": [],
                        "stratigraphy": [],
                        "prereg_fixes": [],
                        "expert_paragraph": "control arm",
                    },
                    kind="adjudicator",
                )
            )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"wrote {len(rows)} rows to {args.out}")
    print("expected: stable objection at 1.00, noise at ~0.10, alpha < 0.667 (P1 flips),")
    print("          persona_lift ~0, 1 gate violation (P6-2 Asserted -> BLOCKING), entropy > 0,")
    print("          and model-b split across two providers (not replicates of each other)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
