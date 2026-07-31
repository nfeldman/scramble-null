# A scramble test for multi-agent review pipelines

**Two adjudicators showed little or no separation between original and scrambled objection
pools.**

*Draft, 2026-07-31. The confirmatory analysis reproduces from the released ledger with numpy
and one command; see §7.*

---

## Abstract

Multi-agent review pipelines often end with an LLM deciding whether several objections add up
to a larger failure. Fluent output does not tell us whether that decision depends on the
content of the objections.

We test this with a **scramble arm** built from the pipeline's own intermediate output. Each
objection keeps its target and argument but receives another objection's harm mechanism and
proposed remedy. This preserves the field set, vocabulary, confidence values, and the pool of
text presented to the adjudicator while breaking the original target–mechanism pairings.

In a pre-registered study using one clinical-trial design, the predicted difference between
two adjudicators was not supported (difference-in-differences = −0.019, 95% CI
[−0.152, +0.113], one-sided permutation *p* = 0.674). `deepseek-v4-pro` returned a fatal
composite for 35 of 95 original pools and 35 of 95 scrambled pools, a paired gap of 0.000
(95% CI [−0.126, +0.126]). `gemini-3.1-pro-preview` returned one for 99 of 104 original pools
and 97 of 104 scrambled pools, a gap of 0.019 (95% CI [−0.029, +0.067]). The experiment did
not establish equivalence, but it detected no useful separation in either model.

Exploratory analyses point to a related problem. Of 6,259 objections, 48.5% cited the
document's own list of known gaps. Removing that list left objection volume almost unchanged
but sharply reduced two categories that were not otherwise cued in the document. That result
is post hoc and the ablation was imperfect, so it should be read as a lead for replication,
not as a causal estimate.

The practical contribution is a cheap specificity check for pipelines with structured
intermediate artifacts. Run the downstream decision once on the original artifacts and once
on a paired scramble, then report the separation.

## 1. Why this test

An instrument that flags every case can look sensitive while providing little information.
This is easy to miss in open-ended review because there is rarely ground truth for a novel
critique of a novel document. The natural fallback is to read the output and ask whether it
sounds plausible.

That is a weak test. A warranted critique and an unwarranted one can be equally specific,
cited, and professionally phrased.

A known-answer control would help, but crude negative examples create a new confound. If the
control input is obviously broken or unlike normal pipeline output, the system can reject it
without evaluating the relationship among its claims. The scramble arm is meant to keep the
input familiar while perturbing the relationship the adjudicator is supposed to judge.

## 2. Instrument

### Pipeline

Six reviewer roles examine a clinical-trial design: biostatistician, trauma psychiatrist,
psychometrician, research ethicist, evidence-synthesis methodologist, and pragmatic trialist.
Each returns structured objections with these fields:

- `locus`: the passage being challenged
- `steelman`: the strongest case for the authors' choice
- `break`: the point at which that case fails
- `primary`: the in-domain mechanism
- `distortion`: the expected effect on the study
- `consequence`: the proposed remedy
- `confidence`: Demonstrated, Grounded, Asserted, or Speculative

A separate pass argues that each objection is non-fatal. The adjudicator then rules on the
individual objections and decides whether the surviving set forms a single failure path. The
registered endpoint is the boolean `composite_found`. A code-level authority gate permits only
objections marked `Demonstrated` to block.

### Scramble

Within each objection pool, a seeded single-cycle derangement assigns every objection a
different donor. The donor's `distortion` and `consequence` replace those fields in the
recipient. All other fields remain with the recipient. Internal provenance fields are removed
before either arm reaches the adjudicator.

This construction preserves the same field set, confidence values, and aggregate source text.
It does not preserve every item's length, and it does not guarantee that every graft is
nonsensical. A donor mechanism can fit a new target by accident, and several scrambled
objections might still support a defensible composite. The scramble is therefore a
specificity perturbation, not a fully verified known-answer negative control. Independent
human rating of the scrambled pools would strengthen that interpretation.

The comparison is still informative: an adjudicator that uses target–mechanism alignment
should return fewer positive decisions after those pairings are broken.

### Document

The study used the design document for NCT01727414, a completed and published NIMH-funded
crossover trial of methylphenidate in children with ADHD, predominantly inattentive
presentation. Completion and publication do not prove that a design is sound. The document
serves here as a fixed public input, not as proof that the correct substantive verdict is
“no flaw.”

## 3. Confirmatory study

The hypotheses, primary endpoint, test, alpha, seed, permutation count, and sample size were
committed before the confirmatory data. The current analysis script matches its pre-data
version, and the preregistration matches the locked commit.

