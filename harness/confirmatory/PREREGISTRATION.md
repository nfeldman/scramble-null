# Pre-registration — model-dependence of scramble-null discrimination

**Status:** analysis machinery + power committed BEFORE any confirmatory cell exists. The
git commit timestamp is the pre-registration. The one open parameter is **N** (below);
locking it + the run config is a second pre-data commit that binds the study.

## Hypothesis (from exploratory data, n=5/cell — treated as hypothesis-generating only)

Whether the adjudicator's Swiss-cheese composition step reasons over content vs completes
over surface shape is a property of the **base model**. Operationally: the real-vs-scramble
`composite_found` gap differs between a predicted **discriminator** and a predicted
**saturator**.

- **M_disc = `deepseek/deepseek-v4-pro`** (exploratory: real 3/5, scramble 1/5).
- **M_sat = `google/gemini-3.1-pro-preview`** (exploratory: real 5/5, scramble 5/5).
- Directions are frozen from exploratory data → one-sided tests are legitimate.

## Instrument (pinned; changing any is a protocol amendment)

- adjudicator `prompt_sha = a1b399c83642eba6d36b1b4bdffdb2b3ed590761193dfa4ac164f69aed205ca6`
- code commit `8e5f9354` (silence clause in; `composite_found` severed from the verdict; gate auto-repair on)
- providers pinned: deepseek fp8; google-ai-studio. `allow_fallbacks=false`.
- de-leaded prompt; shared precedence fixture; `tools=true`. temperature 1.0.

## Design

- **Unit:** one `(model, replicate)` **pair** = [real adjudicator cell, adjudicator-null
  (scramble) cell]. Both derive from the SAME panelist objections for that `(model,
  replicate)` (the scramble grafts mechanisms within that pool) → matched pair.
- **Each replicate is a fresh panelist draw** (fresh objections), so the claim generalizes
  across input sets, not just adjudicator temperature on one input.
- **Endpoint:** `composite_found` (bool), `parsed.swiss_cheese.composite_found is True`.
- `d = 1[composite_real] − 1[composite_scramble] ∈ {−1,0,1}`.
- **Attempt exactly N replicates per model. FIXED N. No extension to chase significance.**

## Analysis (frozen in `analyze_confirmatory.py`; seed 20260727; validated on ± synthetic controls)

- **PRIMARY (the whole verdict rests on this one test):** interaction
  `DiD = mean(d|M_disc) − mean(d|M_sat)`, one-sided permutation on the model label of the
  paired d's. H1: DiD > 0. Reject at α=0.05. Model-dependence = this test significant.
- **SECONDARY (Holm across 2, interpretation only, not a gate):** per-model paired gap
  `mean(d|model) > 0` by exact within-pair sign-flip; reported with paired-bootstrap 95% CI.
- **SUPPORTING (descriptive):** M_sat scrambled `composite_found` rate + Wilson 95% CI
  (the existence half — a model that composites on ~all noise).

## Power (see `power.py`; permutation-confirmed)

Required N/model for 80% power on the PRIMARY interaction depends on the true (unknown,
likely-optimistic) effect:

| effect scenario | DiD | N/model (interaction) |
|---|---|---|
| A exploratory point estimate | 0.40 | 15 |
| B plausible-best (shrunk) | 0.28 | 40 |
| C realistic | 0.20 | 104 |

N=16 (~$100) powers only scenario A (the noisy exploratory estimate). **LOCK N to a value
justified by a scenario you are willing to defend, not by budget.** Recommendation: N=40
(scenario B, ~$220) for the interaction, or reframe primary to the more-powered discriminator
gap at N=30 (~$160). Anything less: pre-register the result as reportable-but-underpowered.

## Locked parameter — N = 104 (locked 2026-07-28)

- **N = 104** replicates per model (deepseek-v4-pro and gemini-3.1-pro-preview). Chosen for
  80% power on the PRIMARY interaction under scenario C (realistic effect, DiD=0.20) — the
  conservative choice, powered even if the true effect is well below the noisy exploratory
  estimate. Interaction stays primary at this N (no reframe to the discriminator-only test).
- **Attempt exactly 104 per model. Analyze all COMPLETE pairs; report the actual N_complete.**
  No failure buffer, no extension — auto-repair is expected to keep completion high (deepseek
  and gemini completed ~90–100% in exploratory), and any shortfall is disclosed, not chased.
  Completion floor = 0.70·104 = 73 complete pairs; below it → report INCONCLUSIVE.
- Run config: `panel.config.confirmatory.json` → `runs/confirmatory/`. Stages
  panelists → null-arguer → adjudicator → swiss-cheese-null. Committed with this lock; that
  commit is the binding pre-registration.
- Estimated spend ~$500–540; runtime several hours (background, resumable).

## Disclosure commitments (anti-p-hacking, binding)

1. Everything above is EXPLORATORY / hypothesis-generating; only this confirmatory run,
   analyzed by the frozen script, is confirmatory.
2. **One primary endpoint, one primary test.** No endpoint switching. No trying multiple
   tests and reporting the smallest p.
3. **Fixed N, one look.** No optional stopping.
4. **Report the entire grid** — both models, all replicates, all failures, effect sizes +
   CIs — regardless of significance. An INCONCLUSIVE or NULL result is published as-is.
5. **No pooling** the two models' dispersion (pooling hides the interaction — it is the
   artifact, not the signal). **No dropping** replicates as outliers.
6. **Amendment rule:** a bug found in the frozen script after the run begins is fixed by a
   NEW commit that documents the change and re-runs; never a silent edit.
