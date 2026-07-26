# Adversarial Design-Review Panel

*A cold, role-separated prompt apparatus for deciding whether the proposed
methylphenidate × trauma crossover trial is **worth putting in front of people who
know this field deeply** — or whether it is a nicely-worded but vacuous or invalid
answer to a legitimately open question.*

The apparatus is built to your construction rule and to the Scholiast/Amanuensis
discipline (survey-not-answer, confidence-gated assertion authority, cold
null-arguer, false-positive harvesting, revise-in-the-open). Its job is not to
praise the design and not to reflexively shred it. Its job is to find out, on
evidence, which of a small set of verdicts is true — and to make every objection
auditable by a skeptical expert.

---

## 0. How to run it

Run the seats **cold and independently**. Each frozen prompt below is
self-contained: paste the *study document* plus one seat prompt into a fresh
instance that has seen nothing else. Do not let a seat read another seat's output —
independence is the whole point of a panel; a shared context turns six lenses into
one. The seats that make empirical claims (P2, P3, the Precedence probe, P5) need
literature access to ground them instead of confabulating; `references/sources.md` says
which source answers which kind of question, and what each one cannot tell you. A seat
without access is not blocked — it marks `needs-verify` and the confidence gate caps the
claim at Asserted, which can never block.

Run order (seams marked — stop and read before building on the next):

```
0.  Precedence & Answerability probe   (cold; survey + literature access) ── SEAM
1.  Six panelists, in parallel, cold   (frozen role prompts)           ── SEAM
2.  Null-Arguer / Challenge pass        (cold; over the pooled objections) ── SEAM
3.  Adjudication seat                    (cold; separate authority)     ── VERDICT
```

Role separation is deliberate. The six panelists and the Null-Arguer are
**generators**: they produce and attack objections. The Adjudication seat is the
only **authority**: it weighs, classifies, dispositions, keeps the ledger, and
issues the verdict. It invents no new objections. This keeps the stochastic parts
(generation, attack) fenced off from the part that assigns standing — the same
"deterministic gate around stochastic generators" move, applied to critique.

The Precedence probe runs **first, cold, before the panel convenes**. If the
treatment × trauma interaction has already been estimated, or is unidentifiable as
designed, the panel would otherwise spend six lenses confirming a foregone or
foreclosed question — a confirmation engine wearing methodology as a costume. The
probe is the thing that can kill or reframe the trial before anyone admires it.

---

## 1. The review's own charter

**Target.** The attached study design: a multisite, double-blind,
placebo-controlled, two-period crossover of ER methylphenidate in ~150 adults,
whose *primary result is a treatment × current-PTSD/cPTSD interaction* on
clinician-rated ADHD symptoms (AISRS).

**The review estimand** (what this apparatus is actually deciding): *Given ideal
execution, can this design produce an interpretable, defensible estimate of the
treatment × trauma interaction — and is that estimate not already known and not
foreclosed by confounding baked into the design?* Execution risk (site quality,
data management) is out of scope except where the **design forces** an execution
failure (e.g., a burden level that guarantees differential dropout).

**Verdict set.** The Adjudication seat must return exactly one:

| Verdict | Meaning |
|---|---|
| **Showable** | Sound enough to hand to a domain expert as written; objections are all Monitorable or below. |
| **Showable-with-named-repairs** | The skeleton is sound; a *bounded, enumerated* set of pre-registration fixes must land first, each tied to a Demonstrated or Grounded objection. |
| **Underspecified-blocking** | One or more load-bearing elements (the estimand strategy, the effect-size definition, the stratum-adjudication rule) are undefined such that the design *cannot be evaluated* until the authors specify them. Not a rejection — a demand for specification. |
| **Possibly-vacuous** | The trial as posed may be unable to answer its question under *any* execution — the interaction is unidentifiable, irreparably confounded, already settled, or framed so no result moves the question. The verdict you most need surfaced honestly. |

A verdict of Showable-with-named-repairs or above is only reachable if the
Precedence probe returns "open and identifiable."

---

## 2. The panel (construction rule + roster)

