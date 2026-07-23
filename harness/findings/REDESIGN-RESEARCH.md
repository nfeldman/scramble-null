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

## Findings — 2026-07-22 research round (workflow `wf_c1aeaa2c-62b`)

3 agents, 0 errors, 263k subagent tokens, ~19 min. Q1 Fable@max; Q2, Q3 Opus@xhigh.

### Two factual corrections, both verified against source before recording

1. **`consequence` is a REMEDY, not an effect** (Q1; verified at
   `adversarial-design-review-panel-deleaded.md:210-211`). Verbatim:
   `distortion: which named result it biases + direction, or "renders uninterpretable"` /
   `consequence: ONE concrete, minimal design change that would address it`.
   **The substrate section above said "the effect" and was wrong — my error, in the brief
   I wrote and handed to the agents.** Consequence: any design chaining "A's *consequence*
   enables B" chains through *fixes*. Chain through `distortion`; use `consequence` only
   for a repair counterfactual. An agent reading the source corrected the brief it was given.
2. **`ADJUDICATOR_ENVELOPE` is at `harness/node/src/schema.ts:327`**, not `prompts.ts:327`
   (Q3 correcting Q1; verified — `prompts.ts` is 93 lines). Validator to extend is
   `schema.ts:202-210`.

### Verdict: the drafted design is REJECTED. Do not ship it.

Q3 red-teamed Q1's proposal with **simulation, not opinion** — replaying the actual
`nullmodel.ts` derangement 400× over real 40-objection pools drawn from the ledger:

> "No. It will not turn the gate green, and on the ledger's own evidence it risks
> **inverting the sign of the separation**."

**The structural defect — conjunctive per link, existential over the pool.** Every
requirement is per-link or per-member, but a composite is an *existential* over ordered
pairs and the model picks the pair. Live sets run 15–48 objections (median ~41) ⇒ ~1,600
candidate ordered pairs, and `path.length>=2` needs exactly **one** surviving link.
Measured: 23.3% of individual grafted objections pass as an acting side, and **100.0% of
scrambled cells contain at least one fully satisfiable link**. Every requirement *prunes*
(drops a member, deletes a link) rather than *negates*, so `composite_found=false` never
fires. Projected scrambled ≈ **0.6–0.8**, nowhere near the ≤0.34 ceiling.

**It also fails from the REAL side, worse than Q1's own self-critique predicted.**
`LOAD-BEARING`'s drop rule ("if the composite stands when this repair lands, that objection
is decoration") is a **sufficiency** test, but an AND-composite is a claim of **necessity**.
It prunes *both* of the ledger's strongest real composites and the protocol's named
must-find composite — all three explicitly say no single repair restores interpretability,
which is the signature of a genuine conjunction. It penalizes the real arm *asymmetrically*:
honest composites volunteer that one repair does not suffice; confabulated ones do not.
Projected real ≈ 0.29–0.43 ⇒ separation ≈ 0 or **negative**.

**Constraint 1 (no overfitting) is violated.** The two discriminating requirements
(`follows_from`, the consequence counterfactual) are keyed to exactly the two fields *this*
null grafts. Against a `break`-grafting null, an unrelated-protocol set, or a wholesale
fabricated objection, they pass ~100%. `DEFEAT` is sourced from `needs_verify`, which the
graft **preserves** and which is non-empty on 100% of 1,399 measured objections — it
contributes **zero bits**. It is a fluency tax, not a filter.

**A structural point that constrains any fix:** an analysis-side (`harness/analysis/`)
check runs *post hoc* and therefore **cannot lower `composite_found`** — so it cannot move
the gate metric at all. Anything intended to force `composite_found=false` must be enforced
at the **write point** in `cli.ts`, exactly as the authority gate already is.

### The direction that survives: forced census (Q3's top patch + Q2's spine)

Convert the composite from an **existential search** into a **forced census**, so the model
loses the freedom to quietly discard the 38 incoherent objections and defend only the 2 that
happen to cohere:

1. Adjudicator declares `TARGET` **first**.
2. The candidate set is **mechanical, not chosen**: every LIVE objection whose `distortion`
   names that target.