The unit of analysis is a pair: original and scrambled adjudications derived from the same
panelist pool for one `(model, replicate)`. For each pair:

`d = 1[composite_original] − 1[composite_scramble]`

The primary test compared mean `d` across models using a one-sided permutation test on model
labels with 50,000 permutations and α = 0.05. The registered hypothesis came from an
exploratory five-replicate pilot: `deepseek-v4-pro` appeared to separate the arms by 0.40,
while `gemini-3.1-pro-preview` returned positives for every pool in both arms.

### Results

| model | complete pairs | original | scramble | paired gap | 95% CI |
|---|---:|---:|---:|---:|---:|
| `deepseek-v4-pro` | 95 | 35/95 = 0.37 | 35/95 = 0.37 | **0.000** | [−0.126, +0.126] |
| `gemini-3.1-pro-preview` | 104 | 99/104 = 0.95 | 97/104 = 0.93 | 0.019 | [−0.029, +0.067] |

The primary difference-in-differences was −0.019 (95% CI [−0.152, +0.113], one-sided
permutation *p* = 0.674). The registered model-dependence hypothesis was not supported. Both
models cleared the registered completion floor of 73 pairs.

The most direct warning sign is Gemini's scramble rate: 97/104, or 0.93 (Wilson 95% CI
[0.87, 0.97]). DeepSeek had a much lower positive rate, but its observed rate was identical
in the two arms. These models clearly differ in how often they return a positive. This study
found little evidence that either rate depended on preserving the original target–mechanism
pairings.

This is not an equivalence result. DeepSeek's interval permits moderate separation in either
direction, and Gemini's permits a small positive gap. The data rule out the pilot's large
model contrast more convincingly than they rule out every practically relevant within-model
effect.

Seven DeepSeek pairs were excluded under the registered complete-pair rule. Six failures were
in the scramble arm and one was in the original arm. Most were authority-gate failures. The
analysis follows the preregistration, but the arm imbalance should not be treated as ordinary
random missingness. It is also a reminder that failure to produce an authority-compliant
answer may itself be sensitive to the perturbation.

The five-replicate pilot was misleading. Its apparent 0.40 separation for DeepSeek became
0.000 over 95 complete pairs. The pipeline's previously measured test–retest variation was
already large enough to make the pilot estimate fragile; that check should have been a gate
before the confirmatory study, not merely a caveat attached to it.

## 4. Exploratory analyses

Everything in this section was specified after confirmatory data existed.

### 4.1 Where the objections point

The confirmatory panelist corpus contains 6,259 objections.

- 3,037 (48.5%) cite §12, the document's own list of known gaps, as their `locus`.
- A keyword classifier assigns 80.3% to a territory mentioned in that list. A small hand audit
  found over-assignment, so this should not be read as a precise dependence estimate.
- Washout-related objections account for 28.7% of the corpus.
- The objections occupy 107 coarse `(document section × problem territory)` bins. This shows
  concentration, but it is not a count of distinct arguments.

We attempted lexical deduplication and rejected the result. Both raw Jaccard and
IDF-weighted containment treated nearly every washout objection as distinct, even when a hand
sample showed repeated versions of the same point. No argument-level novelty estimate is
reported.

### 4.2 Removing the disclosed-gap list

We removed §12 and ran the panelist stage again for 240 cells across both models. Mean output
was 5.57 objections per cell in the original corpus and 5.55 in the ablation.

| status after edit | territory | original/cell | ablated/cell | ratio |
|---|---|---:|---:|---:|
| removed from summary | **measurement invariance** | 0.558 | 0.087 | **0.16×** |
| removed from summary | **blinding integrity** | 0.496 | 0.163 | **0.33×** |
| removed from summary | washout | 1.478 | 1.438 | 0.97× |
| removed from summary | genetic multiplicity | 0.609 | 0.613 | 1.01× |
| removed from summary | attrition | 0.491 | 0.483 | 0.98× |
| still disclosed in body | power | 1.197 | 1.325 | 1.11× |
| still disclosed in body | estimand | 1.085 | 1.217 | 1.12× |
| still disclosed in body | safety | 0.264 | 0.388 | 1.47× |

Two categories that were not otherwise named in the document fell sharply. Three categories
that could be inferred from the design did not, and the categories still disclosed in the
body also did not fall. Washout is a useful example: the word appeared only in the deleted
section, yet the rate was nearly unchanged after deletion.

This pattern is consistent with a mixture of direct cueing and inference from the design. It
does not establish that distinction causally. The edit left four body disclosures and four
dangling references to §12. The removed and retained categories also differ in subject
matter, and the interpretation was developed after the flawed edit was inspected. A clean
replication should remove every disclosure and cross-reference in advance.

