# Project simplification review — 2026-07-23

Three divergent reviewers (delete-first / measurement-first / rebuild-from-scratch, varied
model and lens) plus an adversarial synthesizer. Workflow `wf_e76fa6b4-937`; 4 agents,
631k subagent tokens, ~25 min, $0 API spend (Claude Code subagents).

**Method caveat, stated up front:** this arm ran at r=1 with no cheap comparator, so it
licenses **no lift or allocation statistic**. What it does license are deterministic claims
recomputed from the ledger — and every claim below was re-verified independently against
disk before being recorded here.

---

## The two findings that change headline conclusions

### 1. The instrument reproduces 11% of its own objections. Everything downstream sits on that.

`same_seat_same_model = 0.112` — the same seat, same model, same document, re-run,
reproduces 11.2% of its own canonical objections. **This number is printed in analysis §2
and appears nowhere in `CALIBRATION-VERDICT.md`** (verified: 0 matches). It is the ceiling
every other lift is measured against:

| statistic | value | as % of the 0.112 ceiling |
|---|---|---|
| `same_seat_same_model` (test-retest) | 0.112 | — (the ceiling) |
| `diff_seat_same_model` | 0.082 | 73% |
| `same_seat_diff_model` | 0.069 | 62% |
| **`persona_lift`** | **0.030** | **27%** |
| **`model_lift`** | **0.043** | **38%** |

**This inverts the "personas are theater" reading**, including the prediction the
orchestrator recorded before this review. `persona_lift = 0.030` is not a near-zero effect;
it is 27% of the maximum the instrument could possibly detect. At a noise floor of 0.112,
*"personas are decoration"* and *"personas work and the instrument cannot see it"* are
**observationally indistinguishable** — and the cut is irreversible in the direction that
matters. Once six seats become one checklist the question can never be reopened, and the
resulting instrument is cheaper, cleaner, and equally unable to say whether it works.

The deeper consequence: every rate, Wilson interval, and lift in the project is computed on
a process that does not reproduce itself. Test-retest reliability belongs at the **top** of
the report, governing everything below it.

### 2. The verdict is a perfect function of the adjudicator's lineage, not a sampling distribution

Verified independently in **both** ledgers, zero within-lineage variance in either:

| lineage | n | verdicts |
|---|---|---|
| anthropic | 3 | Showable-with-named-repairs ×3 |
| openai | 4 | Underspecified-blocking ×4 |

So **"normalized entropy 0.985 — a coin flip"** is not a measure of panel disagreement. It
is the entropy of a 4:3 vendor mix in a config file. The pooled block rate and
`normalized_entropy` should be withdrawn as reported statistics; verdicts must be broken
out by lineage and never pooled. (Fisher exact on the lineage contrast: p = 0.029 — real,
but at n=7 it needs the stranded slices below before it can be called general.)

---

## The sharpest cut: two tokens, and it retires the #4 redesign as a blocker

`harness/node/src/gate.ts:80` and `harness/analysis/panel_analysis/adjudicate.py:115`:

```
const blocking = dispositions.includes('BLOCKING') || compositeFound;
blocking = Disposition.BLOCKING in dispositions or composite_found
```

`composite_found` can independently open the blocking verdict set — a documented bypass of
the authority gate, whose entire purpose is that standing never exceeds what the ledger
supports. Replayed over all 13 adjudications in both ledgers, the clause changed the
admissible set in **exactly 3 cells — all three in the scrambled-noise arm, 0 of 7 in the
real arm.** It has never once been exercised by real data. Deleting it makes the
pathological cell (0 blocking dispositions, `composite_found=true`, blocking verdict)
**structurally impossible**, which is what the 263k-token redesign round failed to achieve
by other means.

**Important nuance the reviewers did not state and the orchestrator must not elide:**
cutting the clause severs `composite_found` from *standing*; it does **not** make the
composition pass truthful. `composite_found` remains 1.00 on scrambled input, so
`swiss_gate_check.py` **stays red** — and that is correct. It should stay red until someone
earns green. What changes is that the composition pass can no longer manufacture a blocking
verdict while it is broken, so the redesign stops gating everything else.

---

## Highest-value purchase available: ~$9.60, and it is not a new run

**20 of 40 slices in `control-deleaded` have all six panelists ok — evenly split 5/5/5/5
across anthropic, openai, google and deepseek, all on one `doc_sha`. Thirteen have no
adjudication**, all 13 also missing their null-arguer (google ×5, deepseek ×5, anthropic
×2, openai ×1). Proximate cause: null-arguer cells died on rate limits, after which the
adjudicator failed with `No null-arguer row`.