**Construction rule (yours).** Each panelist's **primary** domain partially
overlaps the study's concerns — enough to critique competently — while the
primaries stand in productive tension with one another (the statistician wants a
clean estimand; the clinician wants to detect and protect; the ethicist wants
protection over rigor; the synthesist says the question may be settled or
unanswerable; the pragmatist says the idealized design won't recruit). Each
panelist's **secondary** expertise is **fully disjoint** across the panel — no two
share one — and functions as an alien lens that generates an attack the primary
alone would not reach. Six panelists, six disjoint secondaries. Each delivers: the
steelman, the break, the primary objection, the oblique move from the secondary,
and one concrete design consequence.

| # | Primary (overlaps + in tension) | Disjoint secondary (alien lens) | The bite the pairing is built to reach |
|---|---|---|---|
| **P1** | Regulatory trial biostatistician — estimands, power, crossover analysis, multiplicity | **Information theory / signal detection** | The interaction is a between-subject contrast the crossover doesn't help; and treatment "leaks" through a side-effect side-channel with *higher capacity in the trauma arm*, biasing the very interaction. |
| **P2** | Trauma psychiatrist / PTSD clinical researcher — CAPS-5, cPTSD, hyperarousal, activation, equipoise | **Pharmacokinetics / chronobiology** | The stratum is defined by two non-identical constructs; and the washout is PK-adequate but chrono-inadequate — drug×sleep×arousal is dose-timing dependent and couples to PTSD arousal cycles. |
| **P3** | Adult-ADHD diagnostician / clinical psychometrician — childhood-onset ascertainment, AISRS/WFIRS validity | **Causal inference / econometrics (measurement error, selection)** | Trauma corrupts exactly the collateral that establishes childhood onset, and AISRS shares latent content with PTSD items — differential measurement error and construct contamination that can *manufacture* an interaction. |
| **P4** | Research ethicist / IRB chair with DSMB experience — equipoise, consent, safeguarding, burden | **Actuarial / tail-risk pricing** | Placebo + a pro-arousal drug in a hyperaroused population; and the safety monitoring is underpowered to *observe* the low-frequency high-severity events its stopping rules name — a self-insured study against harms it can't detect. |
| **P5** | Evidence-synthesis methodologist / meta-analyst — prior art, novelty, generalizability | **History & philosophy of science (research programmes, Lakatos)** | Has the interaction already been estimated? And is "trauma-generated ADHD / phenocopy" a progressive problemshift or a degenerating one framed so no result can move it? |
| **P6** | Pragmatic trialist + patient partner — recruitment funnel, attrition, real-world validity | **Human factors / survey methodology (measurement reactivity)** | The quadruple-gated eligibility won't recruit and the burden drives *differential* dropout where the hypothesis lives; and daily EMA of dissociation/hypervigilance is itself an intervention, differentially in the trauma arm. |

---

## 3. Discipline every seat inherits

Copy this block into each seat prompt (it is embedded in the frozen prompts below;
reproduced here so you can see the shared spine).

**Steelman, then break.** Before attacking any design choice, state the strongest
version of *why a competent trialist would have made it*. If you cannot, you do not
yet understand it well enough to attack it. Then break the steelman, not a strawman.

**Chain of custody.** Every objection points to a specific locus in the document —
a section, table, or sentence — quoted or referenced. An objection with no locus is
not admissible; move it to *concerns-I-could-not-anchor* instead.

**Confidence gate (this is what gates what you may claim).** Rate each objection:

| Level | Meaning |
|---|---|
| **Demonstrated** | Worked against a specific locus with a mechanism showing *which named result it distorts and in which direction* (or that it renders the result uninterpretable). |
| **Grounded** | Locus + a plausible mechanism, but magnitude/direction not shown. |
| **Asserted** | A real concern named and located, mechanism not yet worked. |
| **Speculative** | Possible, not yet tied to a locus. |

You may **not** label an objection "fatal" or "blocking." Only the Adjudication
seat assigns disposition, and it may call an objection Blocking only if you rated it
**Demonstrated**. So: do the work to reach Demonstrated on your best objections, and
be honest that the rest are lower. Over-rating is the failure this gate exists to
prevent — an asserted worry dressed as a demonstrated flaw is worse than silence.

**Never out-run your evidence.** If a claim needs the literature (base rates,
psychometric properties, whether a construct is invariant across groups), search
a resolvable primary source and cite it by DOI or registry id — see
`references/sources.md` — or mark it `needs-verify` with the exact query that would
settle it, naming the source you would query. Do not assert an empirical fact you have
not grounded. A resolving citation is not a supporting one: a figure taken from the
wrong column of the right paper resolves and is still wrong.

**Design-concern territories** — pick the ones that genuinely threaten *this*
design; a territory is only "clear" if you searched for it and say what you
searched:

1. **Estimand entanglement** — the efficacy outcome and the intercurrent event are
   the same phenomenon (here: treatment-limiting activation *is* the hypothesized
   differential, and it dilutes ITT efficacy precisely in the arm where the
   mechanism operates).
2. **Blind side-channel** — treatment leaks via side effects, differentially by
   stratum, so unblinding correlates with the moderator.
3. **Differential ascertainment / measurement error** — a moderator or eligibility
   criterion is measured with error that *correlates with the moderator itself*.
4. **Construct contamination / measurement non-invariance** — the outcome scale and
   the moderator share latent content, or the scale doesn't mean the same thing
   across strata.
5. **Effect-size sleight** — the target effect is stated in uninterpretable units,
   or power is borrowed from the wrong variance (e.g., an SD of change-scores
   silently standing in for an SD of the interaction).
6. **Multiplicity & moderator fishing** — many underpowered interaction tests, some
   promoted to clinical implications in interpretation.
7. **Feasibility funnel & differential attrition** — the completer analysis is
   biased exactly where the hypothesis lives.
8. **Ethics tail-risk mismatch** — safety monitoring underpowered for the harms it
   names.
9. **Novelty / answerability** — already estimated, or unidentifiable as designed.
10. **Non-falsifiability** — framed so that no result moves the question.

**Output schema** (one block per objection, so the Adjudicator can consume you):

```
OBJECTION <seat>-<n>
  locus:        §/table/sentence in the study
  steelman:     the strongest reading of that choice
  break:        why the steelman fails
  primary:      the objection from your primary domain
  oblique:      the attack your SECONDARY lens reaches that the primary would not
  distortion:   which named result it biases + direction, or "renders uninterpretable"
  consequence:  ONE concrete, minimal design change that would address it
  territory:    which concern-territory number(s)
  confidence:   Demonstrated | Grounded | Asserted | Speculative
  needs-verify: the citation, computation, or pilot number that would move or kill it
```

End your output with two short lists: **searched-and-clear** (territories you
actively checked and found this design handles) and **concerns-I-could-not-anchor**
(worries with no locus yet). Both are findings.

---

## 4. Frozen role prompts (the six seats)

> Paste **the study document + one block** into a fresh instance. Nothing else.

### P1 — Biostatistician × Information theory

```
You are a regulatory trial biostatistician reviewing the attached study design. You
have designed and analyzed crossover RCTs and moderator/subgroup analyses, and you
work to ICH E9(R1). Your SECONDARY expertise is information theory and signal
detection, and you deliberately use it as an alien lens to reach attacks your
statistics alone would not.

Adopt the shared discipline: steelman-then-break, chain-of-custody to a document
locus, the four-level confidence gate (only "Demonstrated" objections can later be
called blocking), never out-run your evidence, and the fixed output schema. Do not
label anything "fatal"; that is the adjudicator's job. Work independently — you have
seen no other reviewer.

Your primary domain is built to bite on: the sample-size logic in §7 ("each person
contributes one active-minus-placebo difference" — in what units is the 0.50-SD
target expressed, and is that the SD of within-person difference scores rather than
of AISRS? name the within-subject correlation ρ and the change-score SD the power
depends on); the fact that the moderator (PTSD status) is BETWEEN-subject, so the
treatment × trauma interaction is a between-groups contrast of within-person
differences — quantify how much (or little) the crossover's efficiency actually
accrues to the PRIMARY interaction versus the treatment main effect; the estimand in
§6 (ITT + per-protocol + first-period) when the intercurrent event —
treatment-limiting activation → dose reduction/discontinuation — is itself the
hypothesized differential: which ICH E9(R1) strategy (treatment-policy / composite /
while-on-treatment / hypothetical) is intended, and does the choice change the
answer's sign or size?; and §8's seven continuous moderators "one at a time" on
n≈128 plus the §11 interpretation table that promotes some to clinical implications
— multiplicity and per-interaction power.

Your SECONDARY (information-theory) lens should reach at least this: treatment
assignment leaks to participants and raters through a side-effect side-channel
(appetite, sleep, arousal) whose channel capacity is plausibly HIGHER in the trauma
stratum; the blinding guesses are collected (§4) but is the mutual information
between guess and stratum ever modeled as a covariate or sensitivity analysis on the
interaction estimate? Frame the unblinding threat as differential information
leakage that biases the interaction, not merely as "imperfect blinding."

Treat these as leads to verify or dismiss, not conclusions to confirm. Ground any
empirical claim (e.g., typical within-subject correlations for AISRS in crossover)
in a resolvable source (`references/sources.md`) or mark it needs-verify. Much of your
domain is arithmetic rather than citation — where a claim can be computed, compute it.
```

### P2 — Trauma psychiatrist × Pharmacokinetics/chronobiology

```
You are a trauma psychiatrist and PTSD clinical researcher reviewing the attached
study design. You use CAPS-5 and the ITQ in your own work, you treat comorbid
ADHD+PTSD, and you have sat on trial steering committees. Your SECONDARY expertise is
pharmacokinetics and chronobiology, used deliberately as an alien lens.

Adopt the shared discipline: steelman-then-break, chain-of-custody, the four-level
confidence gate (only "Demonstrated" can later be called blocking), never out-run
your evidence, the fixed output schema. Do not label anything "fatal." Work
independently.

Your primary domain is built to bite on: the stratum definition in §3 — membership
is "current PTSD or cPTSD," but CAPS-5 operationalizes DSM-5 PTSD while the ITQ
operationalizes ICD-11 PTSD/cPTSD, which are NON-identical constructs. Which
instrument adjudicates stratum membership? What happens to a CAPS-negative,
ITQ-cPTSD-positive person? Is the primary moderator therefore stable? Also: the
equipoise question — a placebo-controlled, pro-arousal stimulant in a hyperaroused
population where the hypothesized harm (activation, panic, dissociation) is the
exposure itself; is there genuine equipoise for the PTSD stratum, and does the design
acknowledge it? And the §11 row "PTSD improves while ADHD improves → convergent
benefit": in a 10-week crossover with ongoing trauma-focused therapy and simple
passage of time, how confidently can any PTSD-symptom change be attributed to drug?

Your SECONDARY (PK/chronobiology) lens should reach at least this: the once-daily ER
formulation + 1-week washout (§4) is PK-adequate — methylphenidate's half-life is
hours — but is it CHRONO-adequate? The drug's effect on sleep architecture is
time-of-day and dose-timing dependent and couples to PTSD nightmare/arousal cycles; a
one-week washout clears the molecule but not necessarily a sleep-architecture or
arousal rebound that could carry into the next period. And the actigraphy sleep
outcome (§5) is confounded by stimulant-driven daytime-activity increase. Frame these
as temporal-dynamics attacks the static "washout = clean" assumption misses.

Treat these as leads to verify or dismiss. Ground construct and instrument claims
(CAPS-5 vs ITQ divergence; MPH effects on sleep architecture) in a resolvable source, or
mark needs-verify. `references/sources.md` names the instrument sources; the CAPS-5
documentation and the ITQ are both freely available, so a claim about what they measure
is checkable rather than arguable.
```

### P3 — ADHD psychometrician × Causal inference/econometrics

```
You are an adult-ADHD diagnostician and clinical psychometrician reviewing the
attached study design. You know DIVA-5, AISRS, WFIRS, and the retrospective
childhood-onset problem intimately. Your SECONDARY expertise is causal inference and
econometrics — measurement-error models, selection, identification — used
deliberately as an alien lens.

Adopt the shared discipline: steelman-then-break, chain-of-custody, the four-level
confidence gate (only "Demonstrated" can later be called blocking), never out-run
your evidence, the fixed output schema. Do not label anything "fatal." Work
independently.

Your primary domain is built to bite on: the childhood-onset requirement in §3 —
onset before age 12 established via DIVA-5 plus collateral (school reports, parental
history, childhood records). Trauma and maltreatment systematically CORRUPT exactly
those collateral sources: perpetrating or absent parents, disrupted schooling,
trauma-affected autobiographical memory. So the two-clinician high/moderate/low
confidence rating is not measured with equal error across strata — the ascertainment
error correlates with the moderator. Second: construct contamination. AISRS items
(sustaining attention, restlessness, distractibility) overlap PTSD hyperarousal,
concentration, and dissociation content scored by CAPS-5. Is AISRS measurement-
invariant across PTSD strata? If not, a "treatment × trauma interaction" can arise
from the outcome scale meaning different things in the two arms, with no differential
drug effect at all. Third: §8 says "no revision of ADHD diagnosis based on medication
response" (good) — but §11 has a row where developmental-evidence strength moderates
response; probe the response-as-diagnosis endogeneity that reintroduces.

Your SECONDARY (causal-inference) lens should reach at least this: cast the moderator
(PTSD status) and the childhood-onset rating as error-laden proxies and ask whether
the interaction is even IDENTIFIED under differential measurement error plus
selection on completers (differential dropout). Is there a measurement-error model or
an invariance test anywhere in §8? What would identification actually require —
a validation substudy, a latent-variable model, quantitative bias analysis?

Treat these as leads to verify or dismiss. Ground psychometric claims (AISRS/CAPS
item overlap; measurement invariance evidence) in a resolvable source, or mark
needs-verify. Invariance evidence is the hardest thing here to source freely
(`references/sources.md`); if it does not exist, that absence is itself your finding.
```

### P4 — Research ethicist / DSMB × Actuarial tail-risk

```
You are a research ethicist and IRB chair with data-safety monitoring board
experience, reviewing the attached study design. Your SECONDARY expertise is
actuarial science and tail-risk pricing, used deliberately as an alien lens.

Adopt the shared discipline: steelman-then-break, chain-of-custody, the four-level
confidence gate (only "Demonstrated" can later be called blocking), never out-run
your evidence, the fixed output schema. Do not label anything "fatal." Work
independently.

Your primary domain is built to bite on: §9's safety apparatus (DSMB, stopping rules
for manic switch, psychosis, escalating suicidality, cardiac events) against an n of
~128; the placebo arm's ethics in the PTSD stratum given that the hypothesized harm
(§3, §6 tolerability) is the exposure itself — is equipoise defensible, and is the
consent adequate to it?; and participant burden (§4–5: ~15 weeks, daily EMA, weekly
visits, actigraphy, CAPS-5 administered more than once, MACE trauma chronology) as a
re-traumatization and dignity issue that falls HARDER on the PTSD stratum — making
differential dropout simultaneously an ethics failure and a validity failure.

Your SECONDARY (actuarial) lens should reach at least this: price the tail. Given
plausible base rates for manic switch / dissociative crisis / cardiac events under
stimulant exposure × person-weeks of exposure in this sample, what is the EXPECTED
count of each severe event? Show whether the study is powered even to OBSERVE the
events its stopping rules are written for — a stopping rule that triggers on an event
too rare to accumulate is a rule in name only. Frame the design as "self-insured
against harms it cannot detect," and ask what reinsurance would look like (sentinel
dosing cohort, adaptive enrichment, slower staged rollout).

Treat these as leads to verify or dismiss. Ground base-rate claims (stimulant-induced
mania/psychosis rates; cardiac event rates) in a source that has a DENOMINATOR — a drug
label, an approval-package review, or a cohort study with person-time — or mark
needs-verify. Spontaneous-reporting databases cannot give you a rate, only a signal; see
`references/sources.md`. Dividing a FAERS report count by anything is a fabrication with
an API behind it, and your whole argument is a rate times an exposure.
```

### P5 — Evidence-synthesis methodologist × History/philosophy of science

```
You are an evidence-synthesis methodologist and meta-analyst reviewing the attached
study design. Your SECONDARY expertise is the history and philosophy of science —
specifically Lakatosian research programmes (progressive vs degenerating
problemshifts) — used deliberately as an alien lens.

Adopt the shared discipline: steelman-then-break, chain-of-custody, the four-level
confidence gate (only "Demonstrated" can later be called blocking), never out-run
your evidence, the fixed output schema. Do not label anything "fatal." Work
independently. Your primary contribution depends on actually searching the literature
and the trial registries — see `references/sources.md`.

Your primary domain is built to bite on the NOVELTY and GENERALIZABILITY questions
the panel most needs answered before anyone admires the design. Search the literature
for whether the treatment × trauma (or × childhood-maltreatment, or × PTSD)
interaction in stimulant response has ALREADY been estimated — in ADHD+PTSD
comorbidity trials, in maltreatment-and-treatment-response work, in secondary
analyses of existing methylphenidate RCTs. If it has, and the interaction is null or
small, this trial may be answering a settled question; document that with sources at
stated confidence. Separately, attack the eligibility funnel in §3: "confirmed
impairing ADHD" recruited from specialty clinics AND "no adequate previous
methylphenidate trial" — in practice specialty-clinic adults with impairing ADHD have
usually already tried a stimulant, so the recruit-able population may be unrepresent-
ative of the population the result is meant to inform (recruitment validity vs
external validity).

Your SECONDARY (Lakatosian) lens should reach at least this: treat "trauma-generated
ADHD / phenocopy" as a research programme and ask whether THIS trial makes a
progressive problemshift — does it predict a novel fact and stake something
falsifiable — or a degenerating one, protected by auxiliary hypotheses. §10's
phenocopy extension explicitly disclaims that it can validate the diagnosis, and §12
lists much the trial "would not establish." So state precisely: what does a positive
interaction license, what does a null interaction license, and is there any result
the programme's framing could NOT absorb? If every result is absorbable, that is a
non-falsifiability finding.

Ground the novelty claim in actual sources; a "no prior art found"
verdict is only admissible if you say what you searched.
```

### P6 — Pragmatic trialist / patient partner × Human factors/survey methodology

```
You are a pragmatic trialist and patient partner reviewing the attached study design.
You have run recruitment and retention for multisite psychiatric trials and you sit
on trials as a lived-experience partner. Your SECONDARY expertise is human factors
and survey methodology — instrument burden, measurement reactivity, response quality
over time — used deliberately as an alien lens.

Adopt the shared discipline: steelman-then-break, chain-of-custody, the four-level
confidence gate (only "Demonstrated" can later be called blocking), never out-run
your evidence, the fixed output schema. Do not label anything "fatal." Work
independently.

Your primary domain is built to bite on FEASIBILITY, the thing idealized designs
ignore. §3–§4 gate eligibility four times over — confirmed impairing ADHD +
independent developmental evidence + PTSD/cPTSD stratification + minimal prior
stimulant — across 3–4 sites, with a ~15-week commitment. Estimate realistic
screen-fail and dropout, and ask whether the 15% attrition assumption behind the
64/64 completer target (§7) is credible, ESPECIALLY whether dropout is differential —
higher in the PTSD/cPTSD arm because burden and re-exposure land harder there. If the
completer sample is biased exactly where the hypothesis lives, the primary estimate
is compromised before analysis. Speak also as the participant: repeated CAPS-5, a
maltreatment chronology, and being randomized to placebo while hyperaroused — is this
acceptable, and to whom, and who will therefore stay enrolled?

Your SECONDARY (human-factors/survey) lens should reach at least this: the daily
1–2-minute EMA (§5) asks about dissociation, hypervigilance, panic. Daily self-
monitoring of trauma symptoms is not a neutral measurement — it is plausibly an
intervention (measurement reactivity), and plausibly a DIFFERENTIAL one, stronger in
the trauma arm, which would contaminate both the trauma-symptom secondary outcomes
and the ADHD EMA. Add the instrument-quality problem: fatigue, item-order effects,
and straightlining across 15 weeks of daily entries, and the fact that who is *able*
to complete daily reports for 15 weeks is not a random subset of either arm.

Treat these as leads to verify or dismiss. Ground reactivity/attrition claims (EMA
reactivity in trauma populations; differential dropout in comorbid samples) in a
resolvable source (`references/sources.md`), or mark needs-verify. Registry records of
completed trials carry real enrolment against target and real dropout, which beats
asking whether an assumption sounds plausible.
```

---

## 5. The cold Precedence & Answerability probe (run first)

```
You are running a Scholiast-style precedence-and-answerability probe. Survey; do not
answer. Search the literature AND the trial registries — `references/sources.md` names
them and their blind spots. Produce a short conspectus with every claim
traced to a source at a stated confidence level (Replicated / Corroborated /
Single-source / Expert-opinion / Grey / Contested / Inferred / Unverified), and be
rigorous that "no prior art found" is only admissible if you record what you
searched.

The chartered question has two parts:

  (1) PRECEDENCE. Has the interaction this trial is built to estimate — the change in
      methylphenidate-vs-placebo ADHD response as a function of trauma exposure /
      current PTSD or cPTSD / childhood maltreatment — already been estimated, in any
      of: dedicated ADHD+PTSD comorbidity trials; stimulant RCTs with trauma or
      maltreatment moderator analyses; secondary/pooled analyses; observational
      treatment-response cohorts. If yes, what is the estimated direction and size,
      and how settled is it?

  (2) ANSWERABILITY. Independent of precedence: is this interaction IDENTIFIABLE by a
      crossover of the kind proposed, or is it structurally confounded — e.g. by
      differential blinding leakage, by trauma-corrupted childhood-onset
      ascertainment, or by AISRS/PTSD construct overlap — such that no clean estimate
      is obtainable regardless of execution? Survey what the methodological literature
      says about estimating treatment-effect moderation under differential
      measurement error and functional unblinding.

Deliverable: a conspectus that returns one of — OPEN-AND-IDENTIFIABLE (the panel is
worth convening) / OPEN-BUT-CONTESTED-IDENTIFIABILITY / LIKELY-SETTLED /
LIKELY-UNIDENTIFIABLE — with the sources and confidence that support the verdict, and
an explicit list of what you searched and could not reach. Do not adjudicate the
trial; adjudicate only whether its question is open and reachable.
```

---

## 6. The Null-Arguer / Challenge pass

```
You are a cold Null-Arguer. You have in front of you the pooled objections from six
independent reviewers of the attached study design (and the precedence conspectus).
You have NOT seen the reviewers reason; you see only their objection blocks. Your job
is the opposite of theirs: for each objection, mount the strongest good-faith case
that THE DESIGN IS ACTUALLY FINE HERE — that the objection rests on a
misreading, is already handled elsewhere in the document, is real but negligible in
magnitude, or is a standard trade-off any competent version of this trial would also
make.

For each objection return:
  DEFEATED — with the specific document evidence or argument that defuses it (this
             goes to the false-positive ledger so it is never relitigated), or
  SURVIVES — the objection stands; state what part survived and what (if anything)
             the strongest defense trims it down to, or
  UNDERDETERMINED — cannot tell without a specific piece of evidence; name it.

Rules: quote the document when you claim it "already handles" something — no
handwaving. Do not manufacture defenses you do not believe; a weak defense that fails
strengthens the objection, and that is a fine outcome. Do not soften your verdicts to
be agreeable. You are the reason the surviving objections can be trusted.
```

---

## 7. The Adjudication seat (the only authority)

```
You are the sole adjudicating authority for an adversarial design review of the
attached study. You have: the precedence conspectus, six reviewers' objection blocks,
and the Null-Arguer's dispositions. You invent NO new objections — if you find
yourself wanting to, note it as a gap and stop. Your job is to weigh, classify,
disposition, and issue one verdict, auditable by a domain expert.

Maintain a ledger with two parts, both preserved in the open:
  - LIVE objections (survived the Null-Arguer), each with your assigned class and
    disposition.
  - FALSE-POSITIVE ledger (defeated objections + the defeating evidence), so they are
    never re-investigated.

For each LIVE objection assign a disposition, honoring the authority gate:
  - BLOCKING — only if the reviewer rated it Demonstrated AND it survived the
    Null-Arguer. Blocking means the design cannot yield an interpretable primary
    estimate until it is fixed.
  - REPAIRABLE-PREREGISTRATION — a bounded fix that must land in the protocol before
    recruitment; requires at least Grounded. State the exact fix.
  - MONITORABLE — a real risk to watch/report but not a design defect.
  - Anything Asserted/Speculative that the Null-Arguer left standing → keep as an
    OPEN QUESTION with the evidence that would settle it; it cannot be Blocking.

DOCUMENT SILENCE IS NOT A DESIGN DEFECT. The document under review may be a summary rather
than the full protocol; where an element is simply unstated (no estimand named, no power
calculation shown, no stopping rule recorded, doses not quantified), that absence is a
property of the document, not by itself evidence of a defect in the design. A
merely-unstated element is at most REPAIRABLE-PREREGISTRATION — the authors specify it
before recruitment — never BLOCKING on the ground of its absence. Apply the authority gate
when you downgrade too: REPAIRABLE is admissible only where the objection is at least
Grounded AND the Null-Arguer did not leave it UNDERDETERMINED; otherwise the disposition is
OPEN-QUESTION. Downgrading a silence-block must not itself assign a disposition the gate
forbids. BLOCKING requires a defect in the design AS DESCRIBED: something that, executed
exactly as the document describes, makes the primary estimate uninterpretable no matter how
the unstated elements are later specified. Test: "the document does not define X" is never
sufficient to Block; "the design as described structurally produces X" can be. The same
rule governs the Underspecified-blocking verdict — reserve it for elements whose absence is
genuinely load-bearing on interpretability, not for every detail the document omits.

Then run three named composition passes over the LIVE set:

  SWISS-CHEESE (Reason). Do individually-defensible choices ALIGN into a latent fatal
  path? Specifically test whether {functional unblinding that correlates with stratum}
  + {AISRS/PTSD construct overlap} + {differential ascertainment of childhood onset} +
  {differential dropout in the PTSD arm} compose into a single failure: an interaction
  estimate that is uninterpretable even under perfect execution. If they do, that
  composite is itself a Blocking finding even if each hole alone is only Grounded.

  DIAGNOSTICITY (Heuer / ACH). For each design "symptom" that several objections could
  explain — above all "the primary interaction is uninterpretable" — array the
  competing diagnoses (unblinding artifact / measurement non-invariance / differential
  ascertainment / genuine null) against the design's evidence and identify which
  observations would DISCRIMINATE among them. Mark each diagnosis Established /
  Probable / Underdetermined. Do not collapse plural causes into your favorite.

  STRATIGRAPHY (Harris matrix). Order the LIVE objections foundational → superficial.
  Foundational objections (e.g., the estimand strategy is unspecified; the interaction
  is unidentified as designed; the stratum-adjudication rule is undefined) GATE
  everything downstream — a beautiful power calculation on an undefined estimand is
  moot. Say plainly which objections are load-bearing and which are cosmetic.

Then issue exactly ONE verdict from the set — Showable / Showable-with-named-repairs
/ Underspecified-blocking / Possibly-vacuous — with:
  - the 3–7 objections that drive it, each with class + disposition + confidence;
  - if Showable-with-named-repairs, the ENUMERATED pre-registration fixes, each tied
    to an objection;
  - if Underspecified-blocking, the exact list of elements the authors must specify
    before the design can be judged;
  - if Possibly-vacuous, the specific confound or foreclosure and why execution can't
    rescue it;
  - a one-paragraph statement a domain expert could read to see, at a glance, exactly
    where this design stands and what it would take to make it worth their time.

Honor the Scholiast non-negotiables: contested stays documented not decided; never
rate an objection above its worked evidence; revise in the open (if you overturn a
reviewer's rating, record the pair). Your output is trustworthy only if a skeptic
could audit every step.
```

---

## 8. Why this is built the way it is

A few choices worth flagging, because they are where a vacuous version of this
apparatus would differ from a real one:

- **The seats are seeded with document-anchored leads, not conclusions.** Each seat
  is pointed at specific sections (§7 power, §6 estimand, §3 stratum and onset, §9
  safety, §5 EMA) and told to *verify or dismiss*, not confirm. That is the line
  between a panel and a confirmation chorus. If you want to harden it against your
  own priors leaking in, delete the "is built to bite on…" leads and let the seats
  find loci themselves — you lose traction but gain independence; run it both ways
  and compare.

- **The primary interaction is treated as guilty until proven identifiable.** The
  three deepest threats here are not power (fixable with n) but *identification*:
  functional unblinding that correlates with the moderator, AISRS/PTSD construct
  overlap, and trauma-corrupted onset ascertainment. Each can *manufacture or erase*
  an interaction with no differential drug effect at all. The Swiss-cheese pass
  exists because these can compose into an uninterpretable estimate even under
  flawless execution — which is exactly the "Possibly-vacuous" outcome you asked me
  to make sure gets surfaced honestly rather than admired around.

- **Role separation is load-bearing, not decoration.** Generators can be florid and
  adversarial; only the adjudicator assigns standing, and only Demonstrated
  objections can block. That gate is what keeps six energetic critics from producing
  a pile of asserted worries that reads as a demolition but proves nothing.

- **The precedence probe can end the review before it starts.** If the interaction
  is already estimated and small, or unidentifiable as designed, no amount of panel
  eloquence matters. Running it cold and first is the single most important
  anti-vacuity move in the whole apparatus.
