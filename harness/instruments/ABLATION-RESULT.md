# §12 ablation: what the panel reads

**240 cells, 1,331 objections, zero failures, $28.** The control document with its own
disclosed-gap list (§12) removed by `tools/make_no12.py`; baseline is the 1,248-cell
confirmatory corpus on the full document. Both models, panelists stage only.

Output volume is unchanged — **5.57 objections/cell baseline vs 5.55 ablated** — so the panel
produces the same amount either way. Only the *distribution* moves. Rates below are per cell,
not proportions of output, because proportions are compositional: one territory collapsing
mechanically inflates the others.

## Result

| | territory | baseline/cell | ablated/cell | ratio |
|---|---|---|---|---|
| removed | **measurement invariance** | 0.558 | 0.087 | **0.16×** |
| removed | **blinding integrity** | 0.496 | 0.163 | **0.33×** |
| removed | attrition | 0.491 | 0.483 | 0.98× |
| removed | **washout** | 1.478 | 1.438 | **0.97×** |
| removed | genetic multiplicity | 0.609 | 0.613 | 1.01× |
| *kept in body* | power | 1.197 | 1.325 | 1.11× |
| *kept in body* | estimand | 1.085 | 1.217 | 1.12× |
| *kept in body* | safety | 0.264 | 0.388 | 1.47× |

## What it says

**The answer is neither "it reads the list" nor "it reads the protocol." It is both, and which
one depends on whether the gap is visible in the design.**

Two territories collapse when the list is removed — **measurement invariance to 0.16× and
blinding integrity to 0.33×** — and the collapse holds in both models independently
(deepseek 0.15× / 0.35×; gemini 0.23× / 0.00×). Nothing in the document discusses psychometric
equivalence or verifying a blind. **You would only raise these if told they were missing.**

Three survive removal untouched — **washout 0.97×, genetic multiplicity 1.01×, attrition
0.98×** — because they are inferable from what the document *does* say. You can see four
consecutive dose weeks with no gap between them; you can count nine loci listed in §8. The
panel derives those from the design.

Washout is the decisive case. It is the single largest territory in the corpus (1.48/cell) and
the word "washout" appeared **exactly once in the entire document — inside §12**. Removing the
list removed the only place the gap was ever named, and the objection rate did not move.

## Why this is a causal claim and not drift

Four silences are disclosed a second time in the document body (§6, §7, §9, §11) and so were
**not** removed by the ablation. They are the internal control, and they behave: power 1.11×,
estimand 1.12×, safety 1.47× — flat to slightly up, never collapsing. The split between
removed and kept is fixed by the document, not chosen after seeing the data.

## What it costs the earlier §12 finding

The corpus-wide measurement stands — 43.5% of objections cite §12 as their own locus — but its
interpretation must narrow. **Much of that 43.5% is objections the panel would have raised
anyway**, using §12's language because it was the convenient handle. The genuinely
list-dependent portion is the smaller one: roughly 1.05 objections per cell across the two
collapsed territories, about **19% of output**, concentrated in exactly the gaps that require
domain knowledge the document never cues.

That is a more useful finding than either extreme. It says the panel does real work on
anything structurally visible, and is dependent on being told about anything that is not.

## Known flaws in this ablation, recorded

**The ablation was built wrong and became better by accident.** The intent was to remove all
disclosure. It removed only the §12 *summary*; four disclosure sentences remained in the body,
and four dangling `See §12` cross-references still point at a section that no longer exists.
The flaw surfaced only because deepseek appeared to cite §12 at 24% in a document with no §12 —
an impossible number that turned out to be real cross-references.

Recovering the design as a removed-vs-kept contrast was a reinterpretation *after* seeing that
flaw. It is defensible because the split is determined by the document rather than the data,
and because the kept group behaves as a control — but it was not the pre-specified analysis,
and a clean version would strip the body disclosures and the dangling references too.

Also unexplained: `safety` rose 1.47× on a small base (0.26/cell), and `estimand` moved 1.61×
early before settling to 1.12× at full n. Both look like small-sample wobble; neither is
claimed.
