# Next steps — locked plan

> **SUPERSEDED IN PART, 2026-07-30.** The deepseek arm was repaired and completed (95 pairs,
> floor 73). The pre-registered primary returned **DiD = -0.019, p = 0.674 — the hypothesis is
> FALSIFIED**, not merely unsupported. deepseek's real-vs-scramble gap is exactly 0.000
> (35/95 both ways); the exploratory +0.40 that motivated the study was noise at n=5.
> **Neither model discriminates.** §2 (the repair) is DONE. §3 and §4 below were contingent on
> a discriminator existing, and it does not — read them as answered, not pending. What replaces
> them is at the end of this file.

**Written 2026-07-29, after the confirmatory run returned INCONCLUSIVE and a five-lens
adversarial review (40 findings, 21 surviving blind refutation) rejected the first repair
plan.** This file exists so a fresh session does not have to re-derive any of it. Where a
claim below is measured, the measurement is named. Where it is a judgement, it says so.

---

## 0. State of the world

| thing | status |
|---|---|
| Confirmatory run | COMPLETE, verdict **INCONCLUSIVE**, committed `d07d89e3` |
| Released ledger + manifest | `confirmatory/data/`, committed, doc_sha matches the public control |
| Frozen analysis `analyze_confirmatory.py` | **byte-identical, never edited, do not edit** |
| gemini saturator arm | **DONE — 104/104 pairs, clean, reusable.** Do not re-run. |
| deepseek discriminator arm | **DESTROYED by provider throttling. Repairable for ~$130.** |
| Spend to date | $198.52 |

### The result that already stands on its own

The gemini arm is fully powered and uncontaminated: real 99/104, scramble 97/104,
**scrambled `composite_found` = 0.93, Wilson 95% CI [0.87, 0.97]**. A panel built end-to-end
on `gemini-3.1-pro-preview` declares a fatal composite on deliberately decohered objections
~93% of the time. This is within-model and within-instrument, so none of the cross-model
confounds below touch it. **It is publishable as-is even if nothing further is run.**

---

## 1. Verified facts (do not re-litigate these)

Each was measured against the live API or the ledger on 2026-07-29.

**The deepseek failure was a config omission, not a dead model.**
The 463 deepseek failures decompose as **372 HTTP 429 + 90 downstream cascade + 1
AuthorityViolation**. Every 429 payload names `provider_name: "Baidu"`,
`provider_error_code: "tpm_rate_limit_exceeded"`, `limit_source:
"upstream_provider_shared_pool"`. The config pinned `quantizations:["fp8"]` with **no
provider order**, so OpenRouter selected the cheapest fp8 endpoint — Baidu at $0.63/$1.25 —
and its shared pool throttled. `allow_fallbacks:false` left nowhere to go.
*(An earlier note in this repo blamed StreamLake. That was wrong; StreamLake served 4 cells
successfully in the same run.)*

**Eight fp8 endpoints exist.** Baidu $0.63/$1.25 · **StreamLake $0.67/$1.34** · GMICloud
$0.68/$1.36 · Novita $1.17/$2.34 · Alibaba $1.42/$2.83 · SiliconFlow $1.50/$3.14 · Parasail
$1.74/$3.48 · CoreWeave $1.74/$3.48. StreamLake passes a **6-way concurrent burst test, 6/6
served**. Fallback order if it degrades: `gmicloud/fp8`, `novita/fp8`, `coreweave/fp8`.

**The 13 surviving deepseek pairs are contaminated, not merely few.**
7 pairs were adjudicated over **3 of 6** panel seats and 6 over **4 of 6**; all 104 gemini
pairs used **6 of 6**. `poolPanelRows` threw only on a fully empty pool, so partial panels
assembled silently. `DiD=+0.058` therefore compared a 3–4-seat instrument against a 6-seat
one. **Now guarded** — see §5.

**`:batch` is not a slug swap.** `anthropic/claude-sonnet-5:batch` and
`openai/gpt-5.4:batch` both return `404 — This model is only available through the Batch
API. Use the /api/beta/batches endpoint`. Batch is a submit-and-poll transport, i.e. real
engineering. Discount is a flat **50%**; cache-read is separately **90% off input**.

