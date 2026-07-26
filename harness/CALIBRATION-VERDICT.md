# Calibration verdict — negative control (NCT01727414, de-leaded arm)

Run completed 2026-07-20 10:09. Analysis: MedCPT cross-encoder matcher, 505 ledger
rows (272 ok / 233 failed — **partial grid; treat rates as directional**), 10 replicates
per cell, four lineages (claude-sonnet-5, deepseek-v4-pro, gemini-3.1-pro, gpt-5.6-luna).
Predictions were recorded before the run (transcript 2026-07-20, "What I actually predict,
stated now so it can be wrong"); scored here against the analysis.

## The pre-registered bar, and the result

Stated before the run: *"near-zero blocks, a swiss-cheese arm that visibly degrades, and
persona_lift that survives contact with model_lift. Two of three would still be informative.
Zero of three means we built a well-instrumented random number generator, and the
instrumentation is what would tell us so."*

**Zero of three.** By its own pre-registered standard, the apparatus in its current state
is a well-instrumented random number generator — and the instrumentation is what says so.
That is a real result: the negative control did its job. A published, funded, completed
trial should not be blockable, and this panel blocks it about half the time.

## Prediction scorecard

| # | Prediction (stated before run) | Result | Verdict |
|---|---|---|---|
| 1 | Block rate at or near zero (the whole point of the control) | Verdict distribution: Underspecified-**blocking** 4/7, Showable-with-repairs 3/7; normalized entropy **0.985**; **146 authority-gate violations** where the adjudicator assigned standing the ledger doesn't support | **FALSIFIED.** Not near-zero; blocking is modal and the distribution is a coin flip. The bar is not a trialist's bar. |
| 2 | Hale executive-function objection dominates (would measure the conspectus, not the panel) | Top recurrence is C005 (unoperationalized I/E judgement) and C008 (blinding-integrity), not a clean Hale-EF cluster | **Not cleanly scorable** from these sections; no dominant EF cluster surfaced. Needs the canonical-objection gloss map to settle. |
| 3 | model_lift > persona_lift (the uncomfortable one — seats are one model in hats) | persona_lift **0.030**, model_lift **0.043** | **CONFIRMED on ordering** — ⚠️ but "both small" is **withdrawn 2026-07-23**: against the instrument's own 0.112 test-retest ceiling these are 27% and 38% of detectable. See correction below. |
| 4 | Swiss-cheese null should collapse (most falsifying section) | real composites 7/7, scrambled 5/7, Fisher **p=0.46** — indistinguishable | **FAILED (did not collapse)** — ✅ **re-confirmed leak-free 2026-07-22 (6/6, p=1.0); see correction below.** |
| 5 | Confidence skews Asserted/Grounded, Demonstrated rare | Distribution skews Grounded/Asserted as expected, **but** the gating rating is unstable: Krippendorff ordinal **α=0.442** (below 0.667) | **PARTIAL / worse than predicted.** "Only Demonstrated may block" is a coin flip wearing a rule; the instability, not the skew, is the finding. |

## What the fixes did

- **Seat-qualified objection IDs are holding.** Objections now appear as `P4::P1-3`, etc.;
  the cross-seat `P1-1` collision that would have validated against the wrong confidence is
  gone. The id-collision fix worked.
- **The precedence hard-coding fix is confirmed necessary in the economics/provenance
  sections** (de-leaded arm ran; no single-study moderator lock-in observed).
- New/again-visible failures that only this real run exposes:
  - **146 authority-gate violations** — "the failure that looks most like diligence."
    The adjudicator repeatedly upgrades UNDERDETERMINED/SURVIVES objections to
    BLOCKING/REPAIRABLE. The one-way authority cap is not holding at the adjudication seat.
  - **48/162 canonical objections are unanchored** to the document (quoted text not found)
    yet sit in the ledger where they can acquire standing — they belong in
    `concerns-I-could-not-anchor` per the panel's own rule.
  - **147 overclaimed sources** — cited as directly-read, never fetched (mostly the control's
    own registry page + one PMC article). `verify_citation` can't see this; the pointer
    resolves and the figure may match, but the claim carries more access than it earned.
  - **Provider provenance lost** (no provider_name recorded) — if these came via OpenRouter,
    provider drift is indistinguishable from sampling variance. Fix before the real run.

## Economics

$61.93 for 272 priced cells. Per-canonical-objection cost spans 5× across lineages
(deepseek $0.063, sonnet $0.336) — but objection count is a denominator, not quality.

## What this means for the bet

The apparatus is not yet a trustworthy instrument for reviewing the real the confidential study design:
by the pre-registered standard it cannot presently tell a sound trial from an unsound one.
This is the negative control working exactly as intended — it caught the problem before any
money or credibility was spent on a real-study verdict. The honest next question is whether
the three failing sections (block calibration, adjudication-stage validity, authority-gate
enforcement) are fixable, or whether AI-panel design review has a ceiling here.

**Do not run the real study through this panel until sections 5, 6, and 8 pass.**
Priority order to make that possible: (1) enforce the one-way authority cap in the
substrate so the 146 violations become impossible, not just counted; (2) move unanchored
objections out of the standing-eligible ledger mechanically; (3) diagnose why the
swiss-cheese arm doesn't degrade — if the adjudicator rationalizes scrambled input, no
amount of gate-tightening upstream saves the verdict.

---

## Correction — 2026-07-22 (swiss-cheese #4, and the authority gate)

Two of the claims above were made on confounded evidence. Full trail:
[`findings/RUNNING-LOG.md`](findings/RUNNING-LOG.md).

**Prediction #4 STANDS — re-confirmed on leak-free inputs.** A `_scrambled_from` blinding
leak was found and fixed (commit `bbd6b445`: the null stamped a tamper marker on every
objection that reached the adjudicator's prompt; `stripInternalFields` now strips it,
mirroring `projectForNullArguer`; regression test added). But the leak was **not** the
cause of #4. Re-running `run_analysis.py` §8 on leak-free inputs gives real
`composite_found` **7/7**, scrambled **6/6**, Fisher **p=1.0** — the composition pass
declares a latent fatal path in **100% of scrambled objection sets**, indistinguishable
from real. `anthropic r4` null has 0 blocking dispositions yet `composite_found=true`: it
manufactures a fatal path from nothing.

An earlier draft of this correction (same day) claimed #4 was "downgraded to open/partial,
story generator withdrawn." **That was wrong** — it scored the fix against BLOCKING
dispositions (`tools/pair_null.py`: 17→10, 0.59×), a *secondary* metric the leak did
inflate, instead of #4's actual `composite_found` endpoint (which went 0.71→**1.00**
leak-free — up, not down). The full trail, including the error, is in
[`findings/RUNNING-LOG.md`](findings/RUNNING-LOG.md). Net: the leak fix made the
experiment cleaner; the adversarial finding is unchanged. #4 is now a **design** problem
(the pass has no way to return `composite_found=false` on incoherent input), not a bug.

