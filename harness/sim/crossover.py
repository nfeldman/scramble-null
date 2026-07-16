#!/usr/bin/env python3
"""Data-generating process for the methylphenidate x trauma crossover.

Why this file exists
--------------------
The panel's confidence gate defines Demonstrated as "worked against a specific locus
with a mechanism showing *which named result it distorts and in which direction*", and
only Demonstrated objections may block. For P1 (power and estimand), P3 (differential
measurement error and construct contamination), and P6 (differential attrition), that
is a quantitative claim about a data-generating process. A language model asked to
supply one will produce a fluent facsimile and then rate itself Demonstrated -- which
is the single failure mode the whole apparatus is built to prevent, arriving through
the front door.

This module is what earns the label. Every function below turns one of those
objections into a number with a sign.

Model
-----
Subject i has PTSD indicator z_i. AISRS response in each period:

    y_ijk = b_i + tau*T + gamma*z_i*T + pi*P + e_ijk

with b_i ~ N(0, sigma_b^2) the subject intercept, e ~ N(0, sigma_e^2) residual,
T the treatment indicator, P the period indicator. Write sigma^2 = sigma_b^2 +
sigma_e^2 for the total AISRS variance and rho = sigma_b^2/sigma^2 for the
within-subject correlation across periods.

The crossover's move is the within-person difference d_i = y(active) - y(placebo),
which cancels b_i and the period effect under balanced sequences:

    Var(d_i) = 2*sigma_e^2 = 2*sigma^2*(1 - rho)

The primary estimand -- the treatment x trauma interaction -- is the *between-groups*
contrast of those within-person differences:

    gamma_hat = mean(d | z=1) - mean(d | z=0)
    Var(gamma_hat) = 2*sigma^2*(1-rho) * (1/n1 + 1/n2)

which is the crux of P1's lead: pairing buys precision on tau, and the interaction
does not inherit it. See `se_ratio_interaction_vs_main` -- the ratio is exactly 2 at
balanced allocation, so the interaction needs 4x the n for the same effect size, and
16x if the interaction is half the size of the main effect.

Units
-----
Everything is in AISRS SD units (sigma = 1 by default). This is deliberate: "0.50 SD"
is uninterpretable until you say *which* SD, and the two readings -- SD of AISRS
versus SD of within-person difference scores -- differ by a factor of
sqrt(2*(1-rho)). At rho=0.5 that factor is exactly 1 and the ambiguity hides; at
rho=0.3 it is 1.18 and at rho=0.7 it is 0.77. `target_in_both_units` prints both so
the ambiguity cannot survive contact with the protocol.

Stdlib only, no numpy. Slower, runs anywhere, no venv.
"""

from __future__ import annotations

import argparse
import math
import random
from dataclasses import dataclass

Z_975 = 1.959963984540054


def phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def z_quantile(p: float) -> float:
    """Inverse standard normal CDF (Acklam's rational approximation).

    Accurate to ~1.15e-9 over (0,1), which is several orders of magnitude better than
    anything the assumptions feeding it deserve.
    """
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0,1)")
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
         3.754408661907416e00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1
        )
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1
        )
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (
        ((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1
    )


# --- analytic ---------------------------------------------------------------


def sd_of_difference(sigma: float, rho: float) -> float:
    """SD of the within-person active-minus-placebo difference."""
    return sigma * math.sqrt(2.0 * (1.0 - rho))


def se_interaction(sigma: float, rho: float, n1: int, n2: int) -> float:
    return sd_of_difference(sigma, rho) * math.sqrt(1.0 / n1 + 1.0 / n2)


def se_main(sigma: float, rho: float, n_total: int) -> float:
    return sd_of_difference(sigma, rho) / math.sqrt(n_total)


def se_ratio_interaction_vs_main(n_per_arm: int) -> float:
    """How much noisier the interaction is than the main effect at the same N.

    Exactly 2.0 at balanced allocation, independent of sigma and rho. This is the
    whole of P1's lead objection in one number: the crossover's efficiency accrues to
    the treatment main effect, and the primary interaction does not inherit it.
    """
    n_total = 2 * n_per_arm
    return se_interaction(1.0, 0.5, n_per_arm, n_per_arm) / se_main(1.0, 0.5, n_total)


def power_interaction(gamma: float, sigma: float, rho: float, n1: int, n2: int, alpha: float = 0.05) -> float:
    se = se_interaction(sigma, rho, n1, n2)
    lam = gamma / se
    z = z_quantile(1 - alpha / 2)
    return 1.0 - phi(z - lam) + phi(-z - lam)


def required_n_per_arm(gamma: float, sigma: float, rho: float, power: float = 0.80, alpha: float = 0.05) -> float:
    z_a = z_quantile(1 - alpha / 2)
    z_b = z_quantile(power)
    return 4.0 * sigma**2 * (1.0 - rho) * (z_a + z_b) ** 2 / gamma**2


def target_in_both_units(target: float, sigma: float, rho: float) -> dict[str, float]:
    """Disambiguate "a 0.50 SD target".

    Returns the effect in AISRS SD units and in difference-score SD units, under both
    readings of which SD the protocol meant.
    """
    sd_d = sd_of_difference(sigma, rho)
    return {
        "if_target_is_in_AISRS_sd": target,
        "  ...that is in difference-score SDs": target * sigma / sd_d,
        "if_target_is_in_difference_score_sd": target * sd_d,
        "  ...that is in AISRS SDs": target * sd_d / sigma,
        "ratio_between_readings": sd_d / sigma,
    }


# --- Monte Carlo with threats ------------------------------------------------


@dataclass
class SimResult:
    mean_gamma_hat: float
    bias: float
    empirical_rejection_rate: float
    mean_retained: float
    true_gamma: float

    def __str__(self) -> str:
        label = "power" if abs(self.true_gamma) > 1e-9 else "type-I error"
        return (
            f"gamma_true={self.true_gamma:+.3f}  gamma_hat={self.mean_gamma_hat:+.3f}  "
            f"bias={self.bias:+.3f}  {label}={self.empirical_rejection_rate:.3f}  "
            f"retained={self.mean_retained:.1f}"
        )


def _logistic(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def simulate(
    n_per_arm: int = 64,
    sigma: float = 1.0,
    rho: float = 0.5,
    tau: float = -0.5,
    gamma: float = 0.0,
    *,
    leakage: float = 0.0,
    loading_ctrl: float = 1.0,
    loading_ptsd: float = 1.0,
    dropout_ctrl: float = 0.0,
    dropout_ptsd: float = 0.0,
    dropout_slope: float = 0.0,
    reps: int = 4000,
    alpha: float = 0.05,
    seed: int = 0,
) -> SimResult:
    """Monte Carlo the interaction estimate under the panel's named threats.

    tau
        True treatment main effect, AISRS SDs. Negative = symptom reduction.
    gamma
        True interaction. Set to 0 to ask whether a threat *manufactures* one.
    leakage
        P1's side-channel. Functional unblinding that biases the active-period rating,
        applied only in the PTSD stratum -- the point being that leakage correlated
        with the moderator lands directly on the interaction rather than on tau.
    loading_ctrl, loading_ptsd
        P3's measurement non-invariance. The AISRS factor loading by stratum. When
        these differ, the scale does not mean the same thing in the two arms, and the
        estimate picks up loading_ptsd*(tau+gamma) - loading_ctrl*tau. Note what that
        expression does with gamma=0: it returns tau*(loading_ptsd - loading_ctrl),
        an interaction manufactured out of a main effect and nothing else, whose size
        grows with how well the drug works.
    dropout_ctrl, dropout_ptsd, dropout_slope
        P6's differential attrition. Baseline log-odds of dropping by stratum, plus a
        slope on the subject's own difference score -- MNAR, since who leaves depends
        on how they responded. The completer analysis is then biased exactly where the
        hypothesis lives.
    """
    rng = random.Random(seed)
    sigma_b = sigma * math.sqrt(rho)
    sigma_e = sigma * math.sqrt(1.0 - rho)
    z_crit = z_quantile(1 - alpha / 2)

    gamma_hats: list[float] = []
    rejections = 0
    retained_total = 0

    for _ in range(reps):
        d_ctrl: list[float] = []
        d_ptsd: list[float] = []
        for z in (0, 1):
            loading = loading_ptsd if z else loading_ctrl
            drop_base = dropout_ptsd if z else dropout_ctrl
            bucket = d_ptsd if z else d_ctrl
            for _ in range(n_per_arm):
                rng.gauss(0.0, sigma_b)  # subject intercept: cancels in the difference
                e_placebo = rng.gauss(0.0, sigma_e)
                e_active = rng.gauss(0.0, sigma_e)
                latent_diff = tau + gamma * z + (e_active - e_placebo)
                d = loading * latent_diff + leakage * z

                if drop_base or dropout_slope:
                    p_drop = _logistic(drop_base + dropout_slope * (-d / sigma))
                    if rng.random() < p_drop:
                        continue
                bucket.append(d)

        if len(d_ctrl) < 2 or len(d_ptsd) < 2:
            continue

        m0 = sum(d_ctrl) / len(d_ctrl)
        m1 = sum(d_ptsd) / len(d_ptsd)
        v0 = sum((x - m0) ** 2 for x in d_ctrl) / (len(d_ctrl) - 1)
        v1 = sum((x - m1) ** 2 for x in d_ptsd) / (len(d_ptsd) - 1)
        est = m1 - m0
        se = math.sqrt(v0 / len(d_ctrl) + v1 / len(d_ptsd))

        gamma_hats.append(est)
        retained_total += len(d_ctrl) + len(d_ptsd)
        if se > 0 and abs(est / se) > z_crit:
            rejections += 1

    n = len(gamma_hats)
    mean_hat = sum(gamma_hats) / n if n else float("nan")
    return SimResult(
        mean_gamma_hat=mean_hat,
        bias=mean_hat - gamma,
        empirical_rejection_rate=rejections / n if n else float("nan"),
        mean_retained=retained_total / n if n else float("nan"),
        true_gamma=gamma,
    )


# --- CLI ---------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(description="Crossover interaction: power and threat bias.")
    ap.add_argument("--n-per-arm", type=int, default=64)
    ap.add_argument("--rho", type=float, default=0.5, help="within-subject correlation across periods")
    ap.add_argument("--tau", type=float, default=-0.5, help="true treatment main effect (AISRS SDs)")
    ap.add_argument("--reps", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    n = args.n_per_arm
    print(f"""
NOTE. Illustrative parameters, not the trial's. The study document is not in this
repo, so nothing below is a claim about §7 -- these are the shapes of the
computations that would settle P1, P3 and P6 once the real numbers exist. Substitute
--rho and --tau from the protocol and the panel's central objections become
arithmetic rather than rhetoric.

n per arm = {n} (i.e. {2 * n} total), alpha = 0.05, two-sided.
""")

    print("1. THE INTERACTION DOES NOT INHERIT THE CROSSOVER'S EFFICIENCY (P1)")
    print(f"   SE(interaction) / SE(main effect) at the same N = {se_ratio_interaction_vs_main(n):.3f}")
    print("   Exactly 2, independent of sigma and rho. So an interaction the same size as")
    print("   the main effect needs 4x the N; one half its size needs 16x.\n")

    print("2. POWER FOR THE INTERACTION, BY TRUE EFFECT AND rho")
    print(f"   {'gamma (AISRS SD)':>18}" + "".join(f"{f'rho={r}':>10}" for r in (0.3, 0.5, 0.7)))
    for g in (0.2, 0.3, 0.4, 0.5, 0.6, 0.8):
        cells = "".join(f"{power_interaction(g, 1.0, r, n, n):>10.2f}" for r in (0.3, 0.5, 0.7))
        print(f"   {g:>18.2f}{cells}")
    print()

    print("3. \"0.50 SD\" IS TWO DIFFERENT TARGETS (P1)")
    for r in (0.3, 0.5, 0.7):
        u = target_in_both_units(0.50, 1.0, r)
        print(
            f"   rho={r}: 0.50 in AISRS SDs = {u['  ...that is in difference-score SDs']:.3f} difference-score SDs; "
            f"0.50 in difference-score SDs = {u['  ...that is in AISRS SDs']:.3f} AISRS SDs"
        )
    print("   The two readings coincide only at rho=0.5. Elsewhere the protocol's target")
    print("   means materially different things and the power calculation cannot be checked")
    print("   until it says which.\n")

    print(f"4. MEASUREMENT NON-INVARIANCE MANUFACTURES AN INTERACTION FROM NOTHING (P3)")
    print(f"   True gamma = 0 throughout. Drug main effect tau = {args.tau}. Only the AISRS")
    print("   loading differs by stratum -- no differential drug effect exists anywhere.")
    for lp in (1.0, 1.1, 1.2, 1.3):
        r = simulate(n_per_arm=n, rho=args.rho, tau=args.tau, gamma=0.0,
                     loading_ptsd=lp, reps=args.reps, seed=args.seed)
        print(f"   loading_ptsd={lp:.1f} vs 1.0 -> {r}")
    print("   The bias is tau*(loading_ptsd - loading_ctrl): it scales with how well the")
    print("   drug works, so the better the treatment, the larger the phantom interaction.")
    print("   Direction and magnitude, against a named result. That is Demonstrated.\n")

    print("5. BLIND LEAKAGE CORRELATED WITH THE MODERATOR (P1's oblique)")
    print("   True gamma = 0; unblinding shifts active-period ratings in the PTSD arm only.")
    for lk in (0.0, 0.1, 0.2, 0.3):
        r = simulate(n_per_arm=n, rho=args.rho, tau=args.tau, gamma=0.0,
                     leakage=lk, reps=args.reps, seed=args.seed)
        print(f"   leakage={lk:.1f} -> {r}")
    print("   Leakage lands on the interaction one-for-one. It is not 'imperfect blinding',")
    print("   it is a bias term on the primary estimand.\n")

    print("6. DIFFERENTIAL MNAR ATTRITION (P6)")
    print("   True gamma = 0.3; PTSD-arm dropout is both higher and response-dependent.")
    for dp, slope in ((0.0, 0.0), (-1.5, 0.0), (-1.5, 0.8), (-1.0, 1.2)):
        r = simulate(n_per_arm=n, rho=args.rho, tau=args.tau, gamma=0.3,
                     dropout_ctrl=-2.5, dropout_ptsd=dp, dropout_slope=slope,
                     reps=args.reps, seed=args.seed)
        print(f"   ptsd_dropout_logodds={dp:+.1f} slope={slope:.1f} -> {r}")
    print("   With slope>0 the completers are a selected subset, selected on the very")
    print("   quantity being contrasted, and the bias sits where the hypothesis lives.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
