# Panel harness

Machinery for running `adversarial-design-review-panel.md` as a measured experiment
rather than a single draw, using GitHub Copilot as the model provider.

## Why VS Code and not Zed

Zed is the better editor and it is the one installed here, but the decision was not
close, and it was not about the editor.

The harness needs to pick a model **per request**, programmatically, so that a
(seat × model × replicate) fan-out is a loop rather than an afternoon of clicking.
Only VS Code exposes that:

- **VS Code**: `vscode.lm.selectChatModels({vendor: 'copilot', family})` is a stable,
  documented, extension-facing API. An extension enumerates the models your
  subscription actually entitles you to and drives them directly. This is the whole
  ballgame.
- **Zed**: its `LanguageModelProvider` / `stream_completion()` layer is *internal
  Rust*. Extensions are WASM and cannot reach it. Copilot in Zed is available through
  the Agent panel UI and through ACP agents — both of which are for a human driving
  one conversation, not for a batch fan-out.

So: VS Code, and the model picks live in `panel.models` in settings.

Copilot is also the point, not a convenience. Your capstone named breaking the
all-Claude monoculture as the single highest-value next test, and a Copilot
subscription is the cheapest route to a non-Claude challenger that exists — flat
rate, no second API key, no per-token bill for a 180-cell fan-out.

## Layout

    extension/     VS Code extension. The ONLY stochastic part. Draws samples.
    analysis/      Standard-library Python. Counts them, gates them, refuses to pool
                   the ones that are not comparable. Never calls a model.
    sim/           Standard-library Python. The trial's data-generating process.
    runs/          Append-only ledger (gitignored).

The split is the design. Everything that can be deterministic is deterministic and
tested; the model is confined to the part that genuinely needs judgment.

## What you can run right now, without Copilot

    cd analysis && python3 -m unittest discover -s tests -t .    # 58 tests
    cd sim      && python3 -m unittest discover -s tests -t .    # 22 tests

    cd sim && python3 crossover.py      # P1, P3, P6 as arithmetic
    cd sim && python3 tailrisk.py       # P4 as a Poisson tail

    cd analysis && python3 make_fixture.py ../runs/demo-cells.jsonl
    cd analysis && python3 run_analysis.py ../runs/demo-cells.jsonl

`make_fixture.py` builds a synthetic ledger with six defects planted in it by
construction — a stable objection, a noise objection, a flipping confidence gate, a
zero-lift monoculture, an authority-gate violation, a non-unanimous verdict. If
`run_analysis.py` does not surface all six, the analysis is broken. It found two real
bugs in this code the first time it ran, which is the argument for it.

## Running the panel

1. Put the study document somewhere in the workspace and point `panel.studyDocument`
   at it. **It is not currently in this repo.** Every locus in every frozen prompt
   (§3, §6, §7, §9, §11) points into a file that is not under version control, and
   chain of custody starts there. The harness hashes it and pins the hash to every
   cell; two document versions are never pooled.

2. Build and load the extension:

       cd extension && npm install && npm run compile

   Then open `extension/` in VS Code and press F5 (Extension Development Host).

3. **Panel: Discover Copilot Models** — run this first, always. The published family
   list is stale and entitlements differ per account; the harness enumerates at
   runtime and writes what it found to `runs/models-discovered.json`. Set
   `panel.models` from that output, choosing families from *different vendors* if you
   want the cross-model contrast to mean anything.

4. **Panel: Run Fan-Out** — pick a stage. The seams are load-bearing and the stages
   are separate commands for that reason: read the ledger between them.

       precedence  ->  panelists  ->  null-arguer  ->  adjudicator

   Resumption is automatic: successful cells are skipped, failures retried. The LM API
   is rate-limited and a fan-out is exactly what trips it, so `panel.concurrency`
   defaults to 2 and backoff is the strategy.

5. **Panel: Show Run Status** — cell counts, and a warning if the ledger has picked up
   more than one content key.

Then:

    cd analysis && python3 run_analysis.py ../runs/cells.jsonl --study ../../study-design.md

## What the machinery actually does

**Replicate r on model M is one complete independent panel** — six seats, a
null-arguer, an adjudicator, sliced together. That is what makes k verdicts a sampling
distribution instead of k re-readings of one panel. The headline output is a verdict
*distribution* with an entropy, not a verdict.

