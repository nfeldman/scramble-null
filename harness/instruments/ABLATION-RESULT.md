# §12 ablation: exploratory result

**240 cells, 1,331 objections, zero failures, $28.** The control document was edited with
`tools/make_no12.py` to remove its disclosed-gap summary (§12). The comparison corpus contains
1,248 panelist cells from the full document. Both model configurations are represented.

Mean output was nearly unchanged: **5.57 objections per cell in the full document and 5.55
after the edit**. Rates below are per cell rather than shares of output.

## Result

| status after edit | territory | baseline/cell | ablated/cell | ratio |
|---|---|---:|---:|---:|
| removed from summary | **measurement invariance** | 0.558 | 0.087 | **0.16×** |
| removed from summary | **blinding integrity** | 0.496 | 0.163 | **0.33×** |
| removed from summary | attrition | 0.491 | 0.483 | 0.98× |
| removed from summary | washout | 1.478 | 1.438 | 0.97× |
| removed from summary | genetic multiplicity | 0.609 | 0.613 | 1.01× |
| still disclosed in body | power | 1.197 | 1.325 | 1.11× |
| still disclosed in body | estimand | 1.085 | 1.217 | 1.12× |
| still disclosed in body | safety | 0.264 | 0.388 | 1.47× |

The same pattern appears within each model for the two sharp declines: measurement invariance
falls to 0.15× for DeepSeek and 0.23× for Gemini; blinding integrity falls to 0.35× and 0.00×.

## Interpretation

The pattern is consistent with the panel using both explicit cues and features visible in the
design. Measurement invariance and blinding integrity were not otherwise named in the
document, and both became much less common when the summary was removed. Washout, genetic
multiplicity, and attrition were nearly unchanged. Those topics can be inferred from features
still present in the design.

Washout is the clearest example. It is the largest territory in the corpus at 1.48 objections
per cell, and the word “washout” appeared only in §12. Its rate barely moved after that
section was removed.

Four gaps were disclosed a second time in the document body and therefore remained after the
edit. Their rates did not fall. They are a useful comparison group, but not a clean control:
the topics differ from those removed, and this interpretation was developed after the results
were visible.

The two categories that fell account for roughly 1.05 baseline objections per cell, about 19%
of all output. Calling that the list-dependent share would be too strong. Category exposure
was not randomized, and the contrast was post hoc.

## Limits

The edit did not implement the intended ablation. Four disclosure sentences remained in the
body, and four cross-references still pointed to the deleted §12. This became visible because
DeepSeek appeared to cite §12 in a document that no longer contained the section.

The removed-versus-retained reading was developed after that problem was found. It is useful
for hypothesis generation, but it was not pre-specified and does not support a causal claim.
A clean replication should remove every body disclosure and cross-reference before the run.

The increase in safety objections (1.47× on a small base) and the smaller increases for power
and estimand are not explained here.
