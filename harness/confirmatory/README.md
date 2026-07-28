# Confirmatory study: is content-reasoning a property of the base model?

A pre-registered test of whether an LLM design-review panel's "fatal-flaw" judgment reflects
reasoning over content or completion over surface shape — and whether that is a property of
the **base model** rather than the pipeline. We feed the panel's composition step a
**scramble null**: the panel's own objections, recombined so nothing coheres (each objection's
harm-mechanism grafted onto a different objection's target). A reasoner should stop declaring a
fatal flaw; a shape-completer should not. The confirmatory finding is that some model lineages
discriminate coherent from scrambled input and at least one declares a fatal flaw on ~100% of
pure noise.

Everything here was fixed **before any confirmatory data existed** — see
[`PREREGISTRATION.md`](PREREGISTRATION.md); the git commit that added it is the pre-registration.

---

## Two ways to run this. The one that matters needs no key and no money.

### A. Verify the result — no API key, ~1 minute, fully deterministic

The claim is that you can re-derive **every number in the paper** from the released data with
nothing but Python and numpy:

```bash
cd harness/confirmatory
pip install -r requirements.txt          # numpy only — no torch, no network
python analyze_confirmatory.py data/confirmatory-ledger.jsonl 104
```

The analysis is seed-deterministic: the permutation p-values and bootstrap CIs come out
byte-identical on every machine. `analyze_confirmatory.py` was committed before the data and
is not touched afterward (bugs, if any, are fixed by a documented amendment commit — see the
pre-registration — never a silent edit). It was validated against synthetic positive and
negative controls before the run: SUPPORTS on a planted effect, INCONCLUSIVE on a true null.

You are not trusting our arithmetic — you are re-running it.

### B. Regenerate the data — needs an OpenRouter key, several hours, ~$213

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

- **The analysis is bit-reproducible.** Given the released ledger, `analyze_confirmatory.py`
  produces identical statistics on any machine — fixed seed, deterministic permutation and
  bootstrap. This is the property that matters for auditing the *claim*.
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
