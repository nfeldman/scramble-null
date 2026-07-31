# Confirmatory study: model dependence under a scramble perturbation

This pre-registered study asks whether two adjudicator models differ in their response to a
scramble of the pipeline's structured objections. Each objection keeps its target and argument
but receives another objection's harm mechanism and remedy.

The registered model-dependence hypothesis was **not supported**:
DiD = −0.019, 95% CI [−0.152, +0.113], one-sided permutation *p* = 0.674. DeepSeek's
observed paired gap was 0.000 (35/95 positives in both arms). Gemini's was 0.019 (99/104
original, 97/104 scramble).

The construction guarantees reassigned target–mechanism pairings. It does not guarantee that
every graft or every scrambled pool is incoherent, so this repository now describes the arm
as a specificity perturbation rather than a known-answer null.

Everything here was fixed **before any confirmatory data existed** — see
[`PREREGISTRATION.md`](PREREGISTRATION.md); the git commit that added it is the pre-registration.

---

## Two ways to run this

### A. Verify the result: no API key, about one minute

You can re-derive the confirmatory table, intervals, and tests from the released data with
Python and numpy:

```bash
cd harness/confirmatory
pip install -r requirements.txt          # numpy only — no torch, no network
python analyze_confirmatory.py data/confirmatory-ledger.jsonl 104
```

The permutation and bootstrap use a fixed seed. Exact output can still depend on the Python
and numpy environment. `analyze_confirmatory.py` was committed before the data and remains
unchanged. [`ANALYSIS-NOTE.md`](ANALYSIS-NOTE.md) records a wording error: the frozen script
calls its sampled secondary sign-flip test “exact.”

### B. Regenerate the data: OpenRouter key, several hours, about $213

This reproduces the *data*, not just the analysis. It is a **conceptual** replication (see the
reproducibility statement below): the LLM calls are non-deterministic, so you get a fresh
ledger that should show the same qualitative result if the finding is real.

```bash
cd harness
npm --prefix node ci                                      # pinned via node/package-lock.json
export OPENROUTER_API_KEY=sk-or-...                       # your key — the one friction we cannot remove
./run-panel.sh node/panel.config.confirmatory.json        # ~1872 cells, resumable, confirms cost before spending
python confirmatory/analyze_confirmatory.py runs/confirmatory/cells.jsonl 104
```

The only irreducible friction is the key: an OpenRouter account is required to make the model
calls, and we cannot supply that for you.

---

## What is pinned (the instrument identity)

| what | value |
|---|---|
| adjudicator `prompt_sha` | `a1b399c83642eba6d36b1b4bdffdb2b3ed590761193dfa4ac164f69aed205ca6` |
| harness code commit | `8e5f9354` (silence clause in; `composite_found` severed from the verdict; gate auto-repair on) |
| models | `deepseek/deepseek-v4-pro` (predicted discriminator) · `google/gemini-3.1-pro-preview` (predicted saturator) |
| providers | deepseek fp8 quantization; google-ai-studio; `allow_fallbacks=false` |
| control document | NCT01727414 (a **public**, published, completed NIMH trial) |
| runtime | CPython 3.12.13, numpy 2.5.1 (analysis); Node 24.18 (regeneration) |

## Reproducibility statement (honest about what is and is not reproducible)

- **The analysis is seed-deterministic.** Given the released ledger and environment,
  `analyze_confirmatory.py` produces the same statistics. Cross-environment byte identity is
  not claimed.
- **Data generation is conceptually reproducible, not bit-reproducible.** LLM outputs are
  non-deterministic (temperature 1.0, and providers do not guarantee determinism even at
  temperature 0). Re-running path B yields a *different* ledger. Providers and quantization are
  pinned to constrain drift, and each cell records its OpenRouter `generation_id` for
  provenance. Known limitation: the `/generation` provenance lookup was unreliable in our runs,
  so served-provider verification degrades to the pin rather than a per-cell confirmation — this
  is disclosed, not hidden.
- **No pooling, one endpoint, fixed N, one look.** The pre-registration forbids the analyst
  degrees of freedom that turn an underpowered result significant. A null result is reported
  as-is.

## Files

| file | role |
|---|---|
| `PREREGISTRATION.md` | frozen hypotheses, design, tests, N=104, disclosure commitments |
| `analyze_confirmatory.py` | the frozen, numpy-only analysis (primary + secondary + supporting) |
| `power.py` | the power analysis that set N (permutation-confirmed) |
| `requirements.txt` | numpy — the sole verify-path dependency |
| `export_ledger.py` | produces `data/confirmatory-ledger.jsonl` + `data/MANIFEST.json` from a run |
| `data/` | the released ledger (public control only) + provenance manifest |

## Data release & confidentiality

The confirmatory run is on the **public** control (NCT01727414) only; the confidential draft
study never enters this ledger. The released ledger keeps the parsed objections, dispositions,
verdicts, and `swiss_cheese` fields (the inspectable science) and drops the raw token stream and
tool logs for size; `export_ledger.py` refuses to export if any cell references a document other
than the control, as a guard against accidental disclosure.
