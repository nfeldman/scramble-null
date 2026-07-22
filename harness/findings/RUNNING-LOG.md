# Running findings log — negative-control calibration

Chronological working log for the calibration effort against the negative control
(NCT01727414: does ADHD subtype moderate methylphenidate response?). Newest entry
last. The polished conclusion lives in [`../CALIBRATION-VERDICT.md`](../CALIBRATION-VERDICT.md);
this file is the audit trail of how it changed, including where earlier conclusions
were wrong. Every number here is traceable to a ledger under `runs/` (gitignored) or
a commit.

Confidence tags: **Demonstrated** (verified in data/code this session), **Grounded**
(computed but underpowered or partial), **Asserted** (reasoned, not yet measured).

---

## 2026-07-20 — first control run + verdict (leaky)

`CALIBRATION-VERDICT.md` written against the first run. Pre-registered bar was
"near-zero blocks, swiss-cheese collapses, persona_lift survives model_lift"; scored
**zero of three**. Prediction #4 (swiss-cheese) recorded as **FAILED — did not
collapse**, Fisher p=0.46, "the adjudication stage is a story generator."

That run was partial and key-limited (25× HTTP 403) and mixed a stale 10-replicate
trauma-prompt era with the new 5-replicate portable prompt; the doc-version guard
fired 60× refusing to pool them. Treat its rates as directional. **[Demonstrated]**

## 2026-07-21 — prediction re-score against the ledger (dedup by cell_id)

Recomputed current-state from the ledger (last ok row per `cell_id`), which corrects
naive tallies. **[Demonstrated]**

- Run state: panelist 211 ok / 29 fail (P5 31/9, P6 20/20 — both on HTTP 403 key
  limit, structural not transient); adjudicator 14 ok = **7 real + 7 swiss-null**
  (the null seat `adjudicator-null` was being lumped under `adjudicator`); null-arguer
  7 ok; precedence 40 (stale — the fixture skips this stage now).
- Panelist objection counts: n=211, min 2 / median 7 / max 11. **No 40-count
  collision** → the seat-qualified-id fix is holding.
- Confidence mix across 1402 panelist objections: Grounded 804, Demonstrated 409,
  Asserted 156, Speculative 33. **Demonstrated is 29%, not rare** — revises the
  earlier "Demonstrated rare" prediction (falsified).
- Real adjudicator (7 cells): verdicts 3 Showable / 4 Underspecified-blocking;
  dispositions BLOCKING 22, REPAIRABLE-PREREGISTRATION 131, OPEN-QUESTION 82,
  MONITORABLE 2.
- Swiss-null (7 cells, **leaky**): 1 Showable / 6 Underspecified-blocking; BLOCKING
  20, REPAIRABLE 145, OPEN-QUESTION 55, MONITORABLE 7. Near-identical to real →
  this is what "did not collapse" was built on.
- Lineage split noticed: on the real arm **Anthropic barely blocks (0–1), OpenAI
  does all the blocking (2–11)**. "The panel blocks the control" is really "the
  OpenAI adjudicator does." **[Demonstrated]**

## 2026-07-22 — the swiss-cheese verdict was confounded: `_scrambled_from` leak

Reconstructed the exact objection arrays fed to paired real/null adjudicator cells by
calling the harness's own `assembleUpstream` (not re-deriving it). **[Demonstrated]**

**Finding.** The swiss-cheese null grafts each objection's `distortion`+`consequence`
onto a mismatched locus (genuinely destructive — 100% grafted: 48/48, 51/51, 42/42
across the pairs checked) **and stamps `_scrambled_from` on every objection**. Nothing
stripped that field before serialization, so the adjudicator-null's prompt carried a
machine-obvious "this was tampered with" flag on 100% of objections that the real arm
never has. A null the model can detect by a marker instead of by incoherence measures
the marker, not the reasoning — so the 2026-07-20 swiss-cheese comparison was
**confounded**, and #4's "story generator" verdict rested on it.

Contrast with `projectForNullArguer`, which correctly strips `confidence` structurally
for the null-arguer; the same discipline was simply never applied on the
adjudicator-null path.

