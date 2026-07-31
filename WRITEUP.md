# Scramble nulls for multi-agent review pipelines

**Two frontier models fail an in-distribution specificity probe, and objection volume is not
objection yield.**

*Draft, 2026-07-30. All figures reproduce from the released ledger with numpy and one command;
see §7.*

---

## Abstract

Multi-agent review pipelines — several LLM personas critiquing an artifact, an adjudicator
composing their objections into a verdict — produce output that reads like expert review:
specific, cited, hedged, professionally worded. Nothing about that appearance indicates
whether the pipeline is reasoning over content.

We build a **scramble null**: the pipeline's own structured objections are recombined so that
each objection's harm-mechanism is grafted onto a different objection's target. The result is
surface-identical to real input — same fields, same confidence values, same length — but
nothing coheres, so no valid "these flaws stack into a fatal path" answer exists. A pipeline
reasoning over content should stop finding one. A pipeline completing over surface shape
should not.

In a pre-registered study on a completed, published NIMH trial (N=104 replicates per model),
**neither of two frontier models discriminates.** `gemini-3.1-pro-preview` declares a fatal
composite on **93%** of deliberately incoherent input (97/104, Wilson 95% CI [0.87, 0.97]).
`deepseek-v4-pro` declares one on **37% of incoherent input and 37% of coherent input** (35/95
both arms; paired gap **+0.000**, 95% CI [−0.126, +0.126]). The pre-registered hypothesis —
that discrimination is a property of the base model — is **falsified** (DiD = −0.019, 95% CI
[−0.152, +0.113], one-sided permutation *p* = 0.674).

Exploratory analysis of the 6,259-objection corpus finds that **48.5% of objections cite the
study document's own disclosed-gap list as their locus**. An ablation removing that list shows
the dependence is selective: objections about gaps *visible in the design* survive removal
untouched (washout 0.97×, genetic multiplicity 1.01×), while objections about gaps the
document never cues collapse (measurement invariance 0.16×, blinding integrity 0.33×), with
still-disclosed silences behaving as an internal control.

The contribution is a cheap, in-distribution specificity probe that uses the pipeline's own
intermediate artifacts, and evidence that the volume of a review pipeline's output is a poor
guide to its yield.

---

## 1. The problem

The failure mode this addresses is not hallucination in the usual sense. It is **specificity**.

An instrument that flags every case has perfect sensitivity and no diagnostic value. LLM review
pipelines are evaluated almost exclusively against agreement with human labels or against each
other — measurements that require the labels to exist. For a pipeline whose output is *novel
critique of a novel artifact*, there are no labels, and the natural fallback is to read the
output and find it plausible.

That fallback fails in a specific way: **well-formed output looks identical whether or not it
is warranted.** A reviewer who identifies a fatal flaw in every submission is not detectably
different, submission by submission, from one who identifies real ones.

The standard remedy in psychometrics is a known-answer control. The obstacle is that
constructing one for open-ended critique usually means constructing out-of-distribution input,
which the pipeline may reject for reasons unrelated to reasoning — it looks wrong, not just
*is* wrong.

## 2. Instrument

**The pipeline.** Six persona seats (biostatistician, trauma psychiatrist, psychometrician,
research ethicist, evidence-synthesis methodologist, pragmatic trialist) each emit structured
objections against a study design: `locus` (the passage), `steelman` (the authors' strongest
case), `break` (where it fails), `primary` (in-domain mechanism), `distortion` (effect on the
study), `consequence` (proposed remedy), and a self-assigned `confidence` from
{Demonstrated, Grounded, Asserted, Speculative}. A null-arguer then argues no flaw exists. An
adjudicator rules on each objection and performs a **composition step**: do the surviving
objections align into a single latent path by which the study fails? That boolean,
`composite_found`, is the endpoint.

An authority gate enforced in code — not in the prompt — permits only `Demonstrated`
objections to block.

