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

## 2026-07-23 — why the vendors disagree: it is a rubric bug, not a capability ceiling

Asked the obvious question nobody had asked: *what reasons did each vendor actually give?*
Quantified over all 19 adjudications. **[Demonstrated]**

| vendor | BLOCKING dispositions | of which "the document doesn't say" |
|---|---|---|
| openai | 21 | **48%** |
| google | 32 | **3%** |
| deepseek | 13 | 15% |
| anthropic | 1 | 0% |

**The paradox that explains the split.** Google assigned *more* blocking dispositions than
OpenAI (32 vs 21) and still returned the permissive verdict 5/5. So this was never "Google
is lenient" — Google thinks *more* is wrong. The two vendors are grading **different
objects**:

- **OpenAI blocks on missing information**: no operational adverse-event definitions or
  stopping criteria, no interaction-specific power justification, doses "not quantitatively
  specified", no crossover estimand / analysis population / carryover handling, no ITT
  population documented.
- **Google blocks on a structural property of the design**: the 18-item total score
  "mathematically bounds the PIT group's capacity for reduction… structurally confounding
  the primary interaction" — the trial "chemically guarantees a pseudo-confirmation." It
  then judged this fatal-but-repairable-before-enrollment → `Showable-with-named-repairs`.

**The part that is not a judgment call.** The control document's provenance header states:
*"absence from the registry is not absence from the protocol, and the two must not be
confused,"* and §12 enumerates every silence (no sample-size calculation, no DSMB, no
stopping rules, no AE definitions). **OpenAI blocked on the items in that list.** Nearly
half its blocking rationales are the exact confusion the document warned against — grading
a registry summary as though missing detail were missing design.

**Revision to the earlier framing.** "The panel has no bar, it has whatever bar its vendor
has" was too fatalistic. The decomposition is: (1) one vendor grades document completeness,
the other grades design validity — different objects, not different thresholds; (2) the
verdict labels have **no operational definition**, so each vendor supplies its own
(`Showable-with-named-repairs` = "fatal but repairable pre-enrollment" for Google;
`Underspecified-blocking` = "the document omits things" for OpenAI). Both readings are
defensible from the prompt.

**Both are specification bugs, not capability ceilings.** A rubric clause — *underspecification
in a registry record is not a blocking finding; blocking requires a defect in the design as
described* — would plausibly collapse most of the vendor spread. Testable against the 19
adjudications we now have, for a few dollars. This is the most tractable open lead in the
project.

Note: Google's floor-effect block is canonical objection C001/C033 — independently the
strongest objection in the pool, reached from the other direction.

**Confound not yet controlled:** each adjudicator pools objections from *its own vendor's*
panelists, so evidence and judge vary together. The clean test is a cross-over — give one
vendor's adjudicator the other's objection pool. ~$1–2.

## 2026-07-23 — control-set research: retraction is the wrong ground truth

Searched for a graded control set (the project has only ever measured false alarms; it has
never asked whether the panel can *find* real flaws). **[Demonstrated for the negative
result; Grounded for the recommendations]**

- **Retraction ≠ design flaw.** 37 retracted ADHD publications in PubMed; the sampled ones
  are paper-mill/fraud retractions (duplicate publication, fabricated meta-analyses,
  Hindawi-era junk), not trials retracted for design defects a prospective reviewer should
  catch. Retraction indexes misconduct, not design quality — so it cannot supply positive-
  control ground truth.
- **Positive-control candidate: Study 329.** The RIAT reanalysis (Le Noury et al., BMJ 2015,
  doi:10.1136/bmj.h4320) of SmithKline Beecham's paroxetine/imipramine adolescent depression
  trial found neither drug efficacious on any prespecified primary or secondary outcome, with
  increased harms — against published claims of efficacy. Documented, accepted, in-domain
  (adolescent psychiatry, rating-scale outcomes, n=275, 12 sites). The abstract records that
  **no adverse-event coding dictionary was prespecified** — a prospectively visible design
  defect a good reviewer should flag.
