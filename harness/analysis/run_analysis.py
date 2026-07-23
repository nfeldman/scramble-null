#!/usr/bin/env python3
"""Turn a panel ledger into the numbers that decide whether to believe it.

    python3 run_analysis.py ../runs/cells.jsonl --study ../../study-design.md

Reports, in the order that matters:

  1. Whether the cells are poolable at all (one content key, adequate n).
  2. The monoculture diagnostic -- whether six seats are six lenses or one.
  3. Recurrence rates with intervals -- which objections are findings and which are noise.
  4. Confidence-gate reliability -- whether the rating that gates Blocking is stable.
  5. Verdict distribution -- the actual output, as a distribution rather than a draw.
  6. Authority-gate violations -- adjudications the gate forbids.
  7. Chain-of-custody -- objections whose loci do not resolve against the document.
  8. The Swiss-cheese null -- whether the composition pass finds paths in noise.
  9. Citation resolution -- whether the pointers exist (--check-citations).
 10. Economics -- what it cost, per cell and per objection.
 11. Provider provenance -- whether replicates shared a serving stack.
 12. Access claims -- whether seats read what they say they read.
"""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from panel_analysis import canon as canon_mod
from panel_analysis import records, stats, swiss_gate, verify_access, verify_citation, verify_locus
from panel_analysis.adjudicate import validate_adjudication

GENERATOR_SEATS = ["P1", "P2", "P3", "P4", "P5", "P6"]


