# A scramble test for LLM review pipelines

This repository tests whether an LLM adjudicator's verdict depends on the relationships among
the objections it receives.

The test is simple: keep each objection's target and argument, replace its harm mechanism and
proposed remedy with those from a different objection, and run the same downstream
adjudicator again. If the original target–mechanism pairings matter, the positive-verdict rate
should fall.

In one pre-registered case study, two adjudicator configurations showed little or no observed
separation between original and scrambled objection pools:

| adjudicator | complete pairs | original positive | scrambled positive | paired gap |
|---|---:|---:|---:|---:|
| `deepseek-v4-pro` | 95 | 35/95 | 35/95 | 0.000 |
| `gemini-3.1-pro-preview` | 104 | 99/104 | 97/104 | 0.019 |

The registered hypothesis was that the models would respond differently to the scramble. It
was not supported: difference-in-differences −0.019, 95% CI [−0.152, +0.113], one-sided
permutation *p* = 0.674.

This is an independent research note, not a peer-reviewed benchmark. It reports one pipeline,
one document, two model configurations, and one boolean endpoint.

## What the result means

The models had very different positive base rates. In this run, neither rate changed much
when the original target–mechanism pairings were broken.

That is evidence that these two adjudicator configurations did not show useful sensitivity to
the relationship the scramble perturbed. It is not proof that:

- the arm rates are equivalent;
- every scrambled objection is incoherent;
- the individual objections are wrong or worthless;
- LLM judges or review pipelines fail in general.

The construction guarantees that every objection receives a different donor. It does not
guarantee that every graft is nonsensical or that no subset of a scrambled pool remains
coherent. Independent human rating of the scrambled pools is the most important missing
validation.

Seven DeepSeek pairs were incomplete and excluded under the registered complete-pair rule.
Six failures occurred in the scramble arm and one in the original arm, mostly at the
authority gate.

## Reproduce the confirmatory result

No API key or model call is required.

```bash
cd harness/confirmatory
python -m pip install -r requirements.txt
python analyze_confirmatory.py data/confirmatory-ledger.jsonl 104
```

The command re-derives the confirmatory table, confidence intervals, and hypothesis tests
from the released ledger. The permutation and bootstrap use a fixed seed. Exact output can
still depend on the Python and numpy environment.

Reference environment: CPython 3.12.13 and numpy 2.5.1.

The frozen analysis script calls its sampled secondary sign-flip test “exact.”
[`ANALYSIS-NOTE.md`](harness/confirmatory/ANALYSIS-NOTE.md) records why it is properly
described as a Monte Carlo randomization test.

## How the scramble works

For each objection pool, a seeded single-cycle derangement assigns every objection a donor
other than itself. The donor's `distortion` and `consequence` replace those fields in the
recipient. The recipient keeps its `locus`, `steelman`, `break`, `primary`, and `confidence`.

The two arms use:

- the same upstream panelist pool;
- the same adjudicator and prompt;
- the same field set and aggregate source text;
- no arm-specific provenance marker.

The implementation is in
[`harness/node/src/nullmodel.ts`](harness/node/src/nullmodel.ts). Structural tests confirm
that internal scramble markers are removed and that both arms expose the same field set.

## Study design

Six reviewer roles generated structured objections to the public design document for
NCT01727414, a completed clinical trial. A separate pass argued that each objection was
non-fatal. The adjudicator ruled on the objections and returned `composite_found`, indicating
whether the surviving set formed a single failure path.

Original and scrambled adjudications were paired within `(model, replicate)` because they
came from the same panelist pool. The primary registered test compared the paired gaps across
models.

The hypotheses, endpoint, test, alpha, seed, permutation count, and sample size were committed
before the confirmatory data. See:

- [`PREREGISTRATION.md`](harness/confirmatory/PREREGISTRATION.md)
- [`harness/confirmatory/README.md`](harness/confirmatory/README.md)
- [`analyze_confirmatory.py`](harness/confirmatory/analyze_confirmatory.py)

## Exploratory findings

The confirmatory panelist corpus contains 6,259 objections. Of those, 3,037 (48.5%) cite the
document's own list of known gaps as their locus.

An exploratory ablation removed that list and reran the panelist stage. Mean output remained
5.57 objections per cell before and 5.55 after, while two uncued categories fell sharply.
The edit left body disclosures and dangling cross-references, and the interpretation was
developed after inspecting the results. It is hypothesis-generating rather than causal
evidence.

The supporting reports are:

- [`ABLATION-RESULT.md`](harness/instruments/ABLATION-RESULT.md)
- [`NOVELTY-RESULT.md`](harness/instruments/NOVELTY-RESULT.md)
- [`FIRST-PASS-RESULT.md`](harness/instruments/FIRST-PASS-RESULT.md), whose unreproducible
  aggregate public-record tally has been withdrawn

## Repository map

| path | contents |
|---|---|
| [`POST.md`](POST.md) | concise public article |
| [`WRITEUP.md`](WRITEUP.md) | full methods and results |
| [`docs/`](docs/) | static publication site |
| [`harness/confirmatory/`](harness/confirmatory/) | preregistration, frozen analysis, and released ledger |
| [`harness/node/`](harness/node/) | pipeline runner, scramble implementation, and tests |
| [`harness/instruments/`](harness/instruments/) | exploratory analyses and rating instruments |

## Tests

```bash
cd harness/analysis
python -m unittest discover -s tests -t .

cd ../sim
python -m unittest discover -s tests -t .

cd ../node
npm test
```

At the current commit, these suites contain 155 analysis tests, 22 simulation tests, and 67
Node tests. Six analysis tests are skipped when optional dependencies are unavailable.

## Related work

The closest conceptual precedent is
[C²-Faith](https://aclanthology.org/2026.gem-main.62/), which tests whether judges detect
natural-looking but acausal reasoning steps. Other relevant work includes
[LLMBar](https://openreview.net/forum?id=tr0KidwPLc),
[Cheating Automatic LLM Benchmarks](https://proceedings.iclr.cc/paper_files/paper/2025/hash/9adc8ada9183f4b9a007a02773fd8114-Abstract-Conference.html),
[CoCoReviewBench](https://arxiv.org/abs/2605.07905), and
[Nine Judges, Two Effective Votes](https://arxiv.org/abs/2605.29800).

The narrower contribution here is a paired perturbation derived from a review pipeline's own
structured objections and applied at its downstream composition stage.

## Status and citation

The project is a pre-registered case study with exploratory follow-up analyses. The
confirmatory result and its limitations are ready for independent reproduction; broader
claims require additional documents, pipelines, and human validation of the scramble.

If you use the test, cite:

> Noah Feldman. “A scramble test for LLM review pipelines.” Independent research note, 2026.

The methodological audit followed Practice Catalog v2.1, updated 2026-07-30.