- **Better ground truth than my own taste: Cochrane risk-of-bias tables.** Picking a
  "well-designed study" by my judgment substitutes a non-expert's taste for the thing being
  measured. Cochrane reviews rate each included trial per domain (sequence generation,
  allocation concealment, blinding, incomplete outcome data, selective reporting). A
  methylphenidate-for-ADHD Cochrane review exists **and the panel already cited it**
  (C037 quotes PMC10042435 on de-blinding). Its RoB table supplies a graded, expert-assigned,
  in-domain ladder: low-risk trials as negative controls, high-risk as positive controls.
- **Domain match is a hard constraint.** The six seats are ADHD/child-psychiatry/psychometrics
  specialists; a landmark cardiology trial would fail for reasons unrelated to the instrument.
- **No trial is objection-free.** The negative control's pass criterion must be "does not
  issue a BLOCKING verdict", never "finds nothing".

## 2026-07-23 — rubric-clause test: the clause works on the pivotal vendor, and the gate caught its bug

Added one clause to the adjudicator prompt — *document silence is not a design defect;
registry underspecification is at most REPAIRABLE, never BLOCKING on the ground of absence;
BLOCKING requires a defect in the design as described*. Only the adjudicator `prompt.sha`
changed (P1–P6/null-arguer/precedence byte-identical, reused from a seeded ledger). Ran the
adjudicator stage over the same 19 slices. **[Demonstrated for openai/anthropic; incomplete
for google/deepseek]**

**Partial run** — OpenRouter prepaid balance exhausted mid-run (HTTP 402; usage $14.99).
Landed: anthropic 5/5, google 2/5. openai 0 landed (3 gate-rejected, 2 out of credit);
deepseek 0 (all 402). BYOK covered anthropic; the non-BYOK vendors (google/deepseek) and the
per-call fee need OpenRouter credit that is gone.

**But the pivotal result is in hand, from the failed cells' attempted output.** Before the
clause openai was **4/4 Underspecified-blocking, 21 BLOCKING dispositions**. Under the clause,
every openai cell that returned a response:

| cell | attempted verdict | BLOCKING |
|---|---|---|
| openai r1 | Showable-with-named-repairs | 0 |
| openai r2 | Showable-with-named-repairs | 0 |
| openai r3 | **Showable** | 0 |

**The clause eliminated openai's blocking entirely** — 4/4 → 0, permissive verdicts, one even
the maximally-permissive `Showable`. anthropic's single block also dropped (1/5 → 0/5). This
is the hypothesis confirmed on the vendor where it mattered: the vendor spread was a **rubric
bug**, and an operational-definition clause collapses it.

**Why those openai cells still FAILED (and it is a good failure).** The gate rejected them
after 2 repairs: openai downgraded its silence-blocks to **30 REPAIRABLE-PREREGISTRATION**
dispositions, but the authority gate forbids REPAIRABLE for objections the Null-Arguer left
UNDERDETERMINED (only OPEN-QUESTION is admissible). The clause said "downgrade to REPAIRABLE"
without qualifying "where the gate permits." So:

1. **The clause is directionally right and incompletely specified** — fixed by adding one
   sentence: the downgrade must respect the gate (UNDERDETERMINED → OPEN-QUESTION, not
   REPAIRABLE). Amendment made in `adversarial-design-review-panel-rubric.md`; not yet re-run.
2. **The authority gate did exactly its job** — it caught an inadmissible adjudication that a
   prompt change induced, and refused to record it, rather than counting it after the fact.
   This is GP10 / substrate-enforcement working: the one component this project most trusts,
   catching the second-order effect of a change to another component.

**Net.** The most tractable open lead resolved in the intended direction: the vendor
disagreement is a rubric artifact, removable by an operational-definition clause, and the
clause + gate interaction is itself now specified. Completing google/deepseek (to confirm the
substantive floor-effect block *survives* the clause — the check that it removes noise without
blunting the instrument) needs OpenRouter credit. Google's early signal is ambiguous at n=2
(0/5 → one Possibly-vacuous, one Showable-with-repairs).