**The schema is the authority gate.** The panelist schema has no disposition field, so
"you may not label an objection fatal or blocking" is enforced by there being nowhere
to put it. The gate proper — Demonstrated may block, Grounded may not, Asserted may
never — is a tested pure function in `analysis/panel_analysis/adjudicate.py`, and the
adjudicator is checked against it rather than trusted to remember it. It computes the
*admissible set*; the model picks within it. Whether a Demonstrated objection is
Blocking or merely Repairable is judgment and stays with the model. Whether an
Asserted worry may block is not, and does not.

**Blinding is structural.** The null-arguer's input is built by projecting objection
records onto allowed fields — `confidence` never reaches the prompt. Order is
permuted per-cell with a recorded seed, so position bias is measurable.

**Loci are checked, not believed.** `verify_locus.py` matches claimed quotes against
the study document. An objection that cannot be anchored goes where the panel's own
rule sends it: `concerns-I-could-not-anchor`, not the ledger where it could acquire
standing.

**The simulator is what earns "Demonstrated."** The gate defines it as a mechanism
showing which named result is distorted and in which direction. For P1, P3, P4 and P6
that is a quantitative claim about a data-generating process, and a model asked for one
will produce a fluent facsimile and rate itself Demonstrated — the exact failure the
apparatus exists to prevent, arriving through the front door. `sim/crossover.py`
returns, with signs:

- SE(interaction)/SE(main) = **exactly 2.0**, independent of σ, ρ and n. The
  crossover's efficiency accrues to τ and the primary interaction does not inherit it.
  Same-size interaction needs 4× the n; half-size needs 16×.
- "0.50 SD" is two different targets, differing by √(2(1−ρ)). They coincide *only* at
  ρ=0.5, which is why the ambiguity survives casual reading.
- Measurement non-invariance manufactures an interaction from a true null, with bias
  `τ·(loading_ptsd − loading_ctrl)` — it scales with how well the drug works, so the
  better the treatment the larger the phantom interaction.
- Leakage correlated with the moderator lands on the interaction one-for-one.
- MNAR differential dropout biases the completer estimate; MAR dropout alone does not.

## The weak link, named

`canon.py` decides when two objections are the same objection, and every recurrence
rate depends on it. It blocks on (section, territory), greedy-assigns on token
similarity, and freezes the canon so later replicates are assigned rather than
re-clustered. It has no semantic model: two objections describing one mechanism in
disjoint vocabulary will not match. `SIMILARITY_THRESHOLD = 0.62` is arbitrary and is
the most consequential arbitrary number here.

Run `canon.agreement()` against a second labelling before believing any rate. An
unmeasured matcher is an unmeasured error term, and the statistics downstream will
report its artifacts with confidence intervals.

## Cost

At roughly 50–90k output tokens per seat run, 6 seats × 10 replicates × 2 models is
~120 panelist cells before the null-arguer and adjudicator, and before any
seeded-defect variants. Copilot's flat rate is what makes this thinkable at all, but
the LM API rate limit is the real constraint — expect to run stages across sessions.
Resumption exists for that reason.

k=10 buys less than it looks like: an objection seen 8 times has a Wilson interval of
roughly (0.49, 0.94). Ten replicates separate "always" from "sometimes" and nothing
finer.

## What this cannot fix

Reliability is not validity. Every statistic here measures whether the panel is
*stable*; none measures whether it is *right*. A monoculture can be perfectly
reproducible and uniformly wrong, and `monoculture_diagnostic` is the only function
that even estimates how correlated the raters are. Cross-model replicates narrow that
gap. They do not close it.

Two tests worth more than more replicates, neither built here:

- **A null model for the Swiss-cheese pass.** Feed it permuted or foreign objection
  sets. If it finds a latent fatal path 90% of the time on random input, the pass is a
  story generator and its output carries no information. Nothing currently constrains
  it, and asked whether twenty holes align, a model will always find a way.
- **A known-good negative control.** Run the whole apparatus against a published
  protocol the field accepted. If it returns Possibly-vacuous, its specificity is poor
  — and you learn that from one run rather than from constructing ground truth.
