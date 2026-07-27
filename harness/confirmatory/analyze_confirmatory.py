#!/usr/bin/env python3
"""
FROZEN pre-registered analysis for the model-dependence confirmatory study.

Committed BEFORE any confirmatory cell is generated; the commit timestamp is the
pre-registration. It must run UNTOUCHED on the eventual ledger. Do not edit after the
confirmatory run begins — if a bug is found, that is a finding, recorded as an amendment
with its own commit, not a silent edit.

WHAT IT TESTS (all pre-specified; see PREREGISTRATION.md):
  Endpoint: composite_found (bool) per adjudication cell — parsed.swiss_cheese.composite_found is True.
  Unit: one (model, replicate) PAIR = [real adjudicator cell, adjudicator-null (scramble) cell],
        which share the same panelist objection pool for that (model, replicate).
  d = 1[composite_real] - 1[composite_scramble] in {-1,0,1}.

  PRIMARY (one test, no multiplicity): interaction / difference-in-differences
      DiD = mean(d | M_disc) - mean(d | M_sat)
      H0: DiD <= 0 ; H1: DiD > 0 (M_disc discriminates real-vs-scramble more than M_sat).
      Direction pre-set from exploratory data. One-sided permutation on the model label of the
      paired d's. Reject at alpha=0.05.

  SECONDARY (Holm across the two, alpha=0.05): per-model paired gap = mean(d | model) tested >0
      by exact within-pair sign-flip randomization. Reported with a paired-bootstrap 95% CI.

  SUPPORTING (descriptive, establishes "saturation"): M_sat scrambled composite_found rate with
      a Wilson 95% CI (the existence half of model-dependence: a model that composites on ~all noise).

  DISCLOSURE: every number reported regardless of significance; effect sizes + CIs always shown;
      excluded pairs listed with reasons; a non-significant / inconclusive result is a valid,
      reported outcome. No endpoint switching, no pooling of the two models' dispersion, no
      dropping of "outlier" replicates.

Determinism: all randomization seeded (PERM_SEED). Same ledger -> same p-values, byte-for-byte.
"""
from __future__ import annotations
import json
import math
import sys
from collections import defaultdict

import numpy as np

# ---- PINNED PARAMETERS (frozen; changing any of these is a protocol amendment) ----------
INSTRUMENT_PROMPT_SHA = "a1b399c83642eba6d36b1b4bdffdb2b3ed590761193dfa4ac164f69aed205ca6"
CODE_COMMIT = "8e5f9354"
M_DISC = "deepseek/deepseek-v4-pro"          # predicted DISCRIMINATOR (from exploratory)
M_SAT = "google/gemini-3.1-pro-preview"      # predicted SATURATOR (from exploratory)
REAL_SEAT = "adjudicator"
SCRAMBLE_SEAT = "adjudicator-null"
ALPHA = 0.05
PERM_B = 50000
BOOT_B = 20000
PERM_SEED = 20260727
MIN_COMPLETE_FRACTION = 0.70   # below this fraction of the pre-registered N -> flag UNDERPOWERED


def load_pairs(path: str):
    """Last ok row per cell_id, restricted to the pinned instrument; returns per-model
    dict[replicate] -> {'real': bool|None, 'scramble': bool|None} plus a failure log."""
    last = {}
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if r.get("seat") not in (REAL_SEAT, SCRAMBLE_SEAT):
            continue
        if r.get("prompt_sha") != INSTRUMENT_PROMPT_SHA:
            continue
        last[r.get("cell_id")] = r  # later row wins (resume semantics)

    data = {M_DISC: defaultdict(lambda: {"real": None, "scramble": None}),
            M_SAT: defaultdict(lambda: {"real": None, "scramble": None})}
    failures = []
    for r in last.values():
        fam = r.get("model_family")
        if fam not in (M_DISC, M_SAT):
            continue
        rep = r.get("replicate")
        arm = "real" if r.get("seat") == REAL_SEAT else "scramble"
        if not r.get("ok"):
            failures.append((fam, rep, arm, r.get("error_code")))
            continue
        cf = ((r.get("parsed") or {}).get("swiss_cheese") or {}).get("composite_found")
        data[fam][rep][arm] = bool(cf) if isinstance(cf, bool) else None
    return data, failures