**Fix — commit `bbd6b445`.** Added `stripInternalFields()` (drops any `_`-prefixed key)
and applied it to the single prompt-serialized copy used by both downstream branches.
`order` and id-qualification still read the full objects; only what reaches the model is
projected. Verified against the control ledger: `_scrambled_from` 48→0 on both arms,
graft intact (still destructive), field sets now byte-identical. New `plan.test.ts` pins
all four properties (suite 44→49) so the leak can't silently reopen. **[Demonstrated]**

**Scaffolding — commit `9c9c7f51`.** `content_key` is unchanged by the fix (it bundles
prompt/envelope/doc, not assembly logic), so a plain resume would treat the leaky null
cells as done. Instead: `tools/seed_null_rerun.py` copies the control ledger minus its
`adjudicator-null` rows into a fresh dir (panelists, null-arguer, and the 7 real
adjudicator cells retained → 1:1 pairing, original run untouched);
`panel.config.null-rerun.json` runs only the `swiss-cheese-null` stage against it;
`tools/pair_null.py` reports the paired BLOCKING counts.

## 2026-07-22 — leak-free swiss-cheese re-run (n=6)

Re-ran only the swiss-cheese-null stage on leak-free inputs. Two rounds: round 1 gave
5 ok + 2 real failures; a retry recovered anthropic r1 (transient `SchemaInvalid`).
Total spend ~$6.63. **[Demonstrated]**

Apples-to-apples on the identical cells (BLOCKING dispositions):

| | BLOCKING | ratio vs real |
|---|---|---|
| real adjudicator | 17 | — |
| **leaky** null (2026-07-20 method) | 17 | **1.00** (perfect tie) |
| **leak-free** null (this re-run) | 10 | **0.59** |

Per-cell (n=6): real 3/6 blocking verdicts, null 5/6. anthropic r1 concordant
`Showable / 0 blocks` — the null was handed scrambled objections and **correctly
declined to block**. Both Anthropic cells that were `Showable` on the real arm flipped
to `Underspecified-blocking` on the scramble; gpt r3 went the wrong way (2→4). Noisy.

**Revised reading of #4.** The 2026-07-20 tie (17 vs 17, 1.00) was **substantially the
leak**. De-leaked, the null blocks ~41% less than the real arm and on one cell fully
saw through the scramble. So the adjudicator **partially discriminates** coherent from
incoherent objections — *not* the "story generator" the leaky number implied. But it
does **not** cleanly collapse either: it still lands 10 blocks and returns a blocking
verdict on 5/6 cells. Honest state: **partial discrimination, never certifies garbage,
noisy, underpowered.** **[Grounded — n=6, 2 lineages, BLOCKING-disposition metric not
the original `composite_found` Fisher test.]**

Caveat carried forward: this measured BLOCKING dispositions via `pair_null.py`, not the
`composite_found` metric behind #4's Fisher p=0.46. A full re-run through
`run_analysis.py` on leak-free inputs is needed to revise that specific statistic. Until
then #4 is **downgraded from FALSIFIED-as-story-generator to open/partial**, not cleared.

**Authority gate is now doing visible work.** openai r5 failed `AuthorityViolation`
twice (persistent across retries): on incoherent input the model repeatedly attempts an
inadmissible block (blocking a non-`Demonstrated` objection) and the runtime gate
(commit `64a78da6`) rejects it. The 2026-07-20 verdict's "146 authority-gate violations"
were counted *before* runtime enforcement; that persistent r5 failure is the enforcement
working. Its *failure* is the datapoint — not retried further. **[Demonstrated]**

### Still open after this

- **#4 needs the `composite_found` metric re-run**, not just BLOCKING counts, to revise
  the Fisher test directly.
- **Only 2 of 4 lineages** ever reached the adjudicator (Google/DeepSeek died on 403s),
  so the monoculture diagnostic (#3) and any Anthropic-vs-OpenAI block-rate split are
  still under-sampled.
- **Contamination** (stale 10-rep cells) remains in `control-deleaded`; a clean full
  re-run wants a purged ledger + reset key.
- Pre-existing open items from the verdict doc unchanged: unanchored objections in the
  standing-eligible ledger, overclaimed (directly-read) sources, lost provider
  provenance.