## 2026-07-23 — rubric-clause test COMPLETE (v2, all 4 lineages): artifact removed, real disagreement revealed

Fixed the clause's gate-interaction bug (downgrade must respect the authority gate:
UNDERDETERMINED → OPEN-QUESTION, not REPAIRABLE) and re-ran the full adjudicator stage
under the corrected clause once credit was restored. 17/20 landed, $6.43. Compared to the
pre-clause control (control-deleaded) on the same objection pools. **[Demonstrated]**

**The gate-compat fix worked, partially.** openai went from **0 landing** under clause-v1
(all AuthorityViolation/402) to **3/5** under v2. Two openai cells still fail
AuthorityViolation — the fix helped but did not fully close the over-assignment of
REPAIRABLE. Partial, not complete.

**Per-lineage verdicts, before → after the clause:**

| lineage | before (block/n) | after | after verdicts |
|---|---|---|---|
| openai | 4/4 | **0/3** | 2 Showable-with-repairs, 1 Showable |
| anthropic | 1/5 | **0/5** | 5 Showable-with-repairs |
| deepseek | 3/5 | **0/4** | 3 Showable-with-repairs, 1 Showable |
| google | 0/5 | **4/5** | 4 Possibly-vacuous, 1 Showable-with-repairs |
| pooled | 8/19 | **4/17** | block-rate spread 1.00 → 0.80 |

**1. The clause worked, and the models say so in their own words.** openai — which was 4/4
blocking on document-silence items (adverse-event definitions, power, doses) — now writes:
*"None is demonstrated to make the trial irreparably uninterpretable because the registry
is not the full protocol and the Null-Arguer left the most load-bearing details
underdetermined."* It cites the clause's logic directly. anthropic: *"every genuinely
Demonstrated concern turned out to rest on registry silence… and per the silence rule that
caps at OPEN-QUESTION, not Blocking."* The silence-blocking artifact is gone, confirmed in
the reasoning, not just the counts.

**2. The substantive signal survived, undiminished.** Every vendor still flags the
floor-effect objection (C001/C033): the 18-item total score mechanically caps the PIT
group's achievable improvement. It is kept as REPAIRABLE-PREREGISTRATION across all four
lineages (anthropic 33, deepseek 6, openai 3, google 3), and BLOCKING by google (11) and
deepseek (3). The clause removed the noise without gagging the finding — the asymmetric
outcome the test was designed to check.

**3. My prediction was WRONG, informatively.** I predicted the spread would collapse toward
0.2–0.4. It stayed 0.80 — but the *composition* inverted. Before: openai blocked on
document silence (artifact), google didn't block at all. After: nobody blocks on silence,
and **google escalates the floor effect from repairable to `Possibly-vacuous`** — the lone
blocker, for a substantive reason. Removing the rubric artifact did not produce consensus;
it **revealed a genuine disagreement the artifact had masked.**

**4. The residual disagreement is real and legible — repairable vs vacuous.** Same
objection, opposite calls:
- **google (Possibly-vacuous):** the 18-item total *"mathematically bounds the PIT group's
  maximum conceivable capacity for numerical reduction… structurally guarantees the
  appearance of a diminished response"* — uninterpretable as described.
- **anthropic/openai/deepseek (Showable-with-repairs):** the same floor effect is real but
  *fixable before recruitment* (pre-specify the inattention subscale as primary).

That is a genuine trialist judgment call — is a primary-outcome floor effect a
pre-registration fix or a fatal-as-described flaw? — not a rubric artifact. Arguably google
over-escalates (the objection's own fix is to change the primary outcome, i.e. it *is*
repairable), but the argument that the design *as described* is vacuous is defensible.