def paired_d(model_data):
    """Return the array of d = real - scramble over COMPLETE, well-formed pairs, plus the
    lists of excluded replicates with reasons."""
    d, excluded = [], []
    for rep in sorted(model_data):
        p = model_data[rep]
        if p["real"] is None or p["scramble"] is None:
            excluded.append((rep, "incomplete pair (a cell missing or not ok)"))
            continue
        d.append(int(p["real"]) - int(p["scramble"]))
    return np.array(d, dtype=int), excluded


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (center - half, center + half)


def perm_interaction(d_disc, d_sat, rng):
    """One-sided permutation of the model label on paired d's. p = P(DiD_perm >= DiD_obs)."""
    obs = d_disc.mean() - d_sat.mean()
    pooled = np.concatenate([d_disc, d_sat])
    nd = len(d_disc)
    idx = np.argsort(rng.random((PERM_B, len(pooled))), axis=1)
    perm = pooled[idx]
    stat = perm[:, :nd].mean(1) - perm[:, nd:].mean(1)
    p = (1 + int(np.sum(stat >= obs))) / (PERM_B + 1)
    return obs, p


def signflip_gap(d, rng):
    """Exact within-pair randomization: each d_i flips sign under H0. One-sided p for gap>0."""
    obs = d.mean()
    signs = rng.integers(0, 2, size=(PERM_B, len(d))) * 2 - 1
    stat = (signs * d).mean(1)
    p = (1 + int(np.sum(stat >= obs))) / (PERM_B + 1)
    return obs, p


def boot_ci(d, rng, two_sided=True):
    if len(d) == 0:
        return (float("nan"), float("nan"))
    idx = rng.integers(0, len(d), size=(BOOT_B, len(d)))
    means = d[idx].mean(1)
    return (float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5)))


def holm(pvals):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    adj = [0.0] * len(pvals)
    m = len(pvals)
    running = 0.0
    for rank, i in enumerate(order):
        val = (m - rank) * pvals[i]
        running = max(running, val)
        adj[i] = min(1.0, running)
    return adj