**The "146 authority-gate violations" were counted before runtime enforcement.** The gate
is now enforced in the substrate (commit `64a78da6`): in the re-run, openai r5 failed
`AuthorityViolation` persistently because the model kept attempting an inadmissible block
on scrambled input and the gate rejected it. Priority item (1) above is substantially
addressed; the open question is now whether any authority upgrades still slip through,
which the leak-free `run_analysis.py` re-run should re-count.

---

## Correction — 2026-07-23 (test-retest ceiling; the verdict measures the config)

Two headline readings above were wrong. Full trail:
[`findings/SIMPLIFICATION-REVIEW.md`](findings/SIMPLIFICATION-REVIEW.md).

**1. The missing number that governs every other number.** Analysis §2 prints
`same_seat_same_model = 0.112` — the same seat, same model, same document, re-run,
reproduces 11.2% of its own canonical objections. **It appears nowhere else in this
document** (verified). It is the ceiling every lift is measured against: `persona_lift`
0.030 is **27%** of detectable and `model_lift` 0.043 is **38%** — not "both small". The
prediction-#3 gloss that the panel framing "does less work than the design claims" is
withdrawn: at a 0.112 noise floor, *personas are decoration* and *personas work and the
instrument cannot see it* are observationally indistinguishable. Every rate and interval in
this document is computed on a process that does not reproduce itself, and test-retest
belongs at the top of the report rather than buried in §2.

**2. The verdict distribution is not a sampling distribution.** In the real arm the verdict
is a perfect function of the adjudicator's lineage — anthropic 3/3
Showable-with-named-repairs, openai 4/4 Underspecified-blocking, **zero within-lineage
variance in both ledgers**. So "normalized entropy 0.985 — a coin flip" measures the
entropy of a 4:3 vendor mix in a config file, not panel disagreement. `normalized_entropy`
and the pooled block rate are withdrawn as reported statistics; verdicts must be broken out
by lineage. Fisher on the lineage contrast is p=0.029, real but under-powered at n=7.

