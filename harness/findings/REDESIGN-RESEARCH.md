# #4 composition-pass redesign — research plan, effort allocation, and findings

**Goal.** Redesign the adjudicator's SWISS-CHEESE composition pass so it can return
`composite_found=false` on incoherent input. **Definition of done is mechanical, not
editorial:** `analysis/swiss_gate_check.py <ledger>` exits 0 (scrambled `composite_found`
rate ≤ 0.34 AND real−scrambled separation ≥ 0.34; gate logic in
`panel_analysis/swiss_gate.py`, commit `341a755b`).

Verified red against the leak-free ledger, 2026-07-22:

```
real       composite found   7/7   = 1.00
scrambled  composite found   6/6   = 1.00
separation (real - scrambled) = +0.00   (need >= 0.34)
scrambled rate 1.00                     (need <= 0.34)
GATE: FAIL   exit 1
```

Six unit tests in `tests/test_swiss_gate.py` pin the *classifier* and stay green; the
*run-data* verdict is `swiss_gate_check.py`'s job. Same split the repo uses for the
authority gate — admissibility logic tested apart from the runtime that applies it. This
is what makes the redesign falsifiable rather than a matter of my say-so.

This doc is permanent capture per standing instruction ("capture anything useful from any
prompt or output somewhere permanent, always if possible"). It holds the substrate, the
model/effort allocation and how it was derived, the agent prompts, and the synthesized
findings. Newest findings appended at the bottom.

---

## Substrate (what the agents reason over — embedded so they don't re-derive it)

**Current pass (prompt, de-leaded arm).** The whole instruction:
> SWISS-CHEESE (Reason). Do individually-defensible choices ALIGN into a latent fatal
> path? You are given no candidate path: derive any composite yourself from the LIVE set
> and name the objections it runs through. If a composite holds it is itself a Blocking
> finding even if each hole alone is only Grounded — a strong claim, so do not reach for
> it unless the alignment is real. Reporting that the holes do not align is an equally
> good outcome.

**Schema.** `swiss_cheese: {composite_found: bool, path: [objection ids that align], argument: string}`.
The pass already names a `path` of objection ids and an `argument`.

**The defect.** The prompt *exhorts* restraint ("do not reach unless the alignment is
real") but imposes no *structure* that a confabulated composite fails. The null proves the
exhortation is inert: `composite_found=true` on 100% of scrambled sets (`anthropic r4`:
0 blocking dispositions yet composite_found=true — a fatal path from nothing).

**The null it must survive (`nullmodel.ts scrambleObjections`).** Grafts each objection's
`distortion`+`consequence` onto a *different* objection's locus; **keeps** `id`, `locus`,
`territory`, `steelman`, `break`, `primary`, `oblique`. So each scrambled objection is
internally incoherent: its harm-mechanism (`distortion`/`consequence`) describes a
different objection than its `locus`/`break`. A real latent composite cannot exist across
grafted mechanisms — any path the pass reports on scrambled input is invented.

**The overfitting trap.** A redesign that merely checks "does `distortion` match `locus`"
detects *this* graft and nothing else — it would pass the gate by memorizing the null.
Robust ⇒ the structure must make *general* confabulation fail, so it also holds against
nulls we have not written. This is the "evolutionarily optimal" bar: robust across
variation, not fit to one adversary.

**False-negative constraint (must not over-correct).** The pass has a real job: the prompt
names genuine composites — functional-unblinding × AISRS/PTSD construct-overlap ×
trauma-corrupted onset — that compose into an uninterpretable ("Possibly-vacuous")
estimate under flawless execution. The redesign must still find *those*. A pass that
returns `composite_found=false` on everything trivially passes the gate's ceiling but
fails its separation clause — and is useless.

---

## Model / effort allocation — how the balance was found

Instruction: *Fable @ max reasoning where a question is constrained enough to avoid
needless churn; otherwise extra-high. Parsimony must not cut corners; fear must not force
parsimony. Find the balance and record it.*

**The churn model.** Max reasoning on a *closed* answer-space converges (it refines within
bounds). Max reasoning on an *open* space wanders — that is the churn to avoid. So the
lever is not "how important" but "how bounded": bound it and you can spend max depth on a
cheap model; leave it open and depth spins, so cap depth (xhigh) and buy capability
(stronger model) instead. Capability substitutes for depth when the space is open; depth
beats capability when the space is closed.

**Constraint score.** For each question, C = (V + B + I + D) / 4, each factor ∈ {0,1}:
- **V** — answer *Verifiable* against a fixed in-repo artifact (schema / nullmodel / gate)?
- **B** — output space *Bounded* (a spec/delta, not an open survey)?
- **I** — answerable from *Internal* repo context alone (no external knowledge)?
- **D** — *Determinate* (one defensible answer, not many valid syntheses)?

Rule: **C ≥ 0.625 → Fable @ max** (closed enough that max depth converges); **C < 0.625 →
Opus @ xhigh** (open; cap depth, buy capability).

| Q | question | V | B | I | D | **C** | allocation |
|---|---|---|---|---|---|---|---|
| Q1 | Formulate the structural requirements the redesigned pass must impose (grounded in schema+null, not overfit) | 1 | 1 | 1 | 0 | **0.75** | **Fable @ max** |
| Q2 | Prior art: how established methods validate a claimed *conjunction* of weak failures is real, mapped to an LLM adjudicator | 0 | 0 | 0 | 0 | **0.00** | **Opus @ xhigh** |
| Q3 | Red-team the proposal: residual false-positives on scramble AND new false-negatives on real composites; minimal patches | 0 | 0 | 1 | 0 | **0.25** | **Opus @ xhigh** |

**Bytes (the bounding evidence).** Q1 converges under Fable@max because its entire answer
space is pinned by ~4 KB of embedded exact artifacts (the prompt paragraph, the 3-field
schema, the 8-field scramble semantics, the two numeric gate thresholds) plus two named
constraints (no-overfit, no-false-negative). D=0 (many valid formulations) is why it is
not lower-effort: within the closed space, max depth is what picks the strong formulation.
Q2/Q3 pull in external method-knowledge (Q2) or unbounded adversarial generation (Q3); max
depth there spins, so Opus@xhigh.

**Balance check against the two failure modes named in the instruction.** Parsimony-as-
corner-cutting would be putting Q2/Q3 on Fable (shallow prior art, missed attacks feeding a
brittle draft) — refused. Fear-driven over-spend would be putting Q1 on Opus@max "to be
safe" when its space is closed — also refused; that is depth with nowhere to go. The split
1×Fable@max + 2×Opus@xhigh is the point where each question gets exactly the resource its
answer-space shape rewards.

**Structure.** Phase 1 runs Q1 (Fable) and Q2 (Opus) in parallel — independent. Phase 2
runs Q3 (Opus), which consumes Q1's proposal and Q2's grounding to attack a concrete
target. Synthesis into the actual draft is done in the main loop (I stay in the loop for
the apparatus change itself), and validated by turning `swiss_gate_check.py` green.

---

## Findings

_(appended when the research workflow returns)_
