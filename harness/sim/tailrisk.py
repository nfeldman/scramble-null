#!/usr/bin/env python3
"""P4's actuarial objection, as arithmetic.

"Is the study powered even to OBSERVE the events its stopping rules name?" is not a
matter of opinion. It is a base rate times an exposure, and a Poisson tail.

The claim the panel prompt reaches for -- "self-insured against harms it cannot
detect" -- is either true or false at specific numbers, and a stopping rule written
for an event whose expected count is 0.03 is a rule in name only. That is a
Demonstrated finding or a dead one, and this file is the difference.

Stdlib only.
"""

from __future__ import annotations

import argparse
import math


def expected_events(rate_per_person_year: float, person_years: float) -> float:
    return rate_per_person_year * person_years


def p_at_least(k: int, lam: float) -> float:
    """P(N >= k) for N ~ Poisson(lam)."""
    if k <= 0:
        return 1.0
    # 1 - P(N <= k-1), summed in log space is unnecessary at these magnitudes.
    cum = sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k))
    return max(0.0, 1.0 - cum)


def poisson_ci(observed: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact (Garwood) Poisson interval for a count, via chi-square quantiles.

    Implemented through the gamma quantile by bisection -- no scipy, and the accuracy
    is far beyond what the base rates deserve.
    """

    def gamma_cdf(x: float, shape: float) -> float:
        """Regularized lower incomplete gamma P(shape, x), series + continued fraction."""
        if x <= 0:
            return 0.0
        if x < shape + 1:
            term = 1.0 / shape
            total = term
            n = 1
            while n < 1000:
                term *= x / (shape + n)
                total += term
                if abs(term) < abs(total) * 1e-14:
                    break
                n += 1
            return total * math.exp(-x + shape * math.log(x) - math.lgamma(shape))
        # Lentz's continued fraction for Q, then P = 1 - Q
        tiny = 1e-300
        b = x + 1 - shape
        c = 1 / tiny
        d = 1 / b
        h = d
        for i in range(1, 1000):
            an = -i * (i - shape)
            b += 2
            d = an * d + b
            if abs(d) < tiny:
                d = tiny
            c = b + an / c
            if abs(c) < tiny:
                c = tiny
            d = 1 / d
            delta = d * c
            h *= delta
            if abs(delta - 1) < 1e-14:
                break
        q = math.exp(-x + shape * math.log(x) - math.lgamma(shape)) * h
        return 1.0 - q

    def gamma_quantile(p: float, shape: float) -> float:
        if shape <= 0:
            return 0.0
        lo, hi = 0.0, max(10.0, shape * 4)
        while gamma_cdf(hi, shape) < p:
            hi *= 2
            if hi > 1e9:
                break
        for _ in range(200):
            mid = (lo + hi) / 2
            if gamma_cdf(mid, shape) < p:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    lower = 0.0 if observed == 0 else gamma_quantile(alpha / 2, observed)
    upper = gamma_quantile(1 - alpha / 2, observed + 1)
    return (lower, upper)


def main() -> int:
    ap = argparse.ArgumentParser(description="Expected severe-event counts and observability.")
    ap.add_argument("--n", type=int, default=128, help="participants exposed")
    ap.add_argument("--weeks-exposed", type=float, default=10.0, help="weeks of active exposure per participant")
    args = ap.parse_args()

    person_years = args.n * args.weeks_exposed / 52.0

    print(f"""
NOTE. Illustrative. The study document is not in this repo and these base rates are
placeholders -- P4 is instructed to ground them via Consensus, and the ranges below
are wide precisely because that grounding has not happened. What is NOT a placeholder
is the shape: expected count = rate x exposure, and observability follows from the
Poisson tail. Substitute grounded rates and this settles.

n = {args.n} exposed, {args.weeks_exposed:.0f} weeks active exposure each
=> {person_years:.1f} person-years of stimulant exposure in the whole trial.
""")

    events = [
        ("manic switch", 0.002, 0.02),
        ("stimulant-induced psychosis", 0.001, 0.01),
        ("escalating suicidality", 0.005, 0.03),
        ("serious cardiac event", 0.0005, 0.005),
    ]

    print(f"  {'event':<30}{'rate/py':>16}{'E[count]':>12}{'P(>=1)':>9}{'P(>=2)':>9}{'P(>=3)':>9}")
    for name, lo_rate, hi_rate in events:
        for rate in (lo_rate, hi_rate):
            lam = expected_events(rate, person_years)
            print(
                f"  {name:<30}{rate:>16.4f}{lam:>12.3f}"
                f"{p_at_least(1, lam):>9.3f}{p_at_least(2, lam):>9.3f}{p_at_least(3, lam):>9.3f}"
            )

    print("""
READ. A stopping rule fires on observed events. Where P(>=1) is small, the rule
cannot fire even if the hazard is exactly as feared -- the trial is not underpowered
to *test* the harm, it is unpowered to *notice* it. That is P4's "self-insured
against harms it cannot detect", stated as a probability rather than a metaphor, and
it is checkable the moment the base rates are grounded.

The converse matters too, and the panel should be made to face it: if P(>=1) is high
for the milder events, the stopping rules will fire on noise, and the DSMB will be
adjudicating expected events as if they were signals.
""")

    print("  What a single observed event would license (exact Poisson 95% CI on the rate):")
    for k in (0, 1, 2, 3):
        lo, hi = poisson_ci(k)
        print(
            f"    {k} observed over {person_years:.1f} py -> rate in "
            f"({lo / person_years:.4f}, {hi / person_years:.4f}) per person-year"
        )
    print("""
  The intervals are enormous. Any DSMB inference from single-digit counts in a trial
  this size is a decision under near-total rate uncertainty, which is an argument for
  sentinel dosing or staged rollout -- P4's "reinsurance" -- and against believing the
  stopping rules do the work the protocol says they do.
""")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