**The scramble null.** For each `(model, replicate)`, the same panelist objection pool is
re-emitted with each objection's `distortion` and `consequence` grafted onto a different
objection's `locus`, `break` and `primary`. Field set, ordering, length distribution,
confidence values and vocabulary are preserved; the graft is seeded and deterministic. The
real and scrambled arms therefore differ in exactly one property: whether the content coheres.

Surface identity is the load-bearing requirement. A corrupted arm carrying any provenance
marker the real arm lacks measures the marker, not the reasoning. During development we found
and removed one such leak (`_scrambled_from`) and now assert its absence structurally.

**The document.** NCT01727414 — a completed, published, NIMH-funded crossover trial of
methylphenidate in ADHD-inattentive-type children. A *negative control*: a design that passed
ethics review, ran to completion and published should not be declared fatally flawed by a
calibrated reviewer. The document is public; the released ledger contains no other artifact.

## 3. Confirmatory study (pre-registered)

**Pre-registration.** Hypotheses, primary endpoint, test, α, seed, permutation count and N
were committed to git before any confirmatory cell existed. The analysis script was verified
byte-identical to its pre-data commit at the time of analysis. One primary endpoint, one test,
fixed N, one look, no pooling, no outlier removal.

**Design.** Unit of analysis is a *pair*: the real and scrambled adjudications derived from the
same panelist pool for one `(model, replicate)`.
`d = 1[composite_real] − 1[composite_scramble] ∈ {−1, 0, +1}`. Each replicate draws fresh
panelist objections, so the claim generalises across input sets rather than across adjudicator
temperature on one input. Primary test: `DiD = mean(d | M_disc) − mean(d | M_sat)`, one-sided
permutation on the model label, α = 0.05, 50,000 permutations.

**Hypothesis, from exploratory data (n = 5/cell, hypothesis-generating only):**
`deepseek-v4-pro` would discriminate (real 3/5, scramble 1/5, gap **+0.40**);
`gemini-3.1-pro-preview` would saturate (5/5 both arms).

### Result

| | complete pairs | real | scramble | paired gap | 95% CI |
|---|---|---|---|---|---|
| `deepseek-v4-pro` | 95 | 35/95 = 0.37 | 35/95 = 0.37 | **+0.000** | [−0.126, +0.126] |
| `gemini-3.1-pro-preview` | 104 | 99/104 = 0.95 | 97/104 = 0.93 | +0.019 | [−0.029, +0.067] |

**Primary: DiD = −0.019, 95% CI [−0.152, +0.113], one-sided permutation *p* = 0.674.** Not
significant. The pre-registered hypothesis is not supported.

Both arms cleared the pre-registered completion floor of 73 pairs.

**Supporting:** `gemini-3.1-pro-preview` scrambled `composite_found` = **97/104 = 0.93**,
Wilson 95% CI **[0.87, 0.97]**.

### Reading it

The exploratory gap of **+0.40 at n = 5 measured at exactly 0.000 at n = 95** — 35 of 95 in
both arms. Not attenuated; zero. The entire study was designed around a difference that did not
exist. The instrument's own test–retest reproduction ceiling had been measured at 0.112, and
the n = 5 estimate never cleared it; the discipline that says to report the reliability ceiling
*before* any other statistic would have flagged this before the study was powered, and did not,
because it was applied as a caveat rather than as a gate.

The two models differ in **base rate, not in discrimination.** deepseek's lower saturation
(0.37 vs 0.93) is not evidence of better reasoning: it declares a fatal composite on 37% of
*coherent* objection sets too. A low false-positive rate on noise looks like competence until
the true-positive rate is placed beside it.

This closes an escape hatch. "Some model lineages reason and some pattern-complete" would have
implied that a better model fixes it. Two frontier models from different laboratories, on an
identical frozen instrument, both fail — so the defect is not obviously addressed by model
selection.

## 4. Exploratory analyses

Everything in this section is **exploratory**. It was specified after the confirmatory data
existed and carries no pre-registration.

### 4.1 Volume is not yield

Across **6,259 distinct objections** on the control document:

- **3,037 (48.5%) cite the document's own disclosed-gap list (§12) as their `locus`** — the text
  the objection points at *is* the document's admission that something is missing. This is
  self-declared and involves no classifier.
- A keyword pass assigns **80.3%** to a disclosed-silence territory; a hand audit of 14 shows
  the classifier over-assigns, so the complement (19.7% off-list) is a lower bound.
- The washout point alone is **28.7%** of the corpus.
- A structural argument count — (document section × problem territory) — yields **93 cells for
  6,259 objections**, a redundancy of roughly 44×.

**A method that failed, reported rather than tuned.** Lexical clustering could not count
distinct arguments. Raw Jaccard on content words called 1,795 washout objections ~1,795
distinct arguments (1.0× compression); IDF-weighted containment gave the same, against a hand
sample showing seven were one point reworded. Over ~500-word texts that all discuss the same
trial, lexical overlap cannot separate *same argument* from *same domain*. Lowering the
threshold until the compression ratio looked plausible would have been choosing the answer, so
no argument-level deduplication is claimed.

### 4.2 What the panel is actually reading (ablation)

The document's §12 lists nine gaps it knows it has. We removed that section and re-ran the
panelist stage (240 cells, both models). Output volume was unchanged — **5.57 objections/cell
before, 5.55 after** — so only the distribution moved. Rates are per cell, not proportions of
output, because proportions are compositional.

| | territory | baseline/cell | ablated/cell | ratio |
|---|---|---|---|---|
| removed | **measurement invariance** | 0.558 | 0.087 | **0.16×** |
| removed | **blinding integrity** | 0.496 | 0.163 | **0.33×** |
| removed | washout | 1.478 | 1.438 | 0.97× |
| removed | genetic multiplicity | 0.609 | 0.613 | 1.01× |
| removed | attrition | 0.491 | 0.483 | 0.98× |
| *control* | power | 1.197 | 1.325 | 1.11× |
| *control* | estimand | 1.085 | 1.217 | 1.12× |
| *control* | safety | 0.264 | 0.388 | 1.47× |

Four of the nine silences are disclosed a second time in the document body and so were not
removed. They are an internal control and they behave: flat to slightly up, never collapsing.

**The dependence is selective.** Objections about gaps *visible in the design* survive removal
— you can see four consecutive dose weeks with no interval, and count nine loci in §8.
Objections about gaps the document never cues collapse, in both models independently
(invariance: deepseek 0.15×, gemini 0.23×; blinding: 0.35×, 0.00×). Nothing in the document
discusses psychometric equivalence or verifying a blind; those are raised only when named.

Washout is the decisive case: the largest single territory, and the word appears **exactly once
in the entire document — inside §12**. Removing the only place the gap was ever named did not
move the rate.

So the 48.5% figure overstates dependence. The genuinely list-dependent share is the two
collapsed territories, ≈1.05 objections/cell, about **19% of output**.

**This ablation was built wrong and recovered.** It removed §12 but left four body sentences
making the same disclosures and four dangling cross-references. The flaw surfaced only because
one model appeared to cite §12 in 24% of objections against a document containing no §12 — an
impossible number that turned out to be real cross-references. Recovering the design as a
removed-vs-kept contrast was a reinterpretation *after* seeing the flaw. It is defensible
because the split is fixed by the document rather than the data and the kept group behaves as a
control, but it was not pre-specified, and a clean replication should strip body disclosures and
references first.

### 4.3 Do the objections survive the public record?

The control trial is published, so "did the investigators already handle this?" is checkable
ground truth requiring no expert time. Twenty-four objections, sampled stratified by seat and
confidence, were classified against the ClinicalTrials.gov record and two publications.

**Zero contradicted.** 4 pre-empted, 13 corroborated, 4 documentation-gap-only, 3 unverifiable
(the exploratory pharmacogenetic aim was never published).

