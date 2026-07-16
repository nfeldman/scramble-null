"""Reliability statistics for the panel ledger.

Standard library only, on purpose: this is the half of the machinery that has to be
auditable and reproducible six months from now, and a venv is a dependency the
argument does not need.

Nothing here measures whether the panel is *right*. Every function below measures
whether the panel is *stable*. A monoculture can be perfectly stable and uniformly
wrong; agreement among correlated raters is not evidence. Reliability is necessary,
not sufficient, and `monoculture_diagnostic` is the one function here that tries to
say how correlated the raters actually are.
"""

from __future__ import annotations

import itertools
import math
from typing import Hashable, Iterable, Mapping, Sequence

Z95 = 1.959963984540054

#: Confidence levels, ordered. The ordinal metric in Krippendorff's alpha needs the
#: rank order, and "Demonstrated is two steps from Asserted" is the whole point —
#: a nominal metric would score that disagreement the same as Grounded vs Asserted.
CONFIDENCE_ORDER = ["Speculative", "Asserted", "Grounded", "Demonstrated"]
CONFIDENCE_RANK = {c: i for i, c in enumerate(CONFIDENCE_ORDER)}


def phi(x: float) -> float:
    """Standard normal CDF."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def wilson_ci(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion.

    Used for recurrence rates. Wilson rather than Wald because k/n is routinely 0 or
    n at these sample sizes, where Wald returns a zero-width interval and lies.

    Calibration to keep in view: at n=10, k=8 gives roughly (0.49, 0.94). Ten
    replicates separate "always" from "sometimes" and nothing finer than that.
    """
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    d = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / d
    half = (z / d) * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n))
    return (max(0.0, center - half), min(1.0, center + half))


def krippendorff_alpha_ordinal(units: Iterable[Sequence[int]]) -> float:
    """Krippendorff's alpha with the ordinal difference metric.

    `units` is one sequence of integer ratings per unit — the ratings that the
    coders who rated that unit gave it. Units rated fewer than twice carry no
    agreement information and are dropped.

    Alpha rather than Cohen's kappa for two reasons: replicates give more than two
    raters, and alpha tolerates the missing cells you get when a seat simply does not
    raise an objection in a given replicate.

    Conventional reading: >= 0.80 reliable, >= 0.667 tentative conclusions only.
    Applied to the confidence gate: if alpha on the ratings is below 0.667, then
    "only Demonstrated objections may block" is a coin flip wearing a rule, and every
    verdict downstream of the gate inherits that.

    Returns nan when no unit has two or more ratings.
    """
    data = [list(u) for u in units if len(list(u)) >= 2]
    if not data:
        return float("nan")

    values = sorted({v for u in data for v in u})
    if len(values) < 2:
        # No variance anywhere: every coder used one category. Perfect agreement by
        # convention -- and a result worth looking at directly, since it usually means
        # the scale collapsed rather than that the raters agreed.
        return 1.0

    index = {v: i for i, v in enumerate(values)}
    size = len(values)

    coincidence = [[0.0] * size for _ in range(size)]
    for unit in data:
        m = len(unit)
        counts = [0] * size
        for v in unit:
            counts[index[v]] += 1
        for c in range(size):
            if counts[c] == 0:
                continue
            for k in range(size):
                delta = 1 if c == k else 0
                coincidence[c][k] += counts[c] * (counts[k] - delta) / (m - 1)

    marginals = [sum(coincidence[c]) for c in range(size)]
    n = sum(marginals)
    if n <= 1:
        return float("nan")

    def d2(c: int, k: int) -> float:
        """Ordinal metric: squared distance through the marginal frequencies."""
        lo, hi = (c, k) if c <= k else (k, c)
        s = sum(marginals[g] for g in range(lo, hi + 1)) - (marginals[c] + marginals[k]) / 2.0
        return s * s

    do = sum(coincidence[c][k] * d2(c, k) for c in range(size) for k in range(size)) / n
    de = sum(marginals[c] * marginals[k] * d2(c, k) for c in range(size) for k in range(size)) / (n * (n - 1))
    if de == 0:
        return 1.0
    return 1.0 - do / de


def confidence_alpha(ratings_by_objection: Mapping[Hashable, Sequence[str]]) -> float:
    """Krippendorff alpha over confidence labels, keyed by canonical objection."""
    units = []
    for labels in ratings_by_objection.values():
        ranks = [CONFIDENCE_RANK[l] for l in labels if l in CONFIDENCE_RANK]
        if len(ranks) >= 2:
            units.append(ranks)
    return krippendorff_alpha_ordinal(units)