3. A required `excluded` array must account for **every** candidate not on the path, each
   with one reason from a closed set: `NO_SHARED_VARIABLE` /
   `DISTORTION_DOES_NOT_FOLLOW_FROM_ITS_OWN_LOCUS` / `REPAIR_LEAVES_COMPOSITE_UNCHANGED` /
   `SUBSUMED_BY_PATH_MEMBER`.
4. Force `composite_found=false` when the model itself files >~40% of candidates under
   `DISTORTION_DOES_NOT_FOLLOW_FROM_ITS_OWN_LOCUS`.

**Why this is adversary-independent** — and the reason it answers Constraint 1 where the
rejected design did not: it measures a property of the **input**, via the model's own
bookkeeping, rather than a property of the argument. A break-grafting null, an
unrelated-protocol set, and a wholesale-fabricated objection all produce the same elevated
incoherence signature; a real pool does not.

Q2's independent top recommendation converges on the same spine — **minimal cut sets** from
fault-tree analysis: a declared top event plus a two-directional leave-one-out table
(NECESSITY: patching this hole alone dissolves the top event; INDIVIDUAL INSUFFICIENCY:
this hole alone does not produce it), `composite_found=true` only if ≥2 ids survive both.
Crucially **cut sets are AND-gates over a shared top event, not chains**, so the real
composite's *fan-in* shape is native to the formalism rather than a violation of it. Ship
with two riders: accrual eligibility (only LIVE + Demonstrated/Grounded may enter the path —
this alone makes the observed pathological cell, 0 blocking dispositions yet
`composite_found=true`, structurally impossible) and the ACH forced rival.

### Mandatory false-negative patches (any design must carry these)

| # | Defect | Patch |
|---|---|---|
| FN1 **HIGH** | `LOAD-BEARING` drop rule prunes real composites (sufficiency vs necessity) | Test **distinguishability, not dissolution**: drop only when a member's `degrades_to` paraphrases another's or the undegraded TARGET |
| FN2 **HIGH** | `subtype` — the load-bearing shared variable — is a *constituent of the TARGET*, which R2 bans. Every genuine composite here routes through it. (Excluding one target token halved mechanical pass rate, 0.472→0.233) | Ban only the **target restated**; admit a **constituent** (moderator/stratum/scale) if the link says how error in it propagates into the target. Drop the `shared !== target` string check — any rewording defeats it |
| FN3 MED | Identifiability objections cannot *act*: ~35% of `distortion` fields are estimand-only ("renders uninterpretable" — explicitly authorized by the schema), and these are the core of the must-find composite | Allow the acting side to quote `break`, with `follows_from` reversed; a break-sourced link may not be the path's only link |
| FN4 MED | Chain encoding forces linearization on **fan-in** composites; unlucky ordering disconnects a real path | Validate **connectivity, not adjacency**: `links.length >= path.length-1`, every member in ≥1 link, undirected link graph connected |

Plus two cheap false-positive riders: `from_quote.text` must be the **entire** `distortion`
field (span selection is a free pass — 72% of distortions carry a quotable estimand clause
true of any recipient), and `degrades_to` must **open by naming the repaired objection's own
quoted locus**, forcing the grafted fix and its recipient into one clause where the
incoherence becomes stateable (61% of `consequence` fields are standalone imperatives that
read as sensible advice against any locus).

### What this round bought

The research did its job by **killing a plausible design before it cost a keyed run**. The
rejected proposal is well-formed, well-argued, and would have failed the gate from *both*
sides — and the specific reason (existential-over-the-pool) is not something inspection of
the prompt would have surfaced; it took simulation against the real ledger. Q1's own
self-critique independently predicted the real-side collapse, which is the effort allocation
working: the constrained agent found the flaw in its own proposal, and the open-ended one
quantified it.

**Open and unresolved:** whether a 0.34 separation is achievable *at all* on this fixture.
Q1's closing warning stands — if separation fails from the real side, "the honest read is
that the real arm's composites are mostly convergence too, and the fixture cannot support a
0.34 separation at any threshold." That is a live possibility and would mean the panel never
produced genuine composites, only convergence. Resolving it needs the census design run
against the leak-free ledger.