**3. Prediction #1's severity stands but its subject changes.** "The panel blocks an
accepted trial about half the time" should read: *the OpenAI adjudicator blocks it every
time and the Anthropic adjudicator never does.* That is a sharper and more actionable
finding than a coin flip, and it is testable for ~$9.60 — 13 fully-paid panelist slices
(5/5/5/5 across all four lineages) sit on disk unadjudicated because their null-arguer
cells died on rate limits. Adjudicating them moves the endpoint from 7 cells on 2 lineages
to 20 on 4.

---

## Correction — 2026-07-23b (the lineage claim was an n=7 artifact; endpoint now n=19)

The 13 stranded panelist slices were adjudicated for **$6.64 total** (null-arguer $2.34 +
adjudicator $4.30). The endpoint went from **7 adjudications on 2 lineages to 19 on 4** —
and it falsified the correction written hours earlier the same day.

**"The verdict is a perfect function of adjudicator lineage" is FALSIFIED.** At n=19 there
is within-lineage variance: anthropic returns 2 distinct verdicts across 5 replicates,
deepseek returns 3. The zero-variance pattern was real *of the n=7 data* and did not
generalize. Replicates therefore **do** buy information at the verdict level, contrary to
what the earlier correction implied.

**But the lineage effect is real and large:**

| lineage | blocking | distinct verdicts |
|---|---|---|
| google | **0/5** | 1 |
| anthropic | 1/5 | 2 |
| deepseek | 3/5 | 3 |
| openai | **4/4** | 1 |

Max−min block-rate spread = **1.00**; permutation test over 200k shuffles, **p = 0.018**.
So which vendor sits in the adjudicator chair moves the block rate from 0% to 100% on the
same accepted trial, with the same objections.

**What survives from the earlier correction:** pooling verdicts across lineages remains
indefensible — a pooled "0.42 blocking" averages arms that run 0.00 to 1.00 — and
`normalized_entropy` on the pooled distribution remains a statistic about the config's
vendor mix as much as about the panel. **What is withdrawn:** "perfect function of
lineage", "zero within-lineage variance", and the implication that replicates are wasted.

**Method note, recorded because it is the third correction in one chain.** The n=7 claim
was verified correctly against the data it was derived from, and still failed to
generalize. Confirming a claim on its originating sample is not evidence that it holds —
only new data tests that. The $6.64 that bought the new data was worth more than any
further reasoning over the old.

---

## Correction — 2026-07-23c (the block miscalibration was substantially a rubric artifact, and it is fixable)

Prediction #1 ("block rate near zero") was scored **FALSIFIED** — the panel blocked an
accepted trial ~half the time. A one-clause rubric fix substantially recovers it. Full
trail: [`findings/RUNNING-LOG.md`](findings/RUNNING-LOG.md).

The blocking was decomposed to a **rubric bug**: one vendor graded *document completeness*
(48% of its blocking rationales were "the registry doesn't specify X"), another graded
*design validity*. Adding one clause to the adjudicator prompt — *document silence is not a
design defect; registry underspecification is at most REPAIRABLE, never BLOCKING on the
ground of absence; BLOCKING requires a defect in the design as described* — and re-running
all four lineages:

- **openai 4/4 → 0/3 blocking**, citing the clause in its own expert paragraph (*"the
  registry is not the full protocol"*); anthropic 1/5 → 0/5; deepseek 3/5 → 0/4.
- **The substantive floor-effect objection survived** in every lineage (REPAIRABLE across
  the board; BLOCKING in google/deepseek) — noise removed without gagging signal.
- Pooled block rate **8/19 → 4/17**, and the residual is **one vendor (google) on one
  substantive reason** (the floor effect escalated to `Possibly-vacuous`), not a coin flip.

So #1's severity stands as originally measured, but its **cause** is now known and largely
removable: the miscalibration was a rubric artifact, not an irreducible property of the
apparatus. The residual vendor disagreement is substantive (is the floor effect repairable
or vacuous?) — a genuine trialist judgment the panel now surfaces as contested. This is the
single most encouraging result for the original bet: after one operational-definition fix,
the panel blocks a sound trial far less, and only where a real design question is in play.
