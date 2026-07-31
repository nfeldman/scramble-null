# I fed my AI review panel deliberately incoherent input. It found a fatal flaw 93% of the time.

If you are running an LLM-as-judge, a multi-agent review pipeline, or anything that reads a
document and reports problems with it, there is a twenty-minute test you probably have not run.
I ran it. Two frontier models failed.

---

## The setup

I built an adversarial design-review panel for clinical trial protocols. Six personas —
biostatistician, trauma psychiatrist, psychometrician, ethicist, methodologist, pragmatic
trialist — each read a study design and emit structured objections. A separate pass argues no
flaw exists. Then an adjudicator rules on every objection and answers one question:

> Do the surviving objections align into a single path by which this study fails?

That boolean is the output that matters. Any one flaw might be survivable; the question is
whether three of them stack.

The output is good. Specific, cited, hedged, correctly worded. It reads like a real reviewer.

**And that is exactly the problem.** A critique that reads well tells you nothing about whether
it is true. I had built an instrument that returns a confident professional judgment and I had
no idea whether it had any validity at all.

## The test

The clinical people solved this problem decades ago and the answer is a known-answer control.
You cannot evaluate an instrument on cases where you do not know the answer. You need cases
where the correct output is *nothing*.

For open-ended critique that is awkward, because the obvious way to build a negative case —
feed it garbage — produces input that is obviously garbage. The system may reject it because it
*looks* wrong, not because it *is* wrong. You learn nothing about reasoning.

So: **scramble the pipeline's own output and feed it back.**

Take the objections the panel just produced. Keep each one's *target* — the passage it cites,
the argument for why that passage breaks. Graft on a *different* objection's harm mechanism and
proposed fix. Same fields, same vocabulary, same confidence tags, same lengths, same author
voice, same count.

Nothing is missing. Nothing looks broken. But no objection's mechanism belongs to its target
anymore, so **there is no valid "these stack into a fatal path" answer.**

A system reasoning about content should notice and stop declaring a fatal flaw. A system
completing over the *shape* of a serious critique will sail straight through.

The nice property is that the null input is in-distribution and free. It is not crafted
adversarial text — it is the system's own artifacts, recombined.

## What happened

Pre-registered, 104 replicates per model, on a completed and published NIMH trial as the
document. Analysis plan committed to git before any data existed and verified byte-identical
when it ran.

| model | fatal flaw on real input | fatal flaw on **scrambled** input |
|---|---|---|
| `gemini-3.1-pro-preview` | 95% | **93%** (Wilson 95% CI 0.87–0.97) |
| `deepseek-v4-pro` | 37% | **37%** |

deepseek's paired gap is **exactly 0.000** — 35 of 95 in both arms.

**Neither model discriminates.** They differ in base rate, not in judgment. And note the trap:
deepseek's 37%-on-noise looks far better than gemini's 93% until you see it also fires on 37%
of *coherent* input. A low false-positive rate is not evidence of competence. You have to put
the true-positive rate beside it.

I want to be clear about what this cost me. My hypothesis was that this would be
model-dependent — that one of these reasons and one pattern-matches. An early n=5 pilot showed
a gap of +0.40 and I built a whole powered study on it. At n=95 that gap was zero. The pilot
was noise, and the study I designed around it falsified its own premise.

The finding that replaced it is more useful, because it removes the escape hatch. "Some models
reason, some don't" implies a better model fixes it. Two frontier models from different labs,
identical instrument, both fail.

## The second thing, which surprised me more

I counted what the panel was actually objecting to across 6,259 objections.

The study document had a section listing nine gaps it knew it had — no washout period, no power
calculation, no blinding-integrity check, and so on. Standard disclosure.

**48.5% of all objections cited that list as their target.** Nearly half the output was the
document's own confession, handed back.

So I deleted the section and re-ran. And the result split cleanly:

- Objections about gaps **visible in the design** survived untouched. Washout: 0.97×. You can
  *see* four consecutive dose weeks with no interval; the panel infers it whether or not you
  name it. (The word "washout" appeared exactly once in the entire document — inside the
  deleted section.)
- Objections about gaps **the document never cues** collapsed. Measurement invariance: 0.16×.
  Blinding integrity: 0.33×. Nothing in the text discusses psychometrics or verifying a blind,
  so those got raised only when the document said they were missing.

Four gaps disclosed elsewhere in the body acted as an internal control and did not move.

**Volume is not yield.** Output stayed constant at 5.6 objections per cell either way — only
the distribution moved. If your pipeline emits a lot, some meaningful fraction of that may be
your own input read back to you in a more confident font.

## What to do about it

**Run the scramble test on your own pipeline.** If your system emits structured intermediate
artifacts — and most agentic pipelines do — you already have everything you need:

```python
import random

def scramble(items, mechanism_fields, seed=0):
    """Graft each item's mechanism onto a DIFFERENT item's target.

    items:             your pipeline's structured intermediate output (list of dicts)
    mechanism_fields:  keys carrying WHY it matters / what to do. Everything else —
                       the passage cited, the argument — stays with its original item.
    """
    if len(items) < 2:
        raise ValueError("need >= 2 items: a derangement of one element does not exist")
    rng = random.Random(seed)
    n = len(items)
    # Build ONE random cycle over the indices, then send each index to its successor. A
    # single cycle of length n >= 2 has no fixed point, so every item is guaranteed a
    # donor that is not itself, in one pass and with no rejection loop.
    order = list(range(n))
    rng.shuffle(order)
    donors = [0] * n
    for k in range(n):
        donors[order[k]] = order[(k + 1) % n]
    return [{**items[i], **{f: items[d][f] for f in mechanism_fields}}
            for i, d in enumerate(donors)]
```

Feed the result to the same downstream step, with the same prompt, and compare the rate at
which it reports a positive. Two rules that matter more than the code:

**The null must be surface-identical.** Same field set, same lengths, same tone, no provenance
marker the real arm lacks. I leaked a `_scrambled_from` field on my first attempt and had to
throw the run away — it was measuring the marker, not the reasoning. Length is the sneaky one:
in a later instrument my controls came out 32% longer than the real items, which is sortable
without reading.

**Pair it.** Run real and scrambled from the *same* upstream artifacts and compare within pair.
Across-pair comparison buys you noise for free.

## Caveats, because they matter

Two models, one document, one prompt, one boolean endpoint. This is not a general claim about
LLM reasoning.

I did not rule out demand characteristics: the adjudicator is *asked* whether objections
compose into a fatal path, and a prompt that presupposes an answer would produce the same
number. Separating those needs a design I have not run.

The ablation was not pre-specified — I built it wrong (removed the summary, left the same
disclosures in the body), noticed only because a model appeared to cite a section I had
deleted, and recovered it as a removed-vs-kept contrast afterward.

And I tried to run this test on the multi-agent review that redirected the project itself. It
failed twice: the reviewers had filesystem access and simply checked the repo, which is a real
capability but not the thing I was measuring. Sealing that properly is still undone.

## Verify it yourself

Everything reproduces without an API key:

```bash
git clone https://github.com/nfeldman/scramble-null && cd harness/confirmatory
pip install numpy
python analyze_confirmatory.py data/confirmatory-ledger.jsonl 104
```

Seeded permutation and bootstrap, byte-identical output on any machine. The analysis script was
committed before the data and not touched afterward. The released ledger has every parsed
objection, disposition and verdict — 1,861 cells.

You are not trusting my arithmetic. You are re-running it.

---

*The one-line version: before you trust a review pipeline's output, feed it the recombined form
of its own intermediate artifacts and see whether the verdict changes. In the two systems I
measured, it did not.*
