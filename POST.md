# A twenty-minute specificity test for LLM review pipelines

Review pipelines are usually judged by the quality of their prose or by how many problems they
find. Neither tells you whether the verdict depends on the content.

There is a simple check for pipelines that produce structured objections and then ask another
model to combine them. Keep each objection's target and argument. Replace its harm mechanism
and proposed fix with those from a different objection. Send the scrambled set through the
same downstream step.

I ran that test on two model configurations. One returned a fatal composite for 97 of 104
scrambled sets. The other returned one for 35 of 95 scrambled sets, exactly the same observed
rate as on the original sets.

## The pipeline

The system reviews clinical-trial designs. Six roles produce structured objections. A separate
pass argues that each objection is non-fatal. An adjudicator rules on the objections and
answers one final question:

> Do the surviving objections form a single path by which the study fails?

The answer is a boolean called `composite_found`.

The output looks like expert review: specific passages, mechanisms, consequences, proposed
repairs, and calibrated confidence labels. That appearance is useful only if the final
decision responds to how those pieces fit together.

## The scramble

Each objection has two broad parts:

1. what is wrong and where;
2. why it matters and what should change.

Within one review pool, I keep the first part and rotate the second part across objections.
Every item receives a donor other than itself.

The adjudicator sees the same fields, vocabulary, confidence values, and aggregate text. What
changes is the original relationship between target and mechanism. A model that evaluates that
relationship should return fewer positive decisions after the scramble.

This is a specificity probe, not a perfect negative control. A graft can make sense by
accident, and the scrambled pools have not been independently rated. The defensible claim is
that the manipulation breaks the original pairings and should reduce the positive rate if
those pairings matter to the decision.

## The result

The confirmatory study used one public clinical-trial design and paired every original
adjudication with a scramble derived from the same panelist output.

| model | complete pairs | original | scramble | paired gap |
|---|---:|---:|---:|---:|
| `deepseek-v4-pro` | 95 | 35/95 | 35/95 | 0.000 |
| `gemini-3.1-pro-preview` | 104 | 99/104 | 97/104 | 0.019 |

The registered hypothesis was that the two models would respond differently to the scramble.
It was not supported: difference-in-differences −0.019, 95% CI [−0.152, +0.113], one-sided
permutation *p* = 0.674.

This does not prove that the arm rates are equivalent. DeepSeek's interval permits moderate
effects in either direction. It does show that the large difference suggested by a
five-replicate pilot did not survive. At 95 complete pairs, DeepSeek's observed rate was 37%
in both arms. Gemini's scramble rate was 93% (Wilson 95% CI [87%, 97%]).

The models have very different positive base rates. In this run, neither showed useful
separation between the original and scrambled pools.

Seven DeepSeek pairs were incomplete and excluded under the registered rule. Six failures
occurred in the scramble arm and one in the original arm, mostly because the response violated
the authority gate. That imbalance belongs in the result: completion may itself respond to
the scramble.

## A second warning about volume

The same corpus contained 6,259 objections. Of those, 3,037, or 48.5%, cited the document's
own list of known gaps.

I removed that section and ran the panelist stage again. Mean output barely changed: 5.57
objections per cell before and 5.55 after. The mix changed.

- Measurement-invariance objections fell to 0.16 of their previous rate.
- Blinding-integrity objections fell to 0.33.
- Washout, attrition, and genetic-multiplicity objections were nearly unchanged.
- Categories still disclosed elsewhere in the document also remained stable or increased.

One interpretation is that the panel inferred gaps visible in the design but relied on explicit
cues for gaps that were not. That is plausible, not settled. The ablation was post hoc and
imperfect: four disclosures and four references to the deleted section remained in the body.
The removed and retained categories are also not exchangeable controls.

The durable point is smaller. Objection count stayed constant after a consequential source of
content was removed. Volume alone was not a useful measure of yield.

## Run it on your pipeline

If your pipeline emits structured intermediate artifacts, the core manipulation is short:

```python
import random

def scramble(items, mechanism_fields, seed=0):
    """Give every item a different item's mechanism fields."""
    if len(items) < 2:
        raise ValueError("need at least two items")

    rng = random.Random(seed)
    order = list(range(len(items)))
    rng.shuffle(order)

    donor = [0] * len(items)
    for position, item_index in enumerate(order):
        donor[item_index] = order[(position + 1) % len(items)]

    return [
        {
            **item,
            **{field: items[donor[i]][field] for field in mechanism_fields},
        }
        for i, item in enumerate(items)
    ]
```

Then:

1. Run original and scrambled artifacts from the same upstream pool.
2. Use the same downstream prompt and decoding settings.
3. Remove internal provenance markers from both arms.
4. Check pool-level length and field distributions.
5. Report paired separation, not just the scramble positive rate.
6. Have a qualified reader rate a sample of scrambles for accidental coherence.

The paired design matters. Comparing unrelated original and scrambled runs adds upstream
variation to the quantity you care about.

## What remains open

This study used two models, one document, one prompt, and one boolean endpoint. It tests the
composition decision, not the quality of individual objections.

The adjudicator prompt asks whether a fatal path exists, which may encourage positive answers
in both arms. A neutral wording arm would test that explanation.

The scramble assumes a closed world. An agent with access to the source document or the
pipeline's provenance can reconstruct relationships that the manipulation was meant to hide.

Most importantly, the scrambled pools still need independent rating. Until then, “broken
target–mechanism pairings” is established by construction; “no valid composite” is not.

## Reproduce the confirmatory result

```bash
git clone https://github.com/nfeldman/scramble-null
cd scramble-null/harness/confirmatory
pip install -r requirements.txt
python analyze_confirmatory.py data/confirmatory-ledger.jsonl 104
```

The command needs no API key. It re-derives the confirmatory table, intervals, and tests from
the released ledger using a fixed seed. The analysis script was committed before the data and
matches its pre-data version.

The short version: if a model is supposed to judge relationships among structured artifacts,
break those relationships while preserving the surrounding form. Then measure whether its
decision changes.