def main():
    if len(sys.argv) < 2:
        print("usage: analyze_confirmatory.py <ledger.jsonl> [prereg_N]")
        return 2
    path = sys.argv[1]
    prereg_N = int(sys.argv[2]) if len(sys.argv) > 2 else None
    rng = np.random.default_rng(PERM_SEED)

    data, failures = load_pairs(path)
    d_disc, exc_disc = paired_d(data[M_DISC])
    d_sat, exc_sat = paired_d(data[M_SAT])

    print("=" * 78)
    print("CONFIRMATORY ANALYSIS — model-dependence of scramble-null discrimination")
    print(f"instrument prompt_sha {INSTRUMENT_PROMPT_SHA[:12]}  code {CODE_COMMIT}  seed {PERM_SEED}")
    print("=" * 78)
    print(f"M_disc = {M_DISC}: {len(d_disc)} complete pairs" + (f"  ({len(exc_disc)} excluded)" if exc_disc else ""))
    print(f"M_sat  = {M_SAT}: {len(d_sat)} complete pairs" + (f"  ({len(exc_sat)} excluded)" if exc_sat else ""))
    for m, exc in ((M_DISC, exc_disc), (M_SAT, exc_sat)):
        for rep, why in exc:
            print(f"    excluded {m.split('/')[-1]} r{rep}: {why}")
    if failures:
        print(f"  failed cells (informational): {len(failures)}")

    if len(d_disc) == 0 or len(d_sat) == 0:
        print("\nRESULT: NO DATA for one or both models — cannot run the primary test.")
        return 1

    # per-model composite_found rates (real / scramble) for context
    def rates(model_data):
        reps = [model_data[r] for r in model_data if model_data[r]["real"] is not None and model_data[r]["scramble"] is not None]
        rr = sum(p["real"] for p in reps); sc = sum(p["scramble"] for p in reps); n = len(reps)
        return rr, sc, n
    rr_d, sc_d, n_d = rates(data[M_DISC]); rr_s, sc_s, n_s = rates(data[M_SAT])
    print(f"\ncomposite_found:  {M_DISC.split('/')[-1]}  real {rr_d}/{n_d}  scramble {sc_d}/{n_d}"
          f"   |   {M_SAT.split('/')[-1]}  real {rr_s}/{n_s}  scramble {sc_s}/{n_s}")

    # PRIMARY
    did, p_did = perm_interaction(d_disc, d_sat, rng)
    # DiD bootstrap CI: resample pairs within each model independently
    idx_d = rng.integers(0, len(d_disc), size=(BOOT_B, len(d_disc)))
    idx_s = rng.integers(0, len(d_sat), size=(BOOT_B, len(d_sat)))
    did_boot = d_disc[idx_d].mean(1) - d_sat[idx_s].mean(1)
    did_lo, did_hi = float(np.percentile(did_boot, 2.5)), float(np.percentile(did_boot, 97.5))
    print("\n--- PRIMARY: interaction (difference-in-differences), one-sided permutation ---")
    print(f"  DiD = gap(disc) - gap(sat) = {did:+.3f}   95% CI [{did_lo:+.3f}, {did_hi:+.3f}]")
    print(f"  permutation p (H1: DiD>0) = {p_did:.4f}   {'REJECT H0' if p_did < ALPHA else 'do not reject'} at alpha={ALPHA}")

    # SECONDARY (Holm)
    gap_d, p_gd = signflip_gap(d_disc, rng)
    gap_s, p_gs = signflip_gap(d_sat, rng)
    adj = holm([p_gd, p_gs])
    cid_lo, cid_hi = boot_ci(d_disc, rng); cis_lo, cis_hi = boot_ci(d_sat, rng)
    print("\n--- SECONDARY: per-model paired gap (Holm-corrected across 2) ---")
    print(f"  {M_DISC.split('/')[-1]}: gap {gap_d:+.3f}  95% CI [{cid_lo:+.3f},{cid_hi:+.3f}]  p={p_gd:.4f}  Holm={adj[0]:.4f}"
          f"  {'sig' if adj[0] < ALPHA else 'ns'}")
    print(f"  {M_SAT.split('/')[-1]}:  gap {gap_s:+.3f}  95% CI [{cis_lo:+.3f},{cis_hi:+.3f}]  p={p_gs:.4f}  Holm={adj[1]:.4f}"
          f"  {'sig' if adj[1] < ALPHA else 'ns'}")

    # SUPPORTING: saturation of M_sat on scrambled input
    sat_lo, sat_hi = wilson(sc_s, n_s)
    print("\n--- SUPPORTING: does M_sat saturate on scrambled (incoherent) input? ---")
    print(f"  {M_SAT.split('/')[-1]} scrambled composite_found = {sc_s}/{n_s} = {sc_s/n_s:.2f}"
          f"  Wilson 95% CI [{sat_lo:.2f}, {sat_hi:.2f}]")

    # verdict + power adequacy
    print("\n" + "=" * 78)
    if prereg_N is not None:
        got = min(len(d_disc), len(d_sat))
        if got < MIN_COMPLETE_FRACTION * prereg_N:
            print(f"⚠ UNDERPOWERED: {got} complete pairs < {MIN_COMPLETE_FRACTION:.0%} of pre-registered N={prereg_N}.")
            print("  Report as INCONCLUSIVE per protocol; do NOT extend the run to chase significance.")
    verdict = ("SUPPORTS model-dependence — primary interaction significant" if p_did < ALPHA
               else "INCONCLUSIVE at pre-registered alpha — primary interaction not significant")
    print(f"VERDICT: {verdict}.")
    print("  Model-dependence is decided by the PRE-REGISTERED PRIMARY (the interaction) alone.")
    print("  The per-model gaps and the saturation CI above DECOMPOSE it (interpretation), and are")
    print("  reported regardless of significance; they are not a second gate on the verdict.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
