#!/usr/bin/env bash
#
# run-panel.sh — run the whole de-leaded panel pipeline in one command.
#
# The key is never hardcoded, printed, or logged. Provide it one of two ways:
#   export OPENROUTER_API_KEY=sk-or-...                             # already in your env
#   export OPENROUTER_OP_REF='op://Private/OpenRouter/credential'   # read via 1Password
#
# Usage:
#   ./run-panel.sh                              # control config (calibration run)
#   ./run-panel.sh node/panel.config.trace.json # the real study, once you're ready
#   ./run-panel.sh <config> --yes               # skip the confirm-before-spend prompt
#   ./run-panel.sh <config> --dry-run           # stop after the cost estimate (also: DRY_RUN=1)
#
# Safe to re-run: successful cells are skipped, only failures retry.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NODE_DIR="$HERE/node"
ANALYSIS_DIR="$HERE/analysis"

# --- args -------------------------------------------------------------------
CONFIG="node/panel.config.example.json"
ASSUME_YES=0
case "${DRY_RUN:-0}" in 1 | true | yes | Y | y) DRY_RUN=1 ;; 0 | "") DRY_RUN=0 ;;
  *) echo "DRY_RUN must be 1/true/yes or 0 (got '$DRY_RUN')" >&2; exit 2 ;;
esac
saw_config=0
for a in "$@"; do
  case "$a" in
    --yes) ASSUME_YES=1 ;;
    --dry-run) DRY_RUN=1 ;;
    -*) echo "unknown flag: $a" >&2; exit 2 ;;
    *)
      if [ "$saw_config" = 0 ]; then CONFIG="$a"; saw_config=1
      else echo "unexpected argument: $a" >&2; exit 2; fi ;;
  esac
done
CONFIG="${CONFIG#node/}" # accept "foo.json" or "node/foo.json"

# --- cheap checks BEFORE the key (so the 1Password prompt only fires on a real go) ---
CFG_PATH="$NODE_DIR/$CONFIG"
[ -f "$CFG_PATH" ] || { echo "config not found: $CFG_PATH" >&2; exit 1; }

cd "$NODE_DIR"
echo "==> compiling"
npm run compile >/dev/null # compile runs with NO key in its environment

# studyDocument + outputDir, resolved by the CLI relative to node/. JSON.parse, not
# require(): never executes the file, and lets us reject an absent value before spending.
{ read -r STUDY; read -r OUTDIR; read -r HAS_PREC_FIXTURE; } < <(node -e '
  const fs = require("fs");
  const c = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));
  const need = (k) => { const v = c[k]; if (!v || typeof v !== "string") { process.stderr.write(k + " missing/invalid in config\n"); process.exit(3); } return v; };
  console.log(need("studyDocument"));
  console.log(need("outputDir"));
  console.log(c.precedenceFixture ? "yes" : "no");
' "$CFG_PATH")

# A shared conspectus replaces the precedence stage; running it would pay for cells
# nothing reads (planCells refuses it outright).
STAGES=(precedence panelists null-arguer adjudicator swiss-cheese-null)
if [ "$HAS_PREC_FIXTURE" = "yes" ]; then
  STAGES=(panelists null-arguer adjudicator swiss-cheese-null)
fi
LEDGER="$NODE_DIR/$OUTDIR/cells.jsonl"

count_ok() {
  if [ -f "$LEDGER" ]; then grep -c '"ok":true' "$LEDGER" 2>/dev/null || true; else echo 0; fi
}

# --- the key (last cheap step; 1Password biometric prompt only reached here) ---
if [ -n "${OPENROUTER_API_KEY:-}" ]; then
  :
elif [ -n "${OPENROUTER_OP_REF:-}" ]; then
  echo "==> reading key from 1Password ($OPENROUTER_OP_REF)"
  OPENROUTER_API_KEY="$(op read "$OPENROUTER_OP_REF")"
  export OPENROUTER_API_KEY
else
  cat >&2 <<'MSG'
No OpenRouter key found. Provide it (it is never printed or logged):
  export OPENROUTER_API_KEY=sk-or-...
or, to read it from 1Password at run time:
  export OPENROUTER_OP_REF='op://<vault>/<item>/credential'
MSG
  exit 1
fi

