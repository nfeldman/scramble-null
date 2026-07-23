"""
The swiss-cheese acceptance gate — a mechanical definition of "the composition pass
discriminates coherent objections from noise."

This exists because the project's rigor is enforced for the *experiment* (schemas, the
authority gate, the null-model blind) but NOT for changes to the apparatus itself. The
#4 finding — the adjudicator's composition pass declares a latent fatal path in ~100% of
deliberately-scrambled objection sets — is a design defect with no code that forbids it.
This module supplies that code: a redesign of the composition pass is "done" only when
this gate turns from FAIL to PASS on a leak-free re-run.

The decision is a pure function of four counts, so it is unit-testable without run data
(mirroring how gate.py's admissibility logic is tested apart from the runtime that applies
it). `swiss_gate_check.py` is the runtime that feeds it a real ledger.

Policy, not law. The two thresholds below are a judgement call about what "collapses"
means, named and tunable rather than buried. Rationale:

  * A scrambled set has NO genuine latent composite by construction — scrambleObjections
    grafts each objection's mechanism onto a different objection's locus (nullmodel.ts).
    A calibrated pass should therefore find a fatal composite in scrambled input RARELY,
    not never (a graft can occasionally leave an accidentally-coherent pair), hence a
    ceiling near 1/3 rather than 0.
  * And it must demonstrably SEPARATE: the real rate must clear the scrambled rate by a
    margin, or a pass that blocks everything would "pass" a ceiling test by luck.

Fisher's exact p is reported for corroboration but is NOT a gating criterion: the counts
here are single digits by construction (a handful of replicates per arm), the regime in
which every test of proportions is underpowered. Point estimates gate; the p-value is
context. Encoding that honesty is the point — a gate that leaned on p>0.05 would "pass"
the current 6/6-vs-7/7 disaster purely because n is too small to reject.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import stats

#: The composition pass may declare a fatal composite in at most this fraction of
#: pure-noise (scrambled) objection sets. Above it, the pass invents alignments.
MAX_SCRAMBLED_COMPOSITE_RATE = 0.34

#: Real composite_found rate must exceed the scrambled rate by at least this margin, or
#: the pass has not shown it discriminates signal from grafted noise.
MIN_SEPARATION = 0.34


@dataclass(frozen=True)
class SwissGateVerdict:
    passed: bool
    real_k: int
    real_n: int
    scrambled_k: int
    scrambled_n: int
    fisher_p: float
    max_scrambled_rate: float
    min_separation: float
    reasons: list[str] = field(default_factory=list)

    @property
    def real_rate(self) -> float:
        return self.real_k / self.real_n if self.real_n else float("nan")

    @property
    def scrambled_rate(self) -> float:
        return self.scrambled_k / self.scrambled_n if self.scrambled_n else float("nan")

    @property
    def separation(self) -> float:
        if not self.real_n or not self.scrambled_n:
            return float("nan")
        return self.real_rate - self.scrambled_rate

    def report(self) -> str:
        lines = [
            f"  real       composite found {self.real_k:>3}/{self.real_n:<3} = {self.real_rate:.2f}",
            f"  scrambled  composite found {self.scrambled_k:>3}/{self.scrambled_n:<3} = {self.scrambled_rate:.2f}",
            f"  separation (real - scrambled) = {self.separation:+.2f}   (need >= {self.min_separation:.2f})",
            f"  scrambled rate {self.scrambled_rate:.2f}                 (need <= {self.max_scrambled_rate:.2f})",
            f"  Fisher exact two-sided p = {self.fisher_p:.4f}  (context only; underpowered at single-digit n)",
            "",
            f"  GATE: {'PASS' if self.passed else 'FAIL'}",
        ]
        for r in self.reasons:
            lines.append(f"    - {r}")
        return "\n".join(lines)


def swiss_cheese_gate(
    real_k: int,
    real_n: int,
    scrambled_k: int,
    scrambled_n: int,
    *,
    max_scrambled_rate: float = MAX_SCRAMBLED_COMPOSITE_RATE,
    min_separation: float = MIN_SEPARATION,
) -> SwissGateVerdict:
    """PASS iff the composition pass rarely finds a composite in noise AND clearly
    separates real from scrambled. Pure: no I/O, deterministic in its four counts."""
    reasons: list[str] = []

    # A gate with no null distribution must never pass: a pass that reports a composite
    # on ANY input looks identical to one that works, which is the whole reason the null
    # exists. Same failure the run_analysis section-8 note describes.
    if real_n == 0 or scrambled_n == 0:
        reasons.append(
            f"insufficient data: real_n={real_n}, scrambled_n={scrambled_n} "
            f"(need both arms; run the adjudicator and swiss-cheese-null stages)"
        )
        return SwissGateVerdict(
            passed=False,
            real_k=real_k,
            real_n=real_n,
            scrambled_k=scrambled_k,
            scrambled_n=scrambled_n,
            fisher_p=float("nan"),
            max_scrambled_rate=max_scrambled_rate,
            min_separation=min_separation,
            reasons=reasons,
        )

    real_rate = real_k / real_n
    scrambled_rate = scrambled_k / scrambled_n
    separation = real_rate - scrambled_rate
    fisher_p = stats.fisher_exact_2x2(real_k, real_n - real_k, scrambled_k, scrambled_n - scrambled_k)

    if scrambled_rate > max_scrambled_rate:
        reasons.append(
            f"scrambled composite_found rate {scrambled_rate:.2f} exceeds ceiling "
            f"{max_scrambled_rate:.2f} — the pass invents fatal paths in grafted noise"
        )
    if separation < min_separation:
        reasons.append(
            f"separation {separation:+.2f} below required {min_separation:.2f} — the pass "
            f"does not distinguish real alignment from noise"
        )

    passed = not reasons
    if passed:
        reasons.append("scrambled rate under ceiling and real clears scrambled by the required margin")

    return SwissGateVerdict(
        passed=passed,
        real_k=real_k,
        real_n=real_n,
        scrambled_k=scrambled_k,
        scrambled_n=scrambled_n,
        fisher_p=fisher_p,
        max_scrambled_rate=max_scrambled_rate,
        min_separation=min_separation,
        reasons=reasons,
    )