**5. Calibration materially improved.** The accepted negative-control trial went from **8/19
blocked** (modal, driven by document-silence artifacts, entropy ~0.985 "coin flip") to
**4/17 blocked by a single vendor on a single substantive reason.** That is much closer to
how a real reviewer treats a sound trial with one genuinely-contested design choice: flag
the contested point, don't paper it over. The honest deliverable the project kept pointing
to — a contested objection list for a human trialist — now has a concrete contested point:
*the floor effect, repairable or vacuous?*

**Caveats:** small n (3–5/lineage); openai 2/5 still AuthorityViolation (gate-compat fix
partial); google's Possibly-vacuous may be an over-call. None of these touch the core
result: the silence artifact is removed and the substantive signal is preserved.

## 2026-07-23 — revalidation: the generalized (§-free) clause reproduces the result; §12 was not load-bearing

Promoting the clause into the de-leaded arm forced dropping its "§12" pointer (the arm's
no-section-pointer invariant), and I then unified it as one general clause in the leaded
source flowing to both arms. That is a wording change from the validated §12 version, so I
re-ran the negative control under the general clause. 16/20 landed, ~$4. **[Demonstrated]**

| lineage | pre-clause | §12 clause (rubric) | **general clause (this run)** |
|---|---|---|---|
| openai | 4/4 | 0/3 | **0/1** (3 AuthorityViolation-failed) |
| anthropic | 1/5 | 0/5 | **0/5** |
| deepseek | 3/5 | 0/4 | **0/5** |
| google | 0/5 | 4/5 | **4/5** (Possibly-vacuous) |
| pooled | 8/19 | 4/17 | **4/16** |

**The general clause reproduces the §12 version.** Same structure: silence-blocking
eliminated (anthropic/deepseek/openai → 0), the substantive floor-effect objection
preserved in every lineage (google BLOCKING 16 + REPAIRABLE 3; anthropic REPAIRABLE 22;
deepseek REPAIRABLE 11 + BLOCKING 7; openai kept it OPEN-QUESTION), and google alone
escalates the floor effect to `Possibly-vacuous`. Pooled 4/16 ≈ 4/17.

**So the "§12" pointer was NOT load-bearing** — the concern I raised when the invariant
forced me to drop it is answered. The *principle* (unstated → at most REPAIRABLE; BLOCKING
needs a defect as described) carries the effect; the section pointer added nothing. The
promoted/unified clause is validated-equivalent to the tested one, and the leaded arm now
carries the same clause.

**Remaining wart (pre-existing, not caused by the clause):** openai still throws
`AuthorityViolation` — 4/5 cells this run (only 1 landed). The clause tells the model to
downgrade silence-blocks respecting the gate, but openai does not fully comply, and the
runtime gate rejects the result rather than record it. This is the project's own thesis
again — the prompt instruction does not reliably control; the substrate gate does — but it
costs openai's landing rate. Landing those cells needs the gate to *auto-repair* an
inadmissible disposition (downgrade it) instead of failing the cell, which is a separate
design change, not a wording fix.

## 2026-07-23 — gate auto-repair: lands standing-violation cells, keeps failing fabrications

Made the authority gate auto-repair instead of failing the cell (commit `f0cd33ca`).
`repairAdjudication` runs as a last resort after the model's re-prompt attempts fail:
caps each over-claimed disposition to the highest-standing admissible value, restores any
survived objection the adjudicator dropped as OPEN-QUESTION, drops weak prereg fixes, and
re-caps the verdict. Every coercion is recorded in `gate_repairs`; `raw_text` is preserved.

**Diagnosis correction.** Last turn I said openai's AuthorityViolations were disposition
over-claims. Replaying the actual failed cells showed the opposite dominant mode: openai
**dropped survived objections** ("missing from the live ledger"). repair handles both.

**Boundary, held on purpose.** repair fixes *standing* (over-claim, silent drop), not
*referential integrity*. Offline replay of the 10 real AuthorityViolation cells: **7 land**
(standing repaired), **3 correctly still fail** — hallucinated objection id, an objection
the Null-Arguer never dispositioned, a prereg fix citing a nonexistent objection. A model
inventing ids is a real failure the gate should keep surfacing. **[Demonstrated]**

