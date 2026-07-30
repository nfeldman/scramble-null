# Novelty net of §12, whole corpus

**4,064 distinct objections** on the public control, from `runs/confirmatory` (one frozen
instrument, one prompt_sha, one document). Reproduce with `python3 novelty.py`.

The design document's §12 lists nine gaps it knows it has. An objection that "finds" one has
read a list, not a protocol. A hand-classified sample of 24 put that at ~60%. Corpus-wide:

## The headline, in order of how much it can be argued with

| measurement | result | how contestable |
|---|---|---|
| **Objection's own locus cites §12** | **1,769 / 4,064 = 43.5%** | **not contestable** — self-declared, no classifier |
| Keyword §12 territory | 3,126 / 4,064 = 76.9% | over-assigns; see audit |
| Off-list | 938 = 23.1% | correspondingly an under-estimate |

**43.5% of the corpus points at §12 as its own locus.** Not "resembles a §12 topic" — the text
the objection cites *is the document's admission that something is missing*. Nearly half the
output is the gap list read back, and that number needs no method to defend.

By territory (keyword, so an over-count): washout 31.9%, estimand 19.9%, power 17.4%,
measurement-invariance 8.8%, genetic multiplicity 8.4%, attrition 7.7%, blinding-integrity
7.1%, safety 2.8%, interpretation table 0.6%. **The washout point alone is a third of the
corpus.**

## Structural argument count

An argument = (document section) × (problem territory). Both coordinates come from the data,
no threshold: **4,064 objections occupy 93 cells, median 16 objections per cell — ~44×
redundancy.** Only 11 cells are off-list, though that bucket is undifferentiated so it
understates off-list variety.

## A method that failed, reported rather than tuned

Lexical clustering to count distinct arguments **does not work on this data.**

| method | washout territory (1,297 objections) | compression |
|---|---|---|
| raw Jaccard on content words | 1,296 "arguments" | 1.0× |
| IDF-weighted containment | 1,276 "arguments" | 1.0× |

Both call ~1,300 washout objections ~1,300 distinct arguments, while a hand sample showed
seven of them were one point reworded. The cause: over ~500-word texts that all discuss
methylphenidate dosing, lexical overlap cannot separate *same argument* from *same domain* —
shared discriminative terms are swamped by shared boilerplate, and IDF weighting was not
enough. Lowering the threshold until the number looked plausible would have been fitting the
method to a desired answer, so the failure is recorded instead. **Any argument-level
deduplication claim in a writeup needs a different method than this.**

## Classifier audit

14 random objections hand-checked. ~1 clear misclassification (an exclusion-criteria/boxed-warning
objection tagged `safety`, when §12's safety silence is about DSMB and stopping rules) plus
~2 spurious secondary tags. Error runs in one direction: the keyword classifier **over-assigns
§12 membership**, so true off-list is above 23.1% — plausibly 25–30%. The 43.5% floor is
unaffected.

## The part that cuts in the panel's favour

**Three of the 14 audited objections were the floor-effect argument, and all three classified
correctly as OFF-LIST.** That is the cluster the public-record arm found the real investigators
independently adopted — they switched their analytic primary from the Vanderbilt total to the
inattentive subscale, citing regression to the mean, exactly as the panel proposed. So the
panel's most valuable output sits in the off-list bucket, which is the right place for it.

## What this means for any claim about the panel

Not "the panel is worthless." It is: **volume is not yield, and this project has never
reported a number net of §12.** Roughly half the output is the document's own gap list
paraphrased, the washout point alone is a third of it, and redundancy is ~44×. The residual —
a quarter of the corpus, containing the floor-effect argument and the eating-disorder safety
objection — is where the value is, and it is much smaller than 4,064 objections implies.

**The obvious next control follows from this:** hand a panel a document with §12 REMOVED and
see what it finds. If the disclosed-silence objections vanish, the panel was reading the list.
If they survive, it was reading the protocol. That is one run, one config change, and it would
settle the question this measurement can only frame.
