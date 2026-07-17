"""Threshold sensitivity analysis for the canonicalizer.

The question is not "what is the best threshold" — without ground truth there is no
such thing — but "do the conclusions depend on the threshold I picked". This computes,
across a threshold range and for any similarity function:

  - K, the number of canonical objections (falls as the threshold drops and more merge);
  - LOCAL STABILITY, the pairwise agreement between the labelling at each threshold and
    the one just below it. A plateau (agreement ≈ 1 across a band) is a region where the
    exact value does not matter — the defensible place to sit. A cliff is fragility;
  - when a labelled corpus is supplied, PAIR ACCURACY against the gold clustering, which
    turns "stable" into "stable AND correct" and lets two matchers be compared head to
    head.

Nothing here optimises. It characterises. The plateau and the accuracy band are
reported; the choice of where to sit inside them is a judgement, made in the open.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import canon as canon_mod


@dataclass
class SweepPoint:
    threshold: float
    k: int
    stability_to_prev: float  # agreement with the labelling one step lower; nan at the floor
    # Populated only with a gold-labelled corpus:
    pair_accuracy: float = float("nan")
    same_precision: float = float("nan")  # of pairs the matcher merged, fraction truly same
    same_recall: float = float("nan")  # of truly-same pairs, fraction the matcher merged


def _labelling(objections, threshold, sim_fn):
    mapping, _ = canon_mod.assign(objections, threshold=threshold, sim_fn=sim_fn)
    return mapping


def _gold_labelling(objections) -> dict[str, str]:
    return {str(o["id"]): str(o["gold_cluster"]) for o in objections}


def _pair_scores(pred: dict[str, str], gold: dict[str, str], within_block) -> tuple[float, float, float]:
    """Pair accuracy, and precision/recall of the 'same' decision, over within-block pairs.

    Restricted to pairs the matcher could ever have merged (same block), because a pair
    in different blocks is decided by the blocking, not the similarity function, and
    counting it would credit the wrong component.
    """
    ids = sorted(pred)
    tp = fp = tn = fn = 0
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ids[i], ids[j]
            if not within_block(a, b):
                continue
            same_pred = pred[a] == pred[b]
            same_gold = gold[a] == gold[b]
            if same_pred and same_gold:
                tp += 1
            elif same_pred and not same_gold:
                fp += 1
            elif not same_pred and not same_gold:
                tn += 1
            else:
                fn += 1
    total = tp + fp + tn + fn
    acc = (tp + tn) / total if total else float("nan")
    prec = tp / (tp + fp) if (tp + fp) else float("nan")
    rec = tp / (tp + fn) if (tp + fn) else float("nan")
    return acc, prec, rec


def sweep(
    objections: list[dict],
    thresholds: list[float],
    sim_fn=None,
    gold: bool = False,
) -> list[SweepPoint]:
    """Run the canonicalizer at each threshold and measure movement.

    `gold=True` requires each objection to carry `gold_cluster`.
    """
    from .canon import block_key

    bk = {str(o["id"]): block_key(o) for o in objections}

    def within_block(a: str, b: str) -> bool:
        return bk[a] == bk[b]

    gold_map = _gold_labelling(objections) if gold else None
    points: list[SweepPoint] = []
    prev: dict[str, str] | None = None

    for t in thresholds:
        pred = _labelling(objections, t, sim_fn)
        k = len(set(pred.values()))
        stab = canon_mod.agreement(prev, pred) if prev is not None else float("nan")
        pt = SweepPoint(threshold=t, k=k, stability_to_prev=stab)
        if gold_map is not None:
            pt.pair_accuracy, pt.same_precision, pt.same_recall = _pair_scores(
                pred, gold_map, within_block
            )
        points.append(pt)
        prev = pred

    return points


def plateaus(points: list[SweepPoint], tol: float = 0.98) -> list[tuple[float, float]]:
    """Threshold bands where the labelling is locally stable (agreement ≥ tol).

    The longest band is the defensible region: inside it, the exact threshold is a
    distinction without a difference. Returned as (low, high) threshold pairs.
    """
    bands: list[tuple[float, float]] = []
    start = None
    for i, p in enumerate(points):
        stable = p.stability_to_prev >= tol or p.stability_to_prev != p.stability_to_prev
        if stable and start is None and i > 0:
            start = points[i - 1].threshold
        elif not stable and start is not None:
            bands.append((start, points[i - 1].threshold))
            start = None
    if start is not None:
        bands.append((start, points[-1].threshold))
    return [b for b in bands if b[1] > b[0]]