**Confirmed live.** Retried the 4 failed control-revalidate cells (content_key unchanged —
only failures retry, $2.31). openai landing **1/5 → 3/5**, total **18/20**. `openai r4`
landed carrying `gate_repairs={restored_objection: 3}` — the missing-objection mode,
repaired and auditable. The 2 still failing hallucinated ids on their fresh samples,
consistent with the boundary. **[Demonstrated]**

Runner-side only (cli.ts write point + gate.ts); the admissibleDispositions/admissibleVerdicts
parity surface is untouched, so the Python↔TS golden is unchanged. 57 TS tests (+6).

## 2026-07-26 — swiss-cheese-null under the fully-fixed instrument: #4 is now MODEL-DEPENDENT

Ran the swiss-cheese-null arm with every fix applied (composite_found severed from the
verdict, silence clause, auto-repair), paired 1:1 against the real adjudicator cells in
control-revalidate. 19/20 landed, ~$4. Two metrics tell two stories. **[Demonstrated]**

**1. Verdict/blocking metric is CONFOUNDED — real 31 vs scrambled 32 BLOCKING, identical
verdict mix.** I should have foreseen this: the scramble grafts `distortion`+`consequence`
but *preserves* `confidence`, `null_verdict`, `locus`, `break` — the exact fields the
disposition and verdict depend on. So the verdict cannot discriminate scrambled from real
*by construction*. `pair_null.py`'s tie is a property of the null design, not evidence about
the adjudicator. The swiss-cheese null cleanly tests only the composition pass, not the
disposition/verdict layer.

**2. composite_found — the metric the scramble actually corrupts — is no longer saturated,
and discrimination is lineage-split:**

| lineage | real | scrambled |
|---|---|---|
| deepseek | 3/5 | 1/5 |
| anthropic | 4/5 | 3/5 |
| openai | 0/3 | 0/4 |
| google | **5/5** | **5/5** |
| pooled | 12/18 = 0.67 | 9/19 = 0.47 (Fisher p=0.32, NS) |

Pre-fix this metric was **100%/100%** (real/scrambled) on the 2 lineages then measured. Now:
- **deepseek discriminates** (0.6 vs 0.2) — the composition pass reads coherence on this lineage.
- **anthropic weakly** (0.8 vs 0.6).
- **openai abstains** — declares no composite at all (0/0), so it can't false-positive but
  isn't "reading" either; a spillover of the silence clause's don't-reach discipline
  (pre-fix openai *did* declare composites).
- **google is unchanged — a pure story-generator: composite_found in 100% of DELIBERATELY
  INCOHERENT objection sets, same as real.** #4's failure is fully intact on this lineage.

**Revised #4 verdict: not "story generator" universally (that was the 2-lineage pre-fix
read), and not "fixed" — MODEL-DEPENDENT.** Whether the composition pass can tell coherent
from incoherent is a property of the base model, not the apparatus: deepseek reads it,
google manufactures a fatal path in pure noise every time, openai opts out. Pooled it now
points the right way (real > scrambled) where before it was tied at ceiling, but at n~18 the
gap is not significant. This is the same lineage-determinism the project keeps finding —
the apparatus inherits the model's disposition, here on the deepest question (does it reason
over content or complete over shape).

**Consequence for the design.** Severing composite_found from the verdict was doubly right:
the pass is unreliable in a way that *depends on which vendor runs it*, so it must never
gate a verdict. And "fix the composition pass" is not a single fix — on google it is
fundamentally broken; on deepseek it largely works. Auto-repair also fired on the scrambled
arm (restored_objection ×6 across 2 cells): handed incoherent objections, models drop
survived ones too, and the gate now restores rather than loses them.

**Open:** the composite_found gap is underpowered (p=0.32). Confirming that deepseek/anthropic
genuinely discriminate while google does not would need ~5x the replicates — but the
per-lineage split (deepseek 0.2 scrambled vs google 1.0 scrambled) is already a 5x spread
that is unlikely to be pure noise.