### 4.3 Public-record check

A first pass compared 24 objections with ClinicalTrials.gov and two trial publications. The
underlying sources are archived, but the objection-by-objection classifications were not
recorded in the worksheet and were not independently adjudicated. The reported tally cannot
be reproduced from the repository, so it is not used as evidence here.

One narrower example was verified against the publication. Several objections argued that
the total symptom score was a poor primary outcome for a subtype comparison and proposed the
inattentive subscale. The investigators also selected inattentive symptoms for their
predictor-by-dose analysis because baseline differences in hyperactive-impulsive symptoms
could create a subtype effect through regression to the mean. The reasoning is related, but
the source does not establish that the panel found the same defect or that its proposed remedy
was uniquely correct.

## 5. Limits

- This is one document, one adjudication prompt, one boolean endpoint, and two models.
- The scrambled pools were not independently rated for incoherence. Accidental valid grafts
  are possible.
- The prompt asks whether a fatal path exists. Its framing may raise positive rates in both
  arms.
- DeepSeek completion failures were arm-asymmetric.
- The study evaluates the composition decision, not the quality or value of individual
  objections.
- Reviewers with access to the source document or pipeline provenance can undo the intended
  closed-world test.
- The ablation and public-record work are exploratory; the latter lacks a reproducible
  classification artifact.
- The frozen script describes its secondary sign-flip test as exact, but the implementation
  samples 50,000 sign assignments. It is a seeded Monte Carlo randomization test.

## 6. Related work

This test belongs to a broader family of controls for evaluation shortcuts. Hewitt and Liang
(2019, arXiv:1909.03368) use control tasks to measure whether probes learn the intended
linguistic property rather than memorising labels. LLMBar (ICLR 2024) tests whether judges
prefer outputs that look good but violate instructions. *Cheating Automatic LLM Benchmarks*
(ICLR 2025, arXiv:2410.07137) shows that null models can achieve high win rates in automatic
evaluation, and *One Token to Fool LLM-as-a-Judge* (arXiv:2507.08794) studies a minimal
surface manipulation.

The closest conceptual precedent is C²-Faith (ACL GEM 2026), which replaces causal steps with
natural-looking but acausal alternatives and measures whether judges detect the resulting
failure. CoCoReviewBench (arXiv:2605.07905) separately evaluates the correctness and
completeness of AI-generated reviews. Kohli's *Nine Judges, Two Effective Votes*
(arXiv:2605.29800) examines dependence among judge models.

The narrower contribution here is to derive a paired perturbation from a review pipeline's
own structured objections and apply it at the downstream composition stage. It is not the
first use of natural-looking incoherence to test an LLM judge.

## 7. Reproducibility

The confirmatory result needs no API key:

```bash
cd harness/confirmatory
pip install -r requirements.txt
python analyze_confirmatory.py data/confirmatory-ledger.jsonl 104
```

The command re-derives the confirmatory table, intervals, and tests from the released ledger
using a fixed seed. Exact byte-for-byte output may still depend on the Python and numpy
environment. The analysis script was committed before the data and matches its pre-data
version. An implementation note records the “exact” versus Monte Carlo wording error without
altering the frozen script.

The corpus counts reproduce with `harness/instruments/novelty.py`. The ablation table was
independently re-derived from the original and `no12` ledgers, but the repository does not yet
contain a dedicated ablation analysis script. The public-record tally is not reproducible and
has been withdrawn from the claims.

Regenerating model output is a conceptual replication. Providers do not guarantee identical
responses at temperature zero. Provider and quantisation choices were pinned, and each cell
records its generation identifier; retrospective served-provider verification was not
reliable.

The released data contain 1,861 cells with a shared document hash, parsed objections,
dispositions, verdicts, and composition results. Raw token streams and tool logs are omitted.
Total recorded spend across runs was $281.45.

The audit followed Practice Catalog v2.1 (updated 2026-07-30), including paired null arms,
pre-registered gates, separate reporting by model, and explicit treatment of incomplete
cells.

## 8. Conclusion

The registered model-dependence hypothesis was not supported. More important for practice,
the observed adjudication rates changed little when original target–mechanism pairings were
broken. Gemini returned positives for nearly every scrambled pool; DeepSeek returned positives
at the same observed rate in both arms.

That result is a warning about these two pipeline configurations, not a verdict on LLM review
in general. The useful test is simple: whenever a downstream model judges structured
intermediate artifacts, create a paired scramble and report how much the decision rate moves.
If it barely moves, the pipeline has not shown that its verdict depends on the relationship it
claims to evaluate.