# --- cost preview (no spend) ------------------------------------------------
already_ok="$(count_ok)"
echo ""
echo "==> config: $CONFIG   ->   $OUTDIR"
[ "$already_ok" -gt 0 ] && echo "==> ledger already has $already_ok ok cells; a re-run only pays for the rest."
echo "==> cost preview — the two dominant stages (precedence + panelists), no spend:"
echo "    (null-arguer, adjudicator and the swiss-cheese-null control follow and add more)"
for s in "${STAGES[0]}" panelists; do
  node out/cli.js --config "$CONFIG" --stage "$s" --dry-run
done

if [ "$DRY_RUN" = "1" ]; then
  echo "DRY_RUN — stopping after the estimate. Nothing was spent."
  exit 0
fi

# --- confirm (names exactly what it will spend on) --------------------------
if [ "$ASSUME_YES" != "1" ]; then
  printf '\nProceed with the paid run of %s -> %s ? [y/N] ' "$CONFIG" "$OUTDIR"
  read -r ans
  case "$ans" in y | Y | yes | YES) ;; *) echo "aborted — nothing spent."; exit 0 ;; esac
fi

# --- the run ----------------------------------------------------------------
# Stages are ordered; each consumes the ledger the last one wrote. A stage that
# reports failed cells does not abort the pipeline (the ledger is resumable), but
# if the FIRST stage adds no successful cells at all, something is fundamentally
# wrong (bad key/roster/network) and we stop before spending on later stages.
ok_before_precedence="$(count_ok)"
for stage in "${STAGES[@]}"; do
  echo ""
  echo "======================================================================"
  echo "==> stage: $stage"
  echo "======================================================================"
  stage_rc=0
  node out/cli.js --config "$CONFIG" --stage "$stage" || stage_rc=$?
  if [ "$stage_rc" != 0 ]; then
    echo "!! stage '$stage' reported failures (rc=$stage_rc). Cells are resumable;"
    echo "!! re-run this script to retry them. Continuing."
  fi
  if [ "$stage" = "${STAGES[0]}" ] && [ "$stage_rc" != 0 ] && [ "$(count_ok)" -le "$ok_before_precedence" ]; then
    echo "!! No new successful cells in the first stage — bad key, model roster, or"
    echo "!! network. Stopping before spending more."
    exit 1
  fi
done

# --- what actually happened -------------------------------------------------
read -r N_OK N_FAIL SPENT < <(node -e '
  const fs = require("fs"), p = process.argv[1];
  if (!fs.existsSync(p)) { console.log("0 0 0.0000"); process.exit(0); }
  let ok = 0, fail = 0, cost = 0;
  for (const l of fs.readFileSync(p, "utf8").split("\n")) {
    if (!l.trim()) continue; let r; try { r = JSON.parse(l); } catch { continue; }
    r.ok ? ok++ : fail++;
    if (typeof r.cost_usd === "number") cost += r.cost_usd;
  }
  console.log(ok, fail, cost.toFixed(4));
' "$LEDGER")

echo ""
echo "==> ledger: $N_OK ok, $N_FAIL failed cells. Actual spend so far: \$$SPENT"
if [ "$N_FAIL" -gt 0 ]; then
  echo "!! $N_FAIL cells failed — the analysis below covers a PARTIAL grid."
  echo "!! Re-run this script to retry the failures before trusting the numbers."
fi

# --- analysis (local, free). On failure, hand back a copy-paste re-entry. ----
echo ""
echo "==> analysis"
cd "$ANALYSIS_DIR"
# Prefer the ML venv so the default (auto) matcher is the MedCPT cross-encoder, not the
# difflib fallback. difflib was proven useless on this task; running the analysis under
# system python (no torch) would silently degrade the recurrence/monoculture sections.
PY=python3
[ -x "$ANALYSIS_DIR/.venv-ml/bin/python" ] && PY="$ANALYSIS_DIR/.venv-ml/bin/python"
ANALYZE=("$PY" run_analysis.py "$LEDGER" --study "$NODE_DIR/$STUDY" --canon "$NODE_DIR/$OUTDIR/canon.json")
if ! "${ANALYZE[@]}"; then
  echo ""
  echo "!! analysis failed (likely a local python/env issue — no spend involved)."
  echo "!! Re-run just the analysis, no key or confirmation needed:"
  echo "     cd $ANALYSIS_DIR && ${ANALYZE[*]}"
  echo "   Add --matcher medcpt-ce (needs .venv-ml) for semantic canonicalization,"
  echo "   or --check-citations to resolve every cited source over the network."
  exit 1
fi

echo ""
echo "Done. Ledger: $LEDGER   Spend: \$$SPENT"