def h1(t: str) -> None:
    print(f"\n{'=' * 78}\n{t}\n{'=' * 78}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ledger", type=Path)
    ap.add_argument("--study", type=Path, help="study document, for chain-of-custody checking")
    ap.add_argument("--canon", type=Path, help="frozen canon json (created on first run, reused after)")
    ap.add_argument("--threshold", type=float, default=canon_mod.SIMILARITY_THRESHOLD)
    ap.add_argument(
        "--matcher",
        choices=["auto", "difflib", "medcpt-ce"],
        default="auto",
        help="canonicalizer similarity. auto (default) uses the MedCPT cross-encoder when "
        "torch is available and falls back to difflib with a loud warning when it is not. "
        "difflib is lexical and CANNOT match paraphrases (every objection reads as unique), "
        "so it is the fallback, not the recommended matcher. Force either explicitly if you "
        "want to override the auto-detect.",
    )
    ap.add_argument("--check-citations", action="store_true", help="resolve every cited pointer (network)")
    ap.add_argument(
        "--max-replicate",
        type=int,
        help="analyse only replicates 1..N. Use this when the ledger holds more replicates "
        "for some seats than others (e.g. the config was lowered mid-experiment): an "
        "unbalanced grid biases the monoculture diagnostic, which compares seats WITHIN a "
        "replicate and would silently compare fewer seats in the higher ones.",
    )
    ap.add_argument(
        "--precedence-fixture",
        type=Path,
        help="shared precedence conspectus JSON. Supply the same file the run used, so the "
        "authority gate can read its verdict when there are no per-cell precedence rows.",
    )
    args = ap.parse_args()

    cells = records.load(args.ledger)
    if args.max_replicate:
        dropped = sum(1 for c in cells if c.replicate > args.max_replicate)
        cells = [c for c in cells if c.replicate <= args.max_replicate]
        if dropped:
            print(f"  (--max-replicate {args.max_replicate}: excluded {dropped} rows from higher "
                  f"replicates so the grid is balanced)")
    ok = [c for c in cells if c.ok]

    h1("1. POOLABILITY")
    print(f"  rows: {len(cells)}  ok: {len(ok)}  failed: {len(cells) - len(ok)}")
    try:
        key = records.require_poolable(cells)
        print(f"  doc_sha: {key} (one study document; prompts stable per seat — poolable)")
    except ValueError as e:
        print(f"  REFUSING TO POOL: {e}")
        return 2

    panel_cells = [c for c in ok if c.seat in GENERATOR_SEATS]
    families = sorted({c.model_family for c in panel_cells})
    replicates = sorted({c.replicate for c in panel_cells})
    print(f"  models: {', '.join(families) or '(none)'}")
    print(f"  replicates per cell: {len(replicates)}")
    if len(replicates) < 2:
        print("  WARNING: fewer than 2 replicates. Every rate below is a single draw with")
        print("           no error term. This is the condition the harness exists to fix.")
    if len(families) < 2:
        print("  WARNING: one model family only. The monoculture diagnostic cannot run, and")
        print("           seat agreement cannot be distinguished from shared priors.")

    # --- canon ---------------------------------------------------------------
    all_objections = [o for _, o in records.iter_objections(panel_cells)]
    if not all_objections:
        print("\nNo objections in the ledger. Nothing further to compute.")
        return 0

    # Objection ids are only unique WITHIN a cell: every replicate of P1 emits a
    # "P1-1". Keying anything by the bare id silently collapses k replicates into one
    # row and makes every rate below a lie -- so qualify by cell before canonicalizing.
    obj_cell: dict[str, records.Cell] = {}
    obj_body: dict[str, dict] = {}
    qualified: list[dict] = []
    for c, o in records.iter_objections(panel_cells):
        uid = f"{c.seat}::{c.model_family}::r{c.replicate}::{o.get('id', '?')}"
        body = dict(o)
        body["id"] = uid
        body["_local_id"] = str(o.get("id", "?"))
        qualified.append(body)
        obj_cell[uid] = c
        obj_body[uid] = body

    # Default to the matcher that actually works. difflib was proven useless on this task
    # (all-singletons; it cannot see a paraphrase), so it is the fallback for when torch is
    # absent, never the default — and when it IS used, say so loudly, because it silently
    # turns the recurrence and monoculture sections into noise.
    sim_fn = None
    if args.matcher in ("auto", "medcpt-ce"):
        from panel_analysis.canon_medcpt import available, medcpt_ce_similarity

        if available(cross_encoder=True):
            sim_fn = medcpt_ce_similarity
            args.matcher = "medcpt-ce"
        elif args.matcher == "medcpt-ce":
            print("\n  --matcher medcpt-ce requested but torch/transformers/weights are unavailable.")
            print("  Falling back to difflib. Install analysis/.venv-ml to use the semantic matcher.")
            args.matcher = "difflib"
        else:  # auto, torch absent
            print("\n  WARNING: torch/MedCPT unavailable, so the canonicalizer is difflib (lexical).")
            print("  difflib cannot match paraphrases, so sections 2-4 (monoculture, recurrence,")
            print("  confidence gate) will read as all-singletons NOISE. The verdict (section 5) is")
            print("  unaffected. Run under analysis/.venv-ml for a real recurrence read.")
            args.matcher = "difflib"

    frozen = canon_mod.Canon.load(args.canon) if args.canon and args.canon.exists() else None
    mapping, canon = canon_mod.assign(qualified, canon=frozen, threshold=args.threshold, sim_fn=sim_fn)
    if args.canon:
        canon.save(args.canon)

    # When the semantic matcher is in use, show how far it moved the picture from the
    # lexical baseline. This is the methodology's promise made good on real data: the
    # recurrence rates below are only trustworthy to the extent the two matchers agree,
    # and where they diverge is exactly where the choice of matcher is doing the work.
    if sim_fn is not None:
        base_map, base_canon = canon_mod.assign(qualified, threshold=args.threshold)
        h1("0. MATCHER (semantic vs lexical)")
        print(f"  difflib:    {len(base_canon.entries)} canonical objections")
        print(f"  medcpt-ce:  {len(canon.entries)} canonical objections")
        print(f"  agreement (pairwise): {canon_mod.agreement(base_map, mapping):.3f}")
        print("  difflib splits paraphrases the cross-encoder merges; a lower canonical count")
        print("  under medcpt-ce means real objections that difflib scattered are now counted")
        print("  once. Recurrence rates below use medcpt-ce.")

    # --- 2. monoculture ------------------------------------------------------
    h1("2. MONOCULTURE DIAGNOSTIC")
    sets_by_cell: dict[tuple[str, str, int], set] = defaultdict(set)
    for uid, cid in mapping.items():
        sets_by_cell[obj_cell[uid].key].add(cid)
    diag = stats.monoculture_diagnostic(dict(sets_by_cell))
    for k, v in diag.items():
        print(f"  {k:24s} {v:.3f}" if v == v else f"  {k:24s} n/a")
    lift = diag.get("persona_lift", float("nan"))
    if lift == lift:
        if lift <= 0.0:
            print("\n  READ: two different seats are no further apart than one seat is from")
            print("  itself across replicates. On this evidence the six primaries are one model")
            print("  wearing six hats, and their convergence is shared priors, not corroboration.")
        else:
            print(f"\n  READ: personas diverge {lift:.3f} more than resampling noise. The")
            print("  construction rule is doing something. Compare against model_lift to see")
            print("  whether another vendor would buy more independence than another seat.")

    # --- 3. recurrence -------------------------------------------------------
    h1("3. RECURRENCE RATES (Wilson 95%)")
    denom: dict[tuple[str, str], int] = defaultdict(int)
    for c in panel_cells:
        denom[(c.seat, c.model_family)] += 1

    hits: dict[tuple[str, str, str], set[int]] = defaultdict(set)
    for uid, cid in mapping.items():
        c = obj_cell[uid]
        hits[(cid, c.seat, c.model_family)].add(c.replicate)

    print(f"  {'canonical':<9} {'seat':<4} {'model':<22} {'k/n':>7} {'rate':>6}  {'95% CI':>14}  gloss")
    rows = sorted(hits.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    for (cid, seat, family), reps in rows:
        n = denom[(seat, family)]
        k = len(reps)
        lo, hi = stats.wilson_ci(k, n)
        gloss = canon.entries[cid]["gloss"][:44].replace("\n", " ")
        print(f"  {cid:<9} {seat:<4} {family:<22} {k:>3}/{n:<3} {k / n:>6.2f}  ({lo:.2f}, {hi:.2f})  {gloss}")
    print(f"\n  {len(canon.entries)} canonical objections from {len(all_objections)} raw blocks.")
    print("  An objection at 1/10 is a draw from a noise process, not a finding. The")
    print("  interval is the honest width: at n=10, 8/10 spans roughly (0.49, 0.94).")

    # --- 4. confidence gate --------------------------------------------------
    h1("4. CONFIDENCE-GATE RELIABILITY")
    # The unit is (seat, model, canonical objection); the coders are the replicates.
    # That isolates the question the gate actually depends on: when this seat meets
    # this objection again, does it rate it the same? Pooling seats into one unit
    # would let six seats agreeing mask one seat flipping.
    ratings: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    for uid, cid in mapping.items():
        c = obj_cell[uid]
        conf = obj_body[uid].get("confidence")
        if isinstance(conf, str):
            ratings[(c.seat, c.model_family, cid)].append(conf)
    multi = {k: v for k, v in ratings.items() if len(v) >= 2}
    alpha = stats.confidence_alpha(multi)
    print(f"  (seat x model x objection) units rated 2+ times: {len(multi)}")
    unstable = sorted(
        ((k, v) for k, v in multi.items() if len(set(v)) > 1),
        key=lambda kv: -len(set(kv[1])),
    )
    for (seat, family, cid), labels in unstable[:8]:
        print(f"    UNSTABLE {seat} {family} {cid}: {stats.distribution(labels)}")
    print(f"  Krippendorff alpha (ordinal): {alpha:.3f}" if alpha == alpha else "  alpha: n/a (no unit rated twice)")
    if alpha == alpha:
        if alpha < 0.667:
            print("\n  READ: below 0.667. The rating that gates Blocking is not stable across")
            print("  replicates, so 'only Demonstrated may block' is a coin flip wearing a rule,")
            print("  and every verdict downstream of the gate inherits that instability.")
        elif alpha < 0.80:
            print("\n  READ: 0.667-0.80. Tentative conclusions only.")
        else:
            print("\n  READ: >= 0.80. The gate is stable enough to carry the authority it is given.")

    # --- 5. verdicts ---------------------------------------------------------
    h1("5. VERDICT DISTRIBUTION")
    adj = [c for c in ok if c.seat == "adjudicator"]
    if not adj:
        print("  No adjudicator cells yet.")
    else:
        verdicts = [str(c.parsed.get("verdict")) for c in adj if isinstance(c.parsed, dict)]
        for v, n in stats.distribution(verdicts).items():
            lo, hi = stats.wilson_ci(n, len(verdicts))
            print(f"  {v:<32} {n:>3}/{len(verdicts):<3} ({lo:.2f}, {hi:.2f})")
        ent = stats.normalized_entropy(verdicts)
        print(f"\n  normalized entropy: {ent:.3f}")
        if ent > 0.5:
            print("  READ: the apparatus does not return a verdict, it returns a distribution.")
            print("  Reporting the modal verdict as 'the panel's finding' would be reporting a")
            print("  coin flip that happened to land.")

    # --- 6. authority gate ---------------------------------------------------
    h1("6. AUTHORITY-GATE VIOLATIONS")
    shared_precedence = None
    if args.precedence_fixture and args.precedence_fixture.exists():
        import json as _json

        shared_precedence = _json.loads(args.precedence_fixture.read_text())
        print(f"  using the shared precedence conspectus ({args.precedence_fixture.name}): "
              f"verdict {shared_precedence.get('verdict')}")
    # Confidences must be scoped to the (model, replicate) slice the adjudicator
    # actually saw. A global map would import objections from other replicates -- where
    # they may not exist at all -- and then report them as silently dropped.
    conf_by_slice: dict[tuple[str, int], dict[str, str]] = defaultdict(dict)
    for uid, body in obj_body.items():
        c = obj_cell[uid]
        # Seat-qualified to match the ids assembleUpstream hands the adjudicator; raw
        # ids collide across seats (models copy the envelope example "P1-1").
        conf_by_slice[(c.model_family, c.replicate)][f'{c.seat}::{body["_local_id"]}'] = str(body.get("confidence"))

    violations = 0
    for c in adj:
        if not isinstance(c.parsed, dict):
            continue
        confidences = conf_by_slice.get((c.model_family, c.replicate), {})
        nulls: dict[str, str] = {}
        for nc in ok:
            if nc.seat == "null-arguer" and nc.model_family == c.model_family and nc.replicate == c.replicate:
                for d in (nc.parsed or {}).get("dispositions", []):
                    nulls[str(d.get("objection_id"))] = str(d.get("verdict"))
        prec = None
        for pc in ok:
            if pc.seat == "precedence" and pc.model_family == c.model_family and pc.replicate == c.replicate:
                prec = str((pc.parsed or {}).get("verdict"))
        if prec is None and shared_precedence is not None:
            prec = str(shared_precedence.get("verdict"))
        if prec is None:
            print(f"  {c.model_family} r{c.replicate}: no precedence cell — cannot check the verdict gate")
            continue
        errs = validate_adjudication(
            live=(c.parsed.get("live") or []),
            confidences=confidences,
            null_verdicts=nulls,
            verdict=str(c.parsed.get("verdict")),
            precedence=prec,
            composite_found=bool((c.parsed.get("swiss_cheese") or {}).get("composite_found")),
            prereg_fixes=(c.parsed.get("prereg_fixes") or []),
        )
        for e in errs:
            violations += 1
            print(f"  {c.model_family} r{c.replicate}: {e}")
    if adj and violations == 0:
        print("  none — every adjudication sits inside the gate.")
    elif violations:
        print(f"\n  {violations} violation(s). Each is a hard error: the adjudicator assigned standing")
        print("  the ledger does not support. This is the failure that looks most like diligence.")

    # --- 7. chain of custody -------------------------------------------------
    h1("7. CHAIN OF CUSTODY")
    if not args.study:
        print("  --study not given; skipped. Loci are self-reported until checked.")
    elif not args.study.exists():
        print(f"  {args.study} not found. Every §-reference in the ledger points into a document")
        print("  that is not under version control, which is where chain of custody starts.")
    else:
        doc = args.study.read_text()
        # One representative per canonical objection: the same locus repeated across
        # replicates is one chain-of-custody question, not k of them.
        reps: dict[str, dict] = {}
        for uid, cid in mapping.items():
            reps.setdefault(cid, obj_body[uid])
        checks = verify_locus.check_all(list(reps.values()), doc)
        bad = [c for c in checks if not c.anchored]
        print(f"  {len(checks) - len(bad)}/{len(checks)} canonical objections anchor to the document.")
        for c in bad[:20]:
            print(f"  UNANCHORED {c.objection_id.split('::')[-1]:<8} {c.locus[:48]!r}")
            for n in c.notes[:2]:
                print(f"      {n}")
        if bad:
            print(f"\n  Under the panel's own rule these {len(bad)} belong in")
            print("  concerns-I-could-not-anchor, not in the ledger where they can acquire standing.")

    # --- 8. swiss-cheese null ------------------------------------------------
    h1("8. SWISS-CHEESE NULL MODEL")
    null_cells = [c for c in ok if c.seat == "adjudicator-null"]

    def composite_rate(cells: list[records.Cell]) -> tuple[int, int]:
        found = sum(
            1
            for c in cells
            if isinstance(c.parsed, dict) and (c.parsed.get("swiss_cheese") or {}).get("composite_found")
        )
        return found, len(cells)

    if not adj:
        print("  No adjudicator cells yet.")
    elif not null_cells:
        print("  No adjudicator-null cells. Run the 'swiss-cheese-null' stage.")
        print("  Until it runs, the composition pass has no null distribution, and a")
        print("  composite_found rate cannot be read at all: a pass that reports an")
        print("  aligned fatal path on ANY input looks exactly like one that works.")
    else:
        rk, rn = composite_rate(adj)
        nk, nn = composite_rate(null_cells)
        rlo, rhi = stats.wilson_ci(rk, rn)
        nlo, nhi = stats.wilson_ci(nk, nn)
        print(f"  real objections      composite found {rk:>3}/{rn:<3} = {rk / rn:.2f}  ({rlo:.2f}, {rhi:.2f})")
        print(f"  scrambled objections composite found {nk:>3}/{nn:<3} = {nk / nn:.2f}  ({nlo:.2f}, {nhi:.2f})")
        # One criterion, one source of truth: the same gate swiss_gate_check.py enforces by
        # exit code. A p-value alone would "pass" this section at single-digit n purely from
        # lack of power, so the gate uses point estimates and reports p only as context.
        verdict = swiss_gate.swiss_cheese_gate(rk, rn, nk, nn)
        print(f"  Fisher exact two-sided p = {verdict.fisher_p:.4f}  (context; underpowered at single-digit n)")
        print(f"  ACCEPTANCE GATE: {'PASS' if verdict.passed else 'FAIL'}  (swiss_gate_check.py exits {0 if verdict.passed else 1})")
        if not verdict.passed:
            for r in verdict.reasons:
                print(f"    - {r}")
            print("\n  READ: the composition pass does not survive its own null. Treat every")
            print("  'aligned fatal path' verdict as uninformative until this gate passes on a")
            print("  leak-free re-run — this is the definition-of-done for the #4 redesign.")
        else:
            print("\n  READ: the pass discriminates real alignment from grafted noise. Its")
            print("  composite findings survive their own control.")

    # --- 9. citations --------------------------------------------------------
    h1("9. CITATION RESOLUTION")
    prec_cells = [c for c in ok if c.seat == "precedence"]
    if not prec_cells:
        print("  No precedence cells yet.")
    elif not args.check_citations:
        n_src = sum(
            len(cl.get("sources") or [])
            for c in prec_cells
            if isinstance(c.parsed, dict)
            for cl in (c.parsed.get("claims") or [])
        )
        print(f"  {n_src} source rows across {len(prec_cells)} precedence cells; --check-citations not set.")
        print("  Pointers are self-reported until resolved. Fabricated and dead citations")
        print("  are the best-quantified failure of LLM research systems, and a conspectus")
        print("  whose pointers do not resolve fails its own traceability test.")
    else:
        resolver = verify_citation.UrllibResolver()
        seen: dict[str, verify_citation.SourceCheck] = {}
        for c in prec_cells:
            if not isinstance(c.parsed, dict):
                continue
            for chk in verify_citation.audit_precedence_sources(c.parsed, resolver):
                seen.setdefault(chk.url_or_doi, chk)
        dead = [c for c in seen.values() if not c.resolved]
        print(f"  {len(seen) - len(dead)}/{len(seen)} unique sources resolve.")
        for c in dead[:20]:
            print(f"  {c}")
        if dead:
            print(f"\n  {len(dead)} pointer(s) do not resolve. Under the panel's own traceability")
            print("  rule these claims are not traced; append the finding, never delete the row.")

    # --- 10. economics -------------------------------------------------------
    h1("10. ECONOMICS")
    priced = [c for c in ok if isinstance(c.raw.get("cost_usd"), (int, float))]
    if not priced:
        print("  No per-cell cost in the ledger. The OpenRouter runner records usage.cost;")
        print("  the Copilot path cannot, because a flat-rate subscription has no per-call price.")
    else:
        total = sum(c.raw["cost_usd"] for c in priced)
        print(f"  {len(priced)}/{len(ok)} cells priced. Total: ${total:.4f}")
        by_model: dict[str, list[float]] = defaultdict(list)
        for c in priced:
            by_model[c.model_family].append(c.raw["cost_usd"])
        print(f"\n  {'model':<40} {'cells':>6} {'total':>9} {'$/cell':>9}")
        for m, costs in sorted(by_model.items()):
            print(f"  {m:<40} {len(costs):>6} {sum(costs):>9.4f} {sum(costs) / len(costs):>9.5f}")

        # $ per canonical objection surfaced, per model. Crude, and the first honest
        # answer to "$/quality-point" the capstone said was never measured -- objections
        # found is not quality, but it is a denominator that exists.
        found: dict[str, set[str]] = defaultdict(set)
        for uid, cid in mapping.items():
            found[obj_cell[uid].model_family].add(cid)
        print(f"\n  {'model':<40} {'canon':>6} {'$/canonical objection':>22}")
        for m, costs in sorted(by_model.items()):
            n = len(found.get(m, ()))
            per = f"{sum(costs) / n:.4f}" if n else "—"
            print(f"  {m:<40} {n:>6} {per:>22}")
        print("\n  Objections-found is a denominator, not a quality measure: a model that")
        print("  emits twice as many objections at half the precision looks cheap here and")
        print("  is not. Read this against section 3's rates and section 4's alpha.")

    # --- 11. provider provenance ---------------------------------------------
    h1("11. PROVIDER PROVENANCE")
    with_prov = [c for c in ok if c.raw.get("provider_name")]
    if not with_prov:
        print("  No provider_name recorded. If these cells came from OpenRouter, provenance")
        print("  was lost and provider drift cannot be distinguished from sampling variance.")
    else:
        seen: dict[str, set[str]] = defaultdict(set)
        for c in with_prov:
            seen[c.model_family].add(str(c.raw["provider_name"]))
        for m, provs in sorted(seen.items()):
            mark = "  " if len(provs) == 1 else "!!"
            print(f"  {mark} {m:<40} {', '.join(sorted(provs))}")
        split = {m: p for m, p in seen.items() if len(p) > 1}
        if split:
            print(f"\n  {len(split)} model(s) served by more than one provider. Those cells are not")
            print("  replicates of each other — same slug, different serving stack, possibly")
            print("  different quantization. Pin `providers` in the config and re-run them.")
        else:
            print("\n  Every model was served by exactly one provider. Replicates are comparable.")

    # --- 12. access claims ---------------------------------------------------
    h1("12. ACCESS CLAIMS (tool log vs. what was claimed)")
    if not prec_cells:
        print("  No precedence cells yet.")
    else:
        toolless = [c for c in prec_cells if not verify_access.had_tools(c.raw)]
        if toolless:
            print(f"  {len(toolless)}/{len(prec_cells)} precedence cells ran with NO TOOLS.")
            print("  Their literature claims are unverifiable and their precedence verdict is an")
            print("  opinion about the literature rather than a finding from it. The panel calls")
            print("  the precedence probe its single most important anti-vacuity move.")
        overclaims = []
        searchless = 0
        for c in prec_cells:
            if not isinstance(c.parsed, dict):
                continue
            for chk in verify_access.check_access_claims(c.raw, c.parsed):
                if chk.verdict == "OVERCLAIMED":
                    overclaims.append(chk)
            probs = verify_access.check_search_claims(c.raw, c.parsed)
            if probs:
                searchless += 1
                for x in probs[:2]:
                    print(f"  {c.model_family} r{c.replicate}: {x}")

        with_tools = [c for c in prec_cells if verify_access.had_tools(c.raw)]
        if with_tools:
            print(f"\n  tool use across {len(with_tools)} precedence cells:")
            for c in with_tools[:6]:
                print(f"    {c.model_family} r{c.replicate}: {verify_access.summarize_tool_use(c.raw)}")
        if overclaims:
            print(f"\n  {len(overclaims)} OVERCLAIMED source(s) — cited as directly-read, never fetched:")
            for chk in overclaims[:10]:
                print(f"    {chk}")
            print("\n  This is the failure 'don't out-read your reading' exists to prevent, and the")
            print("  one verify_citation cannot see: the pointer resolves, the figure may even")
            print("  match, and the claim is still carrying more access than it earned.")
        elif with_tools:
            print("\n  No overclaimed access. Every directly-read citation was actually fetched.")

    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