**Consumer subscriptions cannot fund any of this.** Claude Max and ChatGPT authenticate
claude.ai / Claude Code / chatgpt.com, not `api.anthropic.com` / `api.openai.com`.
Measured: `openai/gpt-5.6-sol` pinned to `order:["OpenAI"]` returns
`502 — You exceeded your current quota` (the BYOK key's own OpenAI account is empty), while
`order:["Azure"]` serves the same model on OpenRouter credits. Anthropic BYOK works and
reports `cost=0`, which is *worse than it sounds* — see §6.

**Do not route the study through Claude Code or Codex CLI.** They are agent harnesses, not
model endpoints: an unhashable, silently-updating system prompt would sit between the
prompt and the model, `prompt_sha: a1b399c8` would stop describing what the model received,
and temperature and reasoning effort are unsettable. The gemini arm ran as a raw endpoint;
comparing it to a model-behind-a-harness is not a model comparison.

---

## 2. STEP 1 — Repair the deepseek arm  *(locked, do this first, ~$130)*

This is the **only** change the 429 evidence licenses. It is not a roster change: every
pinned instrument element is identical, and `analyze_confirmatory.py` stays byte-identical.
It yields the pre-registered primary test.

Config is written and committed: **`harness/node/panel.config.deepseek-repair.json`**
(`providers:["streamlake/fp8"]`, concurrency 3, N=104, `prompt_sha` a1b399c8 unchanged).

```bash
cd harness
python3 tools/purge_family.py runs/confirmatory/cells.jsonl deepseek/deepseek-v4-pro
```

Then a ~$3 route pilot before committing the arm (failed cells cost nothing):

```bash
cd harness && ./run-panel.sh node/panel.config.deepseek-repair.json --stage panelists --limit 20
```

Abort and re-route to `gmicloud/fp8` if the pilot's failure rate exceeds 5%. Otherwise run
all four stages, then:

```bash
cd harness && python3 confirmatory/analyze_confirmatory.py runs/confirmatory/cells.jsonl 104
```

**Why delete all deepseek rows rather than resume:** `contentKey = sha(docSha + prompt.sha +
envelope)` excludes the objection pool and `isDone` skips any `ok` row, so a resume would
leave the 13 contaminated 3–4-seat pairs in place and mix them with fresh 6-seat pairs. The
§5 guard now rejects those at assembly, but a clean arm is cheaper to defend than a filtered
one. Deleting also avoids mixing model epochs — P1–P3 ran 2026-07-28.

**Stop here and the study is complete and defensible.** Everything below is optional
extension.

---

## 3. STEP 2 — Crossed adjudicator arm  *(the decision gate, ~$143)*

**Run this before buying any end-to-end frontier arm.** It is the highest scientific value
per dollar available, and it gates step 3.

The problem it solves: `poolPanelRows`, the null-arguer lookups, and `resolvePrecedence` all
slice by `cell.family`, so **every arm is end-to-end single-model — no adjudicator has ever
read another model's objections.** But `PREREGISTRATION.md` localizes the claim to *the
adjudicator's composition step*. As built, "gemini's adjudicator pattern-completes" and
"gemini's panelists write more graftable objections" predict identical `d`. The repo flagged
this on 2026-07-22 and never ran it.

Design: replay **only** the `adjudicator` and `adjudicator-null` stages over the **104 banked
gemini panelist + null-arguer pools already on disk**, under each candidate model. Same
pools, different adjudicator → the model factor is isolated. Analyze as a blocked
within-pool design: per-pool `d_A − d_B`, one-sample sign-flip.

Implementation needs **five** touchpoints, not four — a pool-source family override at the
four `cell.family` slice sites **plus a seed-basis override**, because
`cellId = ${seat}::${family}::r${r}` feeds both `seededShuffle(objections, cellId)` and
`seededShuffle(idx, cellId+'::scramble')`. Override only the pool source and the scramble
derangement changes, making the replay inexact.

**Decision rule:** if no candidate discriminates on banked pools, do not buy step 3 — the
end-to-end arm cannot show what the cheaper arm already failed to.

---

## 4. STEP 3 — Frontier extension  *(contingent on §3, ~$300–800)*

**Only if §3 shows a discriminator.** This is a **separate pre-registration**, never an
amendment to the original. Write `PREREGISTRATION-2.md` and `analyze_confirmatory_2.py`;
leave the originals untouched. Reason: `panel.config.confirmatory.json`'s own frozen header
reads *"Do not add models or edit N"*, and the frozen script's two-key `{M_DISC, M_SAT}`
dict cannot express a third arm.

### Model selection (locked)

| role | model | list | batch | xhigh | temperature |
|---|---|---|---|---|---|
| discriminator A | `anthropic/claude-opus-4.8` | $5 / $25 | **$2.50 / $12.50** | yes ✓ validated | yes (list only) |
| discriminator B | `openai/gpt-5.5` | $5 / $30 | **$2.50 / $15** | yes | **no** |
| saturator | `google/gemini-3.1-pro-preview` | already run | — | — | ran at temp 1.0 |

Run parameters, locked: **`reasoning:{effort:"xhigh"}`, `max_tokens: 64000`,
`providers:["azure/us-east-2"]`** (the only opus endpoint that honors temperature, and it
bills OpenRouter credits so `cost_usd` is recorded rather than lost to BYOK `cost=0`).

`gpt-5.5` is the price- and tier-equivalent of `opus-4.8` (both flagship, both ~$5 input,
both 50% batch, both support xhigh). **Not** `gpt-5.6-sol`: it supports temperature on zero
endpoints and its OpenAI route is quota-dead.

**Run ONE discriminator, not two,** unless the pre-registration explicitly buys the
multiplicity. Two discriminators against one saturator forces either pooling (barred by the
never-pool rule), two primary tests (violates one-primary-endpoint, FWER ≈ 0.0975), or a
post-hoc pick of which model is "the" discriminator.

### Two live problems with xhigh — read before setting effort

**(a) Reasoning effort is a confound aligned with the model axis.** `openrouter.ts` builds
the body from `{model, messages, temperature, usage, provider, tools}` and **never sends a
`reasoning` field**. So every arm to date ran at its provider's default: gemini mandatory
@medium, opus default @high. "Discrimination is a property of the base model" and "of the
inference-time compute budget" predict the same result. **Fix: send
`reasoning:{effort:...}` explicitly and record it per cell.** Note `prompt_sha` does *not*
change when you add the field, so add an explicit `instrument_rev` and gate the new analysis
on it, or pinned and unpinned cells are indistinguishable.

**(b) `max_tokens` must be raised to 64,000, or xhigh silently produces failed cells.**
Measured 2026-07-29 on a real adjudicator-shaped probe — the actual §7 adjudicator prompt
plus a real 19-objection pool from replicate 1, ~19.5K input:

| model | effort | cap | output | reasoning | finish | JSON | cost | wall |
|---|---|---|---|---|---|---|---|---|
| opus-5 | medium | 32K | 23,551 | 1,996 | stop | — | $0.686 | 303 s |
| opus-5 | high | 32K | **32,000** | 5,736 | **length** | — | $0.897 | 411 s |
| opus-5 | xhigh | 32K | 31,692 | 6,489 | stop | — | $0.890 | 415 s |
| **opus-4.8** | **high** | 64K | 17,783 | 4,580 | stop | ✓ | **$0.542** | 228 s |
| **opus-4.8** | **xhigh** | **64K** | **25,626** | 6,524 | **stop** | **✓** | **$0.738** | 325 s |
| **gpt-5.5** | **high** | 64K | 14,843 | — | stop | ✓ | **$0.504** | 217 s |
| **gpt-5.5** | **xhigh** | 64K | 25,294 | — | stop | ✓ | **$0.817** | 371 s |
| gpt-5.5 | xhigh | 64K | 2,115 | 1,910 | **error** | ✗ | $0.000 | 394 s |
| gpt-5.4 | xhigh | 64K | **49,176** | — | stop | ✓ | $0.767 | 694 s |

The adjudicator must emit strict JSON to a frozen envelope, so a truncated response is a
**lost cell**, not merely an expensive one. At a 32K cap opus-5 hit the ceiling at `high`
and cleared it by only 308 tokens at `xhigh` — a margin that is not safe across 208 cells.
`gpt-5.4` emitting 49,176 tokens settles it: **`max_tokens: 64000` is mandatory**.

**`opus-4.8` @ `xhigh`, 64K cap is the locked configuration.** Finished on `stop`, parseable
JSON, and *cheaper* than opus-5 ($0.738 vs $0.890) with far more headroom.

**`gpt-5.5` is empirically the right OpenAI counterpart** — it tracks opus-4.8 within 4% on
output tokens at xhigh and 8% on cost at high. That equivalence is measured, not inferred
from the price sheet.

**`high` is a legitimate 27% discount** if budget binds: both models emit valid JSON at
`high` for ~$0.52, buying ~2,000 fewer reasoning tokens. Whichever is chosen must be
**identical across arms and recorded per cell** — effort is the confound in §4(a), so an
unmatched effort setting reintroduces exactly what pinning it was meant to remove.

⚠ **Transient failures are real at xhigh: 1 of 2 gpt-5.5 calls returned
`finish_reason: error` with no output after 394 s.** The retry succeeded, so this is
flakiness, not incapacity. Two consequences: (i) failed calls cost **$0.00**, so the pilot-
before-commit pattern is free; (ii) a 208-cell arm will hit these, so the circuit breaker
(§6.1) must count *consecutive* failures rather than aborting on the first, or a single
provider hiccup kills a healthy run.

Cost implications (adjudicator cell = $0.738 at xhigh, 4.9× gemini's $0.152):
- **crossed adjudicator arm (§3): 208 cells ≈ $154 at xhigh, ≈ $113 at high**
- full 9-seat end-to-end arm ≈ **$711 at list, ≈ $356 on batch**

**(c) Batch and temperature are mutually exclusive here.** `opus-4.8:batch` reports
`temperature: false` in `supported_parameters`, and no OpenAI model supports temperature at
all. The gemini arm ran at temperature 1.0. You cannot have batch pricing *and* a matched
temperature pin. Decide explicitly, and **record what actually applied rather than what was
sent** — `cli.ts` currently writes `temperature: 1` unconditionally, which would publish a
methods statement that is false.

---

## 5. Substrate guards added 2026-07-29

Both replace a rule that already existed in prose and was violated anyway.

**Panel completeness** — `plan.ts` `poolPanelRows` now throws `IncompletePanel` unless every
`GENERATOR_SEATS` entry has an `ok` row for that `(family, replicate)`. Four tests in
`plan.test.ts` pin it, including a regression test reproducing the exact 3-of-6 shape that
contaminated the run. Verified retroactively: excludes all 13 deepseek pairs, retains all
104 gemini pairs.

**Config gates now refuse to run** — `cli.ts` returns exit 2 instead of printing a warning:
- a model with no `providers` pin (this is *literally* the defect that cost $198; the
  warning printed and the run proceeded)
- a missing `latencyClass` — **required, no default**, `"batch" | "interactive"`
- `"interactive"` without an `interactiveReason` naming why the run cannot wait

### Why both prose and code (a testable hypothesis, not decoration)

The practice catalog's rule is *enforce guards in the substrate, not the prompt* — measured:
a rule stated in prose in a document's own header was violated in 48% of one frontier
model's blocking rationales, while the structural equivalent held at 100%. This repo just
supplied another data point: "pin your providers" was written in prose in three places and
was still omitted, and the omission cost the arm.

But the two layers fail in *different* places, which argues for redundancy rather than
replacement. Code binds only inside its coverage and says nothing at the boundary — it
cannot stop someone adding a new code path the guard does not reach. Prose binds at design
time, when someone is deciding whether that new path is a good idea, and degrades under load
and long context. **Falsifiable form:** implement one rule three ways — prose-only,
code-only, both — and measure violation rate across two context types: (i) inside the guard's
coverage under time pressure, (ii) at the boundary, where a new path is being added.
Predicted: prose-only fails (i), code-only fails (ii), both survives both. If that holds,
"substrate not prompt" is an incomplete statement of the finding and should be amended to
"substrate for enforcement, prose for extension." Worth writing back to
`~/research/practice-audit/` either way.

---

## 6. Known-broken, not yet fixed

Ordered by how much money each can lose.

1. **No circuit breaker.** `pool()` in `util.ts` has no abort path. The 2026-07-29 run kept
   paying for three downstream stages after the panelists stage had already failed 269/624
   deepseek cells. **Fix:** abort an arm on N consecutive failures (N=15) and on cumulative
   cost exceeding a per-model `maxSpendUsd`; hard-stop between stages above a 5% failure rate.
2. **BYOK cost blindness.** `cli.ts:262` uses `cost || usage.cost || gen.total_cost || null`
   — falsy-coalescing, so a BYOK zero becomes `null`, and `export_ledger.py` skips non-float
   `cost_usd`. An Anthropic-BYOK arm would leave the released MANIFEST's `total_spend_usd`
   omitting the largest arm. **Fix:** `??` not `||`, accumulate cost inside `fail()`, add
   `billing_mode` and `unknown_cost_cells`. **Or sidestep entirely: pin
   `azure/us-east-2`** — the only opus endpoint that honors temperature, and it bills
   OpenRouter credits so cost is recorded.
3. **`--dry-run` undercounts.** `expectedOutputTokens: 8000` against gemini's measured
   ~11,197 billed tokens/cell, no reasoning term, and single-round input assembly, so it
   misses tool-loop input entirely.
4. **Batch transport not implemented.** `latencyClass: "batch"` is accepted by the config
   gate but there is no `/api/beta/batches` submit-and-poll path yet. This is the single
   largest standing cost saving: **50% on everything, plus 90% off cached input**, on a
   workload that is already offline. The confirmatory run would have cost ~$99 instead of
   $198.52.
5. **`export_ledger.py` hardcodes `M_DISC`/`M_SAT`** at lines 37–38, 126–127, 141–142. Make
   config-driven before any third arm. (Packaging, not the frozen analysis — no
   pre-registration cost.)

---

## 7. Claims discipline for the writeup

- **Strike "lineage" and "model family."** One model per lab cannot support a lineage claim,
  and this project already made and retracted exactly that overclaim
  (`CALIBRATION-VERDICT.md:141-170`: *"the lineage claim was an n=7 artifact"*). Say what the
  design licenses: **"the scramble-null verdict is determined by the model endpoint, not by
  the pipeline, across fresh objection pools."**
- **Report test-retest first.** The reproduction ceiling (0.112 in earlier work) is the bound
  every other statistic is read against. It is **not yet measured for any new model** — if a
  frontier arm runs, measure it or the comparison is unreadable by this project's own stated
  discipline.
- **Scope section is mandatory.** One document (`doc_sha 0c6b0909…`, identical across all
  3,963 cells in every run directory), one panelist `prompt_sha` (`fa407bef3c21`), one
  boolean endpoint, one panel architecture, no positive control on the real arm, vendor
  effort labels not compute-normalized across providers, and the gemini arm pinned to a
  `-preview` slug that may not be re-servable.
- **Unreported robustness evidence you already own:** four adjudicator prompt SHAs are
  present in the existing data (`a1b399c8`, `9cf5d64b`, `1a815f88`, `73761501`). That is a
  prompt-robustness result sitting unanalyzed.
- **Framing that survived review:** the method contribution, not the headline number —
  *"scramble nulls for multi-agent review pipelines: a cheap, in-distribution specificity
  probe, plus evidence that specificity varies by model endpoint where accuracy does not,"*
  with the 93% as demonstration rather than thesis.

---

## 8. Do not do these (each was proposed and rejected on measurement)

- **Do not run a graded scramble (0/25/50/100%) up front.** gemini is at ceiling (0.93) and
  would produce a flat, uninformative curve. Run it only if a discriminator appears.
- **Do not run an exploratory pilot to justify one-sidedness.** An n=5 pilot sets direction
  on the same noise the pre-registration itself brands hypothesis-generating, and can freeze
  the wrong direction by chance. The one-sided warrant is arguable in prose at $0: gemini's
  gap was pre-registered near zero and confirmed at n=104, and `DiD<0` has no mechanism under
  the scramble construction.
- **Do not disable tools to save money.** gemini's mean `tool_rounds` is 0.35 (max 12), so
  the saving is small and it would confound tool availability with the model factor.
- **Do not re-run the gemini arm.** It is complete and clean.

---

## 9. Can the deepseek repair be done cheaper? — measured 2026-07-29

**Batch: no. The option does not exist.** All 11 `deepseek/*` slugs on OpenRouter lack a
`:batch` variant; batch is offered only for Anthropic, Google, and OpenAI models. There is no
batch path for the repair at any price.

**Prefix caching: yes, and it is automatic and already free.** `streamlake/fp8` prices input
at $0.67/M and cache reads at **$0.0558/M — a 12× cut**. Measured, sending the same document
prefix three times with no `cache_control` markers and no code change:

```
call 1 (cold)   prompt=2034  cached=0     $0.001416
call 2          prompt=2034  cached=1792  $0.000316   -78%
call 3          prompt=2034  cached=1792  $0.000316
```

88% of the prefix served from cache. This matters more for deepseek than it would for gemini:
deepseek's cost splits **69% input / 31% output** (its output is only 2× its input price,
against gemini's 6×), so caching hits the dominant term.

**But do not book a saving against the $103 estimate.** The original run had the same
structure and may already have been getting hits — the ledger did not record
`cached_tokens`, so it is unmeasurable after the fact. `cli.ts` now records
`cached_prompt_tokens` and `reasoning_tokens` per cell, so the repair run *will* be
measurable.

**Cell ordering already favours the cache — nothing to do.** `planCells` (plan.ts) emits
`for seat → for family → for replicate`, and `pool()` preserves that order, so all 104
replicates of a seat run consecutively and share a byte-identical prompt prefix. Verified
against the completed run's `started_at` timestamps: consecutive same-seat run lengths were
`[104, 104, 104, 104, 104, 104]`, with the P1→P2 transition at index 104 exactly. Continuous
same-prefix traffic keeps refreshing the entry, so a seat's prefix stays warm across its
whole block rather than expiring; only the first call of each seat is cold (~9 cold starts
across 936 cells). **Do not "fix" this — it is already the behaviour, and reordering cells
to interleave seats would destroy it.**

### Correction to the cost model

`native_prompt_tokens` / `native_completion_tokens` **undercount real billing by 2.48×**
even on cells with `tool_rounds == 0` (predicted $7.93 vs actual $19.68 across 227 cells).
Any projection built from those fields is wrong. **`cost_usd` is the only authoritative
figure.** Ground truth for the repair: 473 ok deepseek cells cost **$51.87 = $0.1097/cell**,
so a full 936-cell arm is **~$103**.


---

## 10. What replaces steps 2 and 3  *(written 2026-07-30, after the result)*

The crossed-adjudicator arm (§3) and the frontier extension (§4) were both gated on "if a
candidate discriminates." The primary study has now answered that at n=95 for both models in
the roster: **no candidate discriminates.** Buying either arm to look for a discriminator would
be buying a question that has been answered.

**Do not run §3 or §4 as written.** Specifically:

- The crossed adjudicator was designed to isolate whether discrimination is a property of the
  ADJUDICATOR or of the panelists feeding it. With zero discrimination in either model, there
  is no effect to localise.
- The frontier extension was designed to test whether a stronger model discriminates. That is
  still an open question in principle — opus-4.8 and gpt-5.5 were never run — but it is now a
  much weaker bet: two frontier models from different labs both failed, so "a better model
  fixes it" is the hypothesis with the worse prior.

**What is worth running instead, cheapest first:**

1. **§12-removed arm.** Give the panel the control document with its own disclosed-gap list
   deleted. 43.5% of the corpus cites §12 as its locus; if those objections vanish, the panel
   was reading the list rather than the protocol. One config change, one panelist stage
   (~$80), and it settles the largest open question about what the pipeline is actually doing.
   This is now the highest-value run available.
2. **Objection rating sheet** (`instruments/`). Built, blind-verified, 30 items. Needs one
   trialist for ~45 minutes. It addresses the founding question, which the scramble null never
   did.
3. **A graded scramble** — 0/25/50/100% corruption — is now MORE interesting than it was, not
   less. The earlier reason to skip it was that gemini sits at ceiling (0.93) and would produce
   a flat line. But deepseek sits at 0.37, off both floor and ceiling, so a dose-response curve
   through it would show whether ANY corruption level moves the composition step. If the curve
   is flat there too, the step is not reading content at all, at any level.

**What the negative result does NOT license.** It does not mean the panel is worthless — the
objections' factual premises survived the public record with zero contradictions, and the
floor-effect argument matched what the real investigators independently did. It means the
COMPOSITION step — the part that decides whether objections stack into a fatal path — is not
discriminating, in either model tested.
