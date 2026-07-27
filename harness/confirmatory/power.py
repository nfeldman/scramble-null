#!/usr/bin/env python3
"""
Power analysis for the confirmatory model-dependence study.

PRIMARY TEST (what this powers): a one-sided paired difference-in-differences (DiD)
permutation test of the INTERACTION —

    DiD = gap(M_disc) - gap(M_sat),  gap(M) = P(composite_found | real) - P(... | scramble)

on paired data (real and scramble adjudications share the same panelist objections for a
given (model, replicate), so d_r = composite_real - composite_scramble is a matched pair).
H0: the arm effect does not differ by model (DiD <= 0). Direction is pre-set from
exploratory data (M_disc discriminates more than M_sat), so one-sided is legitimate.

The point of this script is NOT to find the N that makes the exploratory effect significant.
It is to show, honestly, how required N moves with the (unknown, probably-optimistic) true
effect — so N is chosen for a *conservative* effect, before any confirmatory data exist.

Exploratory point estimates (n=5/cell, very noisy): deepseek real 0.60 / scramble 0.20;
google real 1.00 / scramble 1.00. Winner's curse => the true gaps are probably smaller.
We therefore power against SHRUNK effects, not the exploratory ones.

Method: closed-form normal approximation for the DiD of matched proportions (standard,
assumption-light, fast) sweeps the curve; a permutation Monte-Carlo confirms the chosen N so
the number we commit to is validated against the *exact* test the analysis will run.
Independence of real/scramble within a pair is ASSUMED (cov=0) — conservative, since the
shared objection set makes them positively correlated, which only shrinks Var(d) and helps.
"""
from __future__ import annotations
import numpy as np
from math import sqrt

Z_A = 1.6448536269514722   # one-sided alpha = 0.05
Z_B = 0.8416212335729143   # power = 0.80
TARGET_POWER = 0.80

def var_d(p_real: float, p_scr: float) -> float:
    # Var(real - scramble) for two independent Bernoullis (cov=0, conservative).
    return p_real * (1 - p_real) + p_scr * (1 - p_scr)

def analytic_N_interaction(p_rd, p_sd, p_rs, p_ss) -> tuple[float, float, float]:
    """Return (required N per model, DiD effect, pooled var-sum) for the interaction."""
    did = (p_rd - p_sd) - (p_rs - p_ss)
    vsum = var_d(p_rd, p_sd) + var_d(p_rs, p_ss)   # Var(DiD) = vsum / N
    if did <= 0:
        return float("inf"), did, vsum
    n = (Z_A + Z_B) ** 2 * vsum / did ** 2
    return n, did, vsum

def analytic_power_interaction(n, p_rd, p_sd, p_rs, p_ss) -> float:
    did = (p_rd - p_sd) - (p_rs - p_ss)
    if did <= 0:
        return 0.0
    se = sqrt((var_d(p_rd, p_sd) + var_d(p_rs, p_ss)) / n)
    from math import erf
    z = did / se - Z_A
    return 0.5 * (1 + erf(z / sqrt(2)))

def analytic_power_permodel(n, p_real, p_scr) -> float:
    """One-sided paired test that gap = p_real - p_scr > 0 (the discriminator)."""
    gap = p_real - p_scr
    if gap <= 0:
        return 0.0
    se = sqrt(var_d(p_real, p_scr) / n)
    from math import erf
    z = gap / se - Z_A
    return 0.5 * (1 + erf(z / sqrt(2)))

# ---- effect-size scenarios: exploratory (optimistic) -> progressively shrunk -------------
SCENARIOS = {
    #                 disc real, disc scr, sat real, sat scr
    "A exploratory (optimistic; winner's curse likely)": (0.60, 0.20, 1.00, 1.00),
    "B disc shrunk, sat saturated (plausible best real)": (0.55, 0.25, 0.97, 0.95),
    "C realistic (both gaps modest)":                     (0.55, 0.30, 0.90, 0.85),
    "D conservative (small disc gap)":                    (0.50, 0.35, 0.92, 0.88),
}

def sweep():
    grid = [10, 12, 14, 16, 20, 24, 28, 32, 40, 50, 70, 100]
    print("=" * 92)
    print("REQUIRED N PER MODEL (interaction, one-sided, alpha=.05, power=.80) + power at grid N")
    print("=" * 92)
    for name, (a, b, c, d) in SCENARIOS.items():
        nreq, did, vsum = analytic_N_interaction(a, b, c, d)
        print(f"\n{name}")
        print(f"  DiD={did:.2f}  Var(DiD)*N={vsum:.3f}  ->  N_req(interaction) = {nreq:.0f} per model")
        row = "  power@N: " + "  ".join(
            f"{n}:{analytic_power_interaction(n,a,b,c,d):.2f}" for n in grid)
        print(row)
        # discriminator-only paired test (the more-powered secondary framing)
        ndisc = (Z_A + Z_B) ** 2 * var_d(a, b) / (a - b) ** 2 if a > b else float("inf")
        print(f"  [discriminator-only paired gap>0: N_req = {ndisc:.0f} per model]")

def perm_confirm(n, p_rd, p_sd, p_rs, p_ss, M=4000, B=4000, seed=20260727):
    """Confirm analytic power with the EXACT one-sided interaction permutation test."""
    rng = np.random.default_rng(seed)
    hits = 0
    for _ in range(M):
        d_disc = rng.binomial(1, p_rd, n) - rng.binomial(1, p_sd, n)
        d_sat  = rng.binomial(1, p_rs, n) - rng.binomial(1, p_ss, n)
        obs = d_disc.mean() - d_sat.mean()
        pooled = np.concatenate([d_disc, d_sat])
        # permute model labels B times (vectorized): first n vs last n of a shuffle
        idx = np.argsort(rng.random((B, 2 * n)), axis=1)
        perm = pooled[idx]
        stat = perm[:, :n].mean(1) - perm[:, n:].mean(1)
        p = (1 + np.sum(stat >= obs)) / (B + 1)     # one-sided, +1 for validity
        hits += p < 0.05
    return hits / M

if __name__ == "__main__":
    sweep()
    print("\n" + "=" * 92)
    print("PERMUTATION-MC CONFIRMATION of the exact test at candidate N (scenario B, plausible-best)")
    print("=" * 92)
    a, b, c, d = SCENARIOS["B disc shrunk, sat saturated (plausible best real)"]
    for n in [16, 20, 24, 28]:
        pw = perm_confirm(n, a, b, c, d)
        print(f"  N={n:>3} per model -> exact-permutation power = {pw:.3f}")