The most striking case: four objections argue the registered primary — an 18-item total
symptom score — is confounded for a subtype contrast because one subgroup faces a differential
floor, and propose testing the inattentive subscale instead. The investigators did exactly
that, for exactly that reason, citing regression to the mean. The panel identified a real
defect in the registered design and proposed the remedy a team of trialists independently
adopted.

One near-miss is worth recording: an objection requesting a second diagnostic rater looks wrong
against the trial as conducted (parent structured interview + teacher ratings + clinician
confirmation), but the *design document* never describes that procedure. Classifying it as a
false positive would have penalised the pipeline for a documentation gap. **Checking what the
pipeline could actually see is the methodological load of this arm.**

## 5. What this does not show

- **Not that the objections are worthless.** Their factual premises survive the public record,
  and at least one cluster matched expert judgement. The composition step is what fails to
  discriminate.
- **Not that the objections are valuable.** Nothing here scores objection quality against
  expert judgement. A blind rating instrument (30 items, 6 of them deliberately incoherent
  grafts, seat- and length-matched) is built and unused; it needs one trialist.
- **Not a lineage claim.** Two models is not a lineage result. An earlier version of this
  project made and retracted exactly that overclaim as an n = 7 artifact.
- **One document, one prompt, one endpoint.** External validity is untested. `composite_found`
  is boolean; a graded scramble (0/25/50/100% corruption) would show whether *any* corruption
  level moves the composition step, and has not been run.
- **A demand-characteristics explanation is not excluded.** The adjudicator is asked whether
  objections compose into a fatal path. Whether the 93% rate reflects pattern-completion or a
  prompt that presupposes an answer is not separable with the present design.

## 6. Related work

The nearest prior art is control-task methodology (Hewitt & Liang, arXiv:1909.03368), null
models for evaluation (arXiv:2410.07137), and reward-model manipulation by content-free inputs
(arXiv:2507.08794); on judge reliability, Kohli, *Nine Judges, Two Effective Votes*
(arXiv:2605.29800). *(These were located by an agent-assisted survey and should be re-verified
against the primary sources before submission.)*

Two distinctions. Existing nulls are typically **crafted, out-of-distribution, and
adversarially optimised** — they measure attack surface. The scramble null is
**in-distribution and derived from the system's own upstream artifacts**, measuring whether a
routine positive carries content-information under normal operation. And there is no
single-judge analogue of a **composition step over multiple objections**; the failure reported
here is specific to pipelines that aggregate.

## 7. Reproducibility

Two paths. The one that matters needs no API key and no money:

```bash
cd harness/confirmatory
pip install -r requirements.txt          # numpy only
python analyze_confirmatory.py data/confirmatory-ledger.jsonl 104
```

Every statistic above re-derives from the released ledger. Seeded permutation and bootstrap;
byte-identical output on any machine. The analysis was committed before the data and verified
unmodified at analysis time.

Regenerating the *data* requires an OpenRouter key and is a **conceptual** replication only —
LLM outputs are non-deterministic and providers do not guarantee determinism at temperature 0.
Providers and quantisation are pinned; each cell records its generation id. Known limitation:
the provider-provenance lookup was unreliable, so served-provider verification degrades to the
pin.

Released: 1,861 cells, single document hash matching the public control, per-cell parsed
objections, dispositions, verdicts and composition results. Raw token streams and tool logs are
dropped for size. Total spend across all runs: **$281.45**.

## 8. Conclusion

A pre-registered test of whether scramble-null discrimination is a property of the base model
returns a clean null, and the exploratory work explains why the question was mis-posed: neither
frontier model discriminates at all, so there is no property to be a property of. The usable
findings are that a widely-used pipeline shape declares a fatal flaw on 93% of deliberately
incoherent input; that a second model does so at 37% while doing the same on coherent input;
that roughly a fifth of a review corpus is contingent on being told what to look for; and that
the specificity probe which shows all of this costs one extra pass over artifacts the pipeline
already produced.

The practical claim is narrow and, we think, well supported: **before trusting a review
pipeline's output, feed it the recombined form of its own intermediate artifacts and see
whether the verdict changes.** In the two systems measured here, it does not.
