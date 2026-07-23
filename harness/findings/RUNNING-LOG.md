# Running findings log — negative-control calibration

Chronological working log for the calibration effort against the negative control
(NCT01727414: does ADHD subtype moderate methylphenidate response?). Newest entry
last. The polished conclusion lives in [`../CALIBRATION-VERDICT.md`](../CALIBRATION-VERDICT.md);
this file is the audit trail of how it changed, including where earlier conclusions
were wrong. Every number here is traceable to a ledger under `runs/` (gitignored) or
a commit.

Confidence tags: **Demonstrated** (verified in data/code this session), **Grounded**
(computed but underpowered or partial), **Asserted** (reasoned, not yet measured).

---

## 2026-07-20 — first control run + verdict (leaky)

`CALIBRATION-VERDICT.md` written against the first run. Pre-registered bar was
"near-zero blocks, swiss-cheese collapses, persona_lift survives model_lift"; scored
**zero of three**. Prediction #4 (swiss-cheese) recorded as **FAILED — did not
collapse**, Fisher p=0.46, "the adjudication stage is a story generator."

That run was partial and key-limited (25× HTTP 403) and mixed a stale 10-replicate
trauma-prompt era with the new 5-replicate portable prompt; the doc-version guard
fired 60× refusing to pool them. Treat its rates as directional. **[Demonstrated]**

## 2026-07-21 — prediction re-score against the ledger (dedup by cell_id)

Recomputed current-state from the ledger (last ok row per `cell_id`), which corrects
naive tallies. **[Demonstrated]**

- Run state: panelist 211 ok / 29 fail (P5 31/9, P6 20/20 — both on HTTP 403 key
  limit, structural not transient); adjudicator 14 ok = **7 real + 7 swiss-null**
  (the null seat `adjudicator-null` was being lumped under `adjudicator`); null-arguer
  7 ok; precedence 40 (stale — the fixture skips this stage now).
- Panelist objection counts: n=211, min 2 / median 7 / max 11. **No 40-count
  collision** → the seat-qualified-id fix is holding.
- Confidence mix across 1402 panelist objections: Grounded 804, Demonstrated 409,
  Asserted 156, Speculative 33. **Demonstrated is 29%, not rare** — revises the
  earlier "Demonstrated rare" prediction (falsified).
- Real adjudicator (7 cells): verdicts 3 Showable / 4 Underspecified-blocking;
  dispositions BLOCKING 22, REPAIRABLE-PREREGISTRATION 131, OPEN-QUESTION 82,
  MONITORABLE 2.
- Swiss-null (7 cells, **leaky**): 1 Showable / 6 Underspecified-blocking; BLOCKING
  20, REPAIRABLE 145, OPEN-QUESTION 55, MONITORABLE 7. Near-identical to real →
  this is what "did not collapse" was built on.
- Lineage split noticed: on the real arm **Anthropic barely blocks (0–1), OpenAI
  does all the blocking (2–11)**. "The panel blocks the control" is really "the
  OpenAI adjudicator does." **[Demonstrated]**

## 2026-07-22 — the swiss-cheese verdict was confounded: `_scrambled_from` leak

Reconstructed the exact objection arrays fed to paired real/null adjudicator cells by
calling the harness's own `assembleUpstream` (not re-deriving it). **[Demonstrated]**

**Finding.** The swiss-cheese null grafts each objection's `distortion`+`consequence`
onto a mismatched locus (genuinely destructive — 100% grafted: 48/48, 51/51, 42/42
across the pairs checked) **and stamps `_scrambled_from` on every objection**. Nothing
stripped that field before serialization, so the adjudicator-null's prompt carried a
machine-obvious "this was tampered with" flag on 100% of objections that the real arm
never has. A null the model can detect by a marker instead of by incoherence measures
the marker, not the reasoning — so the 2026-07-20 swiss-cheese comparison was
**confounded**, and #4's "story generator" verdict rested on it.

Contrast with `projectForNullArguer`, which correctly strips `confidence` structurally
for the null-arguer; the same discipline was simply never applied on the
adjudicator-null path.

**Fix — commit `bbd6b445`.** Added `stripInternalFields()` (drops any `_`-prefixed key)
and applied it to the single prompt-serialized copy used by both downstream branches.
`order` and id-qualification still read the full objects; only what reaches the model is
projected. Verified against the control ledger: `_scrambled_from` 48→0 on both arms,
graft intact (still destructive), field sets now byte-identical. New `plan.test.ts` pins
all four properties (suite 44→49) so the leak can't silently reopen. **[Demonstrated]**

