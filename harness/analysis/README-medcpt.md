# Canonicalizer: threshold sweep and MedCPT

Two questions, run in order. The threshold sweep asks whether the recurrence rates
depend on an arbitrary constant. MedCPT asks whether a semantic matcher fixes the thing
the string matcher gets wrong. The answers turned out to be linked: the second dissolves
the first.

Everything below runs against a **labelled synthetic corpus** (`corpus_objections.py`),
because there is no real run data yet and the existing fixture is built with maximally
separated objections that never exercise the decision boundary. The corpus is
deliberately adversarial — paraphrase clusters that should merge, distinct objections in
the same block that should not, and the two hard cases (same mechanism / different
vocabulary, and different mechanism / shared jargon). Real objection sets will contain
easy pairs too, so real-world accuracy is likely higher than the numbers here; the corpus
is a stress test, not a sample.

## Reproduce

    cd harness/analysis
    python3 -m venv .venv-ml && .venv-ml/bin/pip install -r requirements-ml.txt
    .venv-ml/bin/python sweep_threshold.py --corpus --medcpt --medcpt-ce

The string-matcher sweep needs no venv: `python3 sweep_threshold.py --corpus`.

## What the sweep found: the string matcher is stably useless

At the default threshold 0.62, difflib produces one canonical objection per raw
objection — it merges nothing. Its pair-accuracy is **0.38, exactly the
always-guess-different base rate.** The cluster-A paraphrases (five wordings of one
objection) score 0.02–0.44 against each other, all under threshold, so the string matcher
cannot see that they are the same objection.

The "stability plateau" spans the entire threshold range — but that is not reassurance,
it is the opposite: difflib is *stably* useless. On paraphrase-heavy real data it would
report near-zero recurrence for everything, because every rephrasing is counted as a new
objection. This is the weak link `canon.py` names, quantified, and worse than the comment
implied.

## What MedCPT found: relevance is not identity, and the cross-encoder is the answer

| matcher | best pair-accuracy | at default 0.62 | failure mode |
|---|---|---|---|
| always-guess-different | 0.38 | — | — |
| **difflib** (lexical) | 0.50 | 0.38 | splits everything — cannot see paraphrase |
| **MedCPT bi-encoder** (cosine) | 0.73 | 0.62 | merges everything — topical relevance ≠ identity |
| **MedCPT cross-encoder** (joint) | **0.85** | **0.85** | misses the hardest paraphrases (recall 0.75) |

The **bi-encoder** fixes difflib's false-splits but introduces catastrophic false-merges:
same-objection and different-objection pairs land in the same cosine band (0.855–0.888),
so no threshold separates them. The cause is structural — MedCPT is a *retrieval* encoder,
and everything about one trial's §7 is topically near-identical. Retrieval similarity is
not claim identity.

The **cross-encoder** sees both texts in one forward pass and discriminates far better:
pair-accuracy 0.85, and decisively **precision 1.00** — every merge it makes is correct.
Its errors are all misses (recall 0.75): it leaves some paraphrases split, which
*under*-counts recurrence. That is the safe direction — a split paraphrase understates a
rate, where a false merge would fabricate one.

### The two results that matter most

**The threshold problem dissolves.** The cross-encoder's pair-accuracy is **flat at 0.85
across the entire range 0.30–0.95** — a genuine high-accuracy plateau. The arbitrary
constant that motivated the whole sweep stops mattering, not because a right value was
found, but because the right matcher is insensitive to it.

**Every disagreement with difflib favors the cross-encoder.** On the corpus, the two
matchers agree on 93.4% of pairs; of the 9 pairs they decide differently, the
cross-encoder is right against gold on all 9 — each one a paraphrase difflib could not
see (e.g. "the target effect is stated in uninterpretable units" ≈ "the sample-size
target is not interpretable as written"). Cross-encoder vs gold: 0.971; difflib vs gold:
0.904.

## The honest ceiling

0.85 on a deliberately hard corpus is a large improvement, not a solved problem. Both
MedCPT components are *relevance* models; the task is *paraphrase identity*. The single
hardest paraphrase in the corpus (A00 vs A04 — "…stated in uninterpretable units" vs "the
trial cannot show its numbers add up") the cross-encoder misses cleanly, and a test pins
that miss so the limitation is not lost. The untested next rung is a biomedical
*paraphrase*- or *NLI*-trained model, which targets identity rather than relevance. Not
built — the user asked for MedCPT, and MedCPT-cross-encoder is a real, shippable gain.

## How it is wired

- `canon.assign(..., sim_fn=...)` takes any `(str, str) -> [0,1]`. difflib is the default
  and the always-available baseline; MedCPT is opt-in and never a silent swap.
- `run_analysis.py --matcher medcpt-ce` uses the cross-encoder and prints a **section 0**
  comparing it to difflib on the actual objections — the canonical-count difference and
  the pairwise agreement. That is the methodology's promise kept on real data: the
  recurrence rates are trustworthy only to the extent the two matchers agree, and where
  they diverge is where the matcher choice is doing the work.
- Degrades to difflib with a printed notice if torch/weights are absent.

## Files

    corpus_objections.py            the labelled adversarial corpus (ground-truth clusters)
    panel_analysis/sweep.py         threshold sensitivity: K, stability, accuracy
    sweep_threshold.py              CLI: --corpus / a ledger, --medcpt / --medcpt-ce
    panel_analysis/canon_medcpt.py  bi-encoder + cross-encoder, behind canon's sim_fn hook
    tests/test_sweep.py             sweep mechanics (no model needed)
    tests/test_medcpt.py            plumbing everywhere; behaviour gated on model availability