Re-running only the null-arguer and adjudicator stages over those 13 slices — 26 cells at
the observed ~$0.37 — moves the endpoint from **7 adjudications on 2 lineages to 20 on 4**,
for ~15% of one control run's cost. It is the only purchase that can establish whether
"the verdict is a function of the vendor in the adjudicator chair" is a general property or
a 4:3 accident. **Nothing else is worth doing first.** Verified against disk.

Second-best purchase (~$4.40, 12 cells): the **Null-Arguer determines 47% of dispositions**
(139/315 UNDERDETERMINED + 9 DEFEATED) entirely independent of the confidence rating, and
its reliability has **never been measured**. Run it twice per slice and compute the ordinal
alpha already implemented for confidence. That is the difference between "one of the gate's
two inputs is a coin flip" and "the gate is a coin flip."

---

## Cuts endorsed by the synthesizer (verified, no measurement lost)

| cut | evidence | destroys |
|---|---|---|
| `\|\| compositeFound` in the gate (both impls) | see above | a design claim never exercised on real data |
| `diagnosticity` + `stratigraphy` passes | no consumer anywhere under `analysis/`; 24.5% of adjudicator output by character | nothing measured — two unanalysed siblings of the pass that failed its own null |
| `false_positive_ledger` | no reader; 5.1% of output; counts don't reconcile with the Null-Arguer's 9 DEFEATED | nothing |
| `extension.ts` + `runner.ts` + `models.ts` (VS Code/Copilot runner) | **0 of 985 ledger rows** used it; it imports nothing from `tools.ts` and omits the `precedenceFixture` arg, so it would throw on every current config | a second divergent implementation of the experiment |
| the precedence **stage** (keep the fixture) | $13.00 of $61.93 (21%) went to 40 cells that `resolvePrecedence` now ignores | nothing — it is already half-deleted, and billed as a measurement while used as a constant |

Cutting the first three removes ~29.7% of adjudicator output tokens with zero loss of any
measured quantity.

## Cuts the synthesizer REFUSED, and why

- **Delete the swiss-cheese pass + null + gate** (proposed by two reviewers, high
  confidence). Refused: this removes the only enforced definition-of-done in the repo and
  converts the project's loudest measured failure into an absence nobody has to explain.
  `swiss_gate_check.py` exiting 1 is a fact that cannot be argued with; so is a deleted
  module. The two-token gate-clause cut gets the entire safety benefit and leaves the
  failure visible.
- **Delete `verify_citation` / `verify_access`.** Refused: two of the four components that
  check a model claim against anything outside the model. They audit nothing today only
  because a config change starved them of input.
- **Delete the six personas** on `persona_lift = 0.030`. Refused outright — see finding 1.

---

## The meta-finding: this review reproduced the project's own pathology

Three reviewers reading the same brief converged on cutting the composition pass, the
personas, and the citation verifiers — **three of the four things the synthesizer would
most protect** — while none noticed the 13 stranded slices, the 0.112 test-retest ceiling,
the Null-Arguer's unmeasured 47%, or that `panel.config.trace.json` ships without the
precedence fixture and with a different lineage set than the calibration.

> Convergence among reviewers who share a training lineage and a brief tracks what is
> *legible in the brief*, not what is load-bearing in the repo.

Every proposal the synthesizer confirmed, it confirmed by running code over the ledger;
every one it rejected, it rejected on a number that was not in the brief. **That is the
same finding the project already has about its own panel** — six lenses reading one
document produce correlated returns, and the corroboration is shared priors rather than
independent measurement. It is also the strongest argument for running the cross-vendor
OpenRouter arm, and the strongest warning against treating its convergence as evidence.

## What the instrument can honestly claim

> It is a working instrument for **measuring** LLM review panels, and it is not yet a
> working LLM review panel.

Can claim: it falsifies itself (pre-registered zero-of-three for $62); it enforces that
standing never exceeds evidence, at the write point; it generates ~1,400 objections with a
mechanically checkable quote trail; it measured its own confidence rating as unstable
(α≈0.42–0.44, robust to matcher artifacts).

Cannot claim, and should stop implying: that it renders a verdict (the verdict measures the
config file); that it composes (`composite_found` 1.00 on noise); that it can report a
recurrence rate, lift, or convergence (test-retest 0.112).

Against the owner's goal, the honest position: the **objection generator** is plausibly at
the bar and has never been tested against it; the **panel framing** — six corroborating
lenses, an adjudicated verdict, a composed fatal path — is not. The route to the goal is to
put the anchored objection list in front of a trialist and ask whether any of it is new.
That costs one conversation and zero dollars. Not more adjudicator tuning.