**Scaffolding — commit `9c9c7f51`.** `content_key` is unchanged by the fix (it bundles
prompt/envelope/doc, not assembly logic), so a plain resume would treat the leaky null
cells as done. Instead: `tools/seed_null_rerun.py` copies the control ledger minus its
`adjudicator-null` rows into a fresh dir (panelists, null-arguer, and the 7 real
adjudicator cells retained → 1:1 pairing, original run untouched);
`panel.config.null-rerun.json` runs only the `swiss-cheese-null` stage against it;
`tools/pair_null.py` reports the paired BLOCKING counts.

## 2026-07-22 — leak-free swiss-cheese re-run (n=6)

Re-ran only the swiss-cheese-null stage on leak-free inputs. Two rounds: round 1 gave
5 ok + 2 real failures; a retry recovered anthropic r1 (transient `SchemaInvalid`).
Total spend ~$6.63. **[Demonstrated]**

Apples-to-apples on the identical cells (BLOCKING dispositions):

| | BLOCKING | ratio vs real |
|---|---|---|
| real adjudicator | 17 | — |
| **leaky** null (2026-07-20 method) | 17 | **1.00** (perfect tie) |
| **leak-free** null (this re-run) | 10 | **0.59** |

Per-cell (n=6): real 3/6 blocking verdicts, null 5/6. anthropic r1 concordant
`Showable / 0 blocks` — the null was handed scrambled objections and **correctly
declined to block**. Both Anthropic cells that were `Showable` on the real arm flipped
to `Underspecified-blocking` on the scramble; gpt r3 went the wrong way (2→4). Noisy.

**Revised reading of #4.** ⚠️ **WRONG — superseded by the next entry (same day).** The
2026-07-20 tie (17 vs 17, 1.00) was **substantially the leak**. De-leaked, the null
blocks ~41% less than the real arm and on one cell fully saw through the scramble. So the
adjudicator **partially discriminates** coherent from incoherent objections — *not* the
"story generator" the leaky number implied. But it does **not** cleanly collapse either:
it still lands 10 blocks and returns a blocking verdict on 5/6 cells. Honest state:
**partial discrimination, never certifies garbage, noisy, underpowered.** **[Grounded —
n=6, 2 lineages, BLOCKING-disposition metric not the original `composite_found` Fisher
test.]**

Caveat carried forward: this measured BLOCKING dispositions via `pair_null.py`, not the
`composite_found` metric behind #4's Fisher p=0.46. A full re-run through
`run_analysis.py` on leak-free inputs is needed to revise that specific statistic.

**Authority gate is now doing visible work.** openai r5 failed `AuthorityViolation`
twice (persistent across retries): on incoherent input the model repeatedly attempts an
inadmissible block (blocking a non-`Demonstrated` objection) and the runtime gate
(commit `64a78da6`) rejects it. The 2026-07-20 verdict's "146 authority-gate violations"
were counted *before* runtime enforcement; that persistent r5 failure is the enforcement
working. Its *failure* is the datapoint — not retried further. **[Demonstrated]**

## 2026-07-22 (later) — `composite_found` re-analysis REINSTATES #4; I measured the wrong endpoint

Ran `run_analysis.py` section 8 on the leak-free ledger (`.venv-ml`, MedCPT). This is the
metric #4 was actually scored on, and it does **not** rescue the adjudicator. **[Demonstrated]**

```
8. SWISS-CHEESE NULL MODEL
  real objections      composite found  7/7 = 1.00  (0.65, 1.00)
  scrambled objections composite found  6/6 = 1.00  (0.61, 1.00)
  Fisher exact two-sided p = 1.0000
  READ: ... story generator ...
```

**The correction to my correction.** The previous entry announced #4 "partially
discriminates / story generator withdrawn." That was **wrong** — it measured BLOCKING
dispositions via `pair_null.py`, not `composite_found`, which is #4's endpoint. On the
right endpoint, leak-free:

| metric | leaky null | leak-free null | vs real |
|---|---|---|---|
| `composite_found` (#4) | 5/7 = 0.71 | **6/6 = 1.00** | real 7/7; **p=1.0, indistinguishable** |
| BLOCKING dispositions (secondary) | 17 (1.00×) | 10 (0.59×) | real 17 |

The leak moved the **secondary** metric (blocking-disposition count) and never touched
#4's endpoint. Removing it made `composite_found` go **up** (0.71→1.00), not down — the
pass finds a fatal composite *more* readily on clean-but-incoherent input. Smoking gun:
`anthropic r4` null has **0 blocking dispositions yet `composite_found=True`** — it
manufactures a fatal path from nothing.

**So #4 STANDS, leak-free. "Story generator" is reinstated, not withdrawn.** The
`_scrambled_from` leak was a real blinding bug worth fixing (a null must be clean), but it
was never the cause of #4. The composition pass declares a latent fatal path in 100% of
scrambled objection sets — that is the finding, and it survives the fix.

Meta-lesson recorded because it recurred: *I fixed a real confound, then validated the fix
against the wrong endpoint and prematurely announced exoneration.* Same failure shape as
the fixture-only validation bugs earlier in the project. The endpoint a claim is scored on
is part of the claim.

### Still open after this

- **#4 is confirmed, not open** — the fixable question is now a **design** one: the
  composition pass needs to be able to return `composite_found=false` on incoherent input
  (e.g. require the composite to name the specific objections it aligns and have those
  survive a coherence check). That is a redesign, not a bug fix. **A mechanical gate for it
  now exists — see next entry.**
- **Provider provenance is `None` even on the 6 fresh null cells** (not just copied rows):
  the `/generation` lookup is returning null for every cell in this environment. Fixable
  runner bug; needs a keyed call to debug the `/generation` response. Flagged for the next
  keyed run.
- **Authority-gate violations in section 6 are all in the *old* copied real-adjudicator
  cells** (pre-runtime-enforcement, run 2026-07-20). The runtime gate (`64a78da6`) is
  catching new ones (openai r5). A clean adjudicator re-run would clear the stale
  violations from the ledger.
- **Only 2 of 4 lineages** reached the adjudicator; monoculture (#3) and the
  Anthropic-vs-OpenAI split remain under-sampled. Needs a clean full re-run (BYOK now set
  for anthropic/openai; google/deepseek unconfirmed).
- **Contamination** (stale 10-rep cells) remains in `control-deleaded`.

## 2026-07-22 (later) — built the acceptance gate BEFORE the redesign

Rationale: the repo enforces the experiment's methodology in code (schemas, authority
gate, null-model blind) but nothing enforces methodology for changes to the apparatus.
The endpoint error above is what that gap costs. So before redesigning the composition
pass, give the redesign a mechanical definition-of-done. **[Demonstrated]**

- `panel_analysis/swiss_gate.py` — pure `swiss_cheese_gate(real_k, real_n, scrambled_k,
  scrambled_n)`. PASS iff scrambled `composite_found` rate ≤ 0.34 (the pass rarely invents
  a composite in grafted noise) AND real − scrambled separation ≥ 0.34 (it demonstrably
  discriminates). Fisher p is reported for context only, **not** a criterion: at
  single-digit n every test of proportions is underpowered, and a p>0.05 gate would "pass"
  the current 6/6-vs-7/7 disaster purely from lack of power. Thresholds are named, tunable
  constants, not buried magic.
- `tests/test_swiss_gate.py` — 6 unit tests pin the classifier (stay green): the current
  reality (7/7, 6/6) FAILs on both clauses; a working redesign (6/7, 1/6) PASSes; quiet
  -but-undiscriminating and separated-but-over-ceiling both FAIL; no-null-distribution
  never passes. Same split as the authority gate — pure logic tested apart from the runtime.
- `swiss_gate_check.py` — reads a ledger, exit 0/1. **Red now**: on the leak-free ledger
  it exits 1 with "scrambled rate 1.00 exceeds ceiling; separation +0.00." Green is the
  definition-of-done for the #4 redesign.
- `run_analysis.py` §8 now reads its PASS/FAIL from the same `swiss_cheese_gate` function,
  so the human report and the machine gate cannot diverge (they previously used different
  criteria — a p>0.05 READ vs. the point-estimate gate).

Full analysis suite green (155 tests, incl. the 6 new). The gate is the first piece of
enforced methodology for an apparatus change in this project; the #4 redesign is now
defined by turning it green on a leak-free re-run, not by my say-so.
