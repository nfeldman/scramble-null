# Novelty net of §12, whole corpus

**6,259 objections** from the confirmatory run. Reproduce the counts with:

```bash
python3 harness/instruments/novelty.py
```

The design document's §12 lists nine gaps. An objection that cites the list may still contain
useful analysis, but its presence is not evidence that the panel found the gap independently.

## Measurements

| measurement | result | interpretation |
|---|---:|---|
| objection locus cites §12 | **3,037 / 6,259 = 48.5%** | direct field count; no classifier |
| keyword match to a §12 territory | 5,023 / 6,259 = 80.3% | over-assigns in a small hand audit |
| no keyword match | 1,236 / 6,259 = 19.7% | correspondingly a lower bound |

Washout is the largest keyword territory at 28.7% of the corpus.

The objections occupy **107 coarse `(document section × problem territory)` bins**. This
describes concentration. It is not a count of distinct arguments and should not be converted
to a “redundancy” ratio.

## A method that failed

Lexical clustering did not yield a credible argument count. Raw Jaccard and IDF-weighted
containment treated nearly every washout objection as distinct, even though a hand sample
contained repeated versions of the same point. The texts share a domain and substantial
boilerplate, while semantically similar claims can use different wording. No threshold was
tuned to obtain a more plausible count.

## Classifier audit

A hand check of 14 objections found one clear territory error and two questionable secondary
tags. The errors over-assigned §12 membership. The direct 48.5% locus count is unaffected; the
80.3% keyword estimate should be treated as descriptive rather than precise.

## Interpretation

Objection volume is not novelty. Nearly half of the objections point directly to the
document's own gap list, and the corpus is concentrated in a small set of coarse territories.
The analysis does not establish how many distinct or valuable arguments remain. That requires
semantic deduplication and expert rating.