def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact test p-value for

            |  yes  |  no
        ----+-------+------
        r1  |   a   |   b
        r2  |   c   |   d

    Exact rather than a chi-square or a normal approximation because the counts here
    are single digits by construction -- k=10 replicates per arm -- and every
    approximation to the binomial is wrong in exactly that regime.

    Sums the probability of every table at least as extreme as the observed one, in
    the standard "probability no greater than the observed table" sense.
    """
    n = a + b + c + d
    if n == 0:
        return float("nan")
    row1, col1, row2 = a + b, a + c, c + d

    def pmf(x: int) -> float:
        if x < 0 or x > row1 or col1 - x < 0 or col1 - x > row2:
            return 0.0
        return (
            math.comb(row1, x) * math.comb(row2, col1 - x) / math.comb(n, col1)
        )

    observed = pmf(a)
    # Floating-point slack, or the observed table can fail to count itself.
    tol = observed * 1e-7
    lo = max(0, col1 - row2)
    hi = min(row1, col1)
    return min(1.0, sum(p for x in range(lo, hi + 1) if (p := pmf(x)) <= observed + tol))


def jaccard(a: set, b: set) -> float:
    """Jaccard similarity. Two empty sets are identical, not undefined."""
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def mean_pairwise_jaccard(sets: Sequence[set]) -> float:
    pairs = list(itertools.combinations(range(len(sets)), 2))
    if not pairs:
        return float("nan")
    return sum(jaccard(sets[i], sets[j]) for i, j in pairs) / len(pairs)


def monoculture_diagnostic(
    sets_by_cell: Mapping[tuple[str, str, int], set],
) -> dict[str, float]:
    """The falsifiable test of the panel's central design claim.

    The apparatus asserts that six primaries in tension, each with a disjoint
    secondary, function as six different lenses. If that is true, two different seats
    on one model should produce more different objection sets than one seat produces
    against itself across replicates.

    Keys are (seat, model_family, replicate); values are sets of canonical objection
    ids.

    Three contrasts:

      same_seat_same_model   -- resampling noise. One lens, drawn twice.
      diff_seat_same_model   -- the claimed persona diversity.
      same_seat_diff_model   -- actual model heterogeneity.

    Read it like this. If ``diff_seat_same_model`` is close to
    ``same_seat_same_model``, then six seats are one model wearing six hats: their
    agreement is shared priors, not corroboration, and the panel's convergence means
    nothing. If ``same_seat_diff_model`` is markedly lower than both, the model —
    not the persona — is where the independent measurement actually comes from, and
    the cheapest real improvement is another vendor rather than another seat.

    ``persona_lift`` is the headline: how much further apart two personas are than one
    persona is from itself. At or below zero, the construction rule is decoration.
    """
    same_seat_same_model: list[float] = []
    diff_seat_same_model: list[float] = []
    same_seat_diff_model: list[float] = []

    seats = sorted({k[0] for k in sets_by_cell})
    families = sorted({k[1] for k in sets_by_cell})
    replicates = sorted({k[2] for k in sets_by_cell})

    for family in families:
        for seat in seats:
            group = [sets_by_cell[(seat, family, r)] for r in replicates if (seat, family, r) in sets_by_cell]
            if len(group) >= 2:
                same_seat_same_model.append(mean_pairwise_jaccard(group))

    for family in families:
        for r in replicates:
            group = [sets_by_cell[(s, family, r)] for s in seats if (s, family, r) in sets_by_cell]
            if len(group) >= 2:
                diff_seat_same_model.append(mean_pairwise_jaccard(group))

    for seat in seats:
        for r in replicates:
            group = [sets_by_cell[(seat, f, r)] for f in families if (seat, f, r) in sets_by_cell]
            if len(group) >= 2:
                same_seat_diff_model.append(mean_pairwise_jaccard(group))

    def mean(xs: list[float]) -> float:
        xs = [x for x in xs if not math.isnan(x)]
        return sum(xs) / len(xs) if xs else float("nan")

    within = mean(same_seat_same_model)
    across_seat = mean(diff_seat_same_model)
    across_model = mean(same_seat_diff_model)
    return {
        "same_seat_same_model": within,
        "diff_seat_same_model": across_seat,
        "same_seat_diff_model": across_model,
        # Positive => personas really do diverge more than resampling noise.
        "persona_lift": within - across_seat if not (math.isnan(within) or math.isnan(across_seat)) else float("nan"),
        "model_lift": within - across_model if not (math.isnan(within) or math.isnan(across_model)) else float("nan"),
    }


def distribution(labels: Iterable[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for l in labels:
        counts[l] = counts.get(l, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def normalized_entropy(labels: Sequence[str]) -> float:
    """0.0 when every draw agrees, 1.0 when they are spread evenly.

    Reported next to the verdict distribution. A modal verdict of
    "Showable-with-named-repairs" at 6/10 with high entropy is not a verdict; it is a
    coin flip that happened to land, and reporting it as the panel's finding is the
    failure this whole harness exists to prevent.
    """
    labels = list(labels)
    n = len(labels)
    if n <= 1:
        return 0.0
    counts = distribution(labels)
    if len(counts) <= 1:
        return 0.0
    h = -sum((c / n) * math.log(c / n) for c in counts.values())
    return h / math.log(len(counts))
