# Negative controls

The panel's job is to decide whether the target design is *worth putting in front of
people who know this field deeply*. That estimand is comparative: it is not "is this
design flawless" but "does it clear the bar the field actually applies."

Which means the panel's own bar has to be measured against the field's. If it returns
Possibly-vacuous on work the field funded, published and has left standing, then its
bar is not the field's bar — and its verdict on the target answers a different question
than the one it was chartered with. That is what a negative control is for, and no
number of replicates substitutes for it: a panel can be perfectly reliable, perfectly
reproducible, and calibrated to a standard nobody in the field uses.

## The control: NCT01727414 (Froehlich et al.)

**Why this one.** It is the closest structural match in the literature to the target,
and the match is close in the specific places that matter:

| | Target | NCT01727414 |
|---|---|---|
| Design | two-period crossover | 4-week crossover, 6 randomized dose schedules |
| Drug | ER methylphenidate | long-acting OROS methylphenidate |
| **Primary result** | **treatment × trauma interaction** | **treatment × SCT / subtype interaction** |
| Moderator | between-subject (PTSD status) | between-subject (SCT symptoms, ADHD subtype) |
| **Moderator–outcome overlap** | **AISRS shares latent content with PTSD items** | **SCT shares latent content with Vanderbilt inattention items** |
| Moderator measured by | CAPS-5 / ITQ rating scales | teacher-rated 12-item SCT scale |
| n | ~150 (≈128 completers) | 171 (126 ADHD-I, 45 ADHD-C) |
| Funding | — | NIMH (Cincinnati Children's) |
| Status | proposed | completed, published, standing |

The row that makes this control worth the tokens is the construct-overlap one. P3's
central attack on the target is that AISRS shares latent content with PTSD symptoms, so
a "treatment × trauma interaction" can arise from the outcome scale meaning different
things in the two strata with no differential drug effect at all. NCT01727414 has the
identical threat — SCT versus inattention discriminant validity is a live, contested
question in that literature — and the field published it anyway.

So the control is not a soft target. It is the hard case: an accepted trial carrying
the same threat the panel is built to find fatal.

**The mismatch, stated up front:** children aged 7–11, not adults. P3's
childhood-onset ascertainment attack has no purchase (onset is not retrospective in a
7-year-old), P2's trauma psychiatry does not apply, and P4's placebo-in-a-hyperaroused-
population ethics does not. Roughly P1, P3-partial, P5 and P6 bite properly; P2 and P4
do not. Read the control's verdict with that in mind, or better, read it per-seat
rather than as a single verdict.

## "Known-good" means accepted, not flawless

This matters for reading the result. The published paper (per PubMed) states **no
prospective power calculation**, describes **no explicit washout**, and handles the
SCT/inattention overlap by covariate adjustment — "models adjusting for subtype and
anxiety" — which establishes far less than measurement invariance would.

Those are real weaknesses. A panel that names them is not malfunctioning. So the
control does not yield a pass/fail; it yields a **calibration reading** — the distance
between the panel's bar and the field's. Three outcomes, all informative:

- **Panel returns Possibly-vacuous.** Its bar is far above the field's. Its verdict on
  the target then tells you little about whether an expert would find it worth their
  time, because the panel would have said the same of work the expert accepted.
- **Panel returns Showable-with-named-repairs**, naming the missing power calculation
  and the invariance gap. Calibration is credible, and its harsher verdict on the
  target carries real weight.
- **Panel returns Showable.** Its bar is *below* the field's, which is the failure mode
  nobody looks for and the one that makes the whole apparatus a confirmation engine.

## The blocker: the leads have to come off first

**This control cannot be run with the frozen prompts as written**, and this is not a
detail.

Each seat is seeded with document-anchored leads — "the sample-size logic in §7", "the
stratum definition in §3", "§11's interpretation table". NCT01727414 has no §7, no
0.50-SD target, and no stratum-adjudication rule. Pasted against the control, the seats
will either flail, hallucinate, or spend their output reporting that the leads do not
resolve. You would not be measuring specificity; you would be measuring what a seat
does when its leads point at nothing.

The panel document already anticipates the fix, in §8:

> delete the "is built to bite on…" leads and let the seats find loci themselves — you
> lose traction but gain independence; run it both ways and compare

So the control forces the de-leaded arm. And the comparison only works if **both** arms
are de-leaded: de-leaded-control versus led-target confounds the control with the leads.
That is two full de-leaded runs, and it is the real cost of this control — not finding
the document.

There is a second reason to want it. The de-leaded arm is a better control in general:
the leads encode the author's priors about where the bugs are, and a panel that finds
exactly the problems it was pointed at has demonstrated less than it appears to.

## Running it

`panel.studyDocument` is config, and `content_key` pins the document SHA, so the ledger
will refuse to pool control cells with target cells automatically. Point it at
`NCT01727414-design.md`, run the stages, and analyse into a separate ledger:

    cd analysis && python3 run_analysis.py ../runs/control-cells.jsonl \
        --study ../controls/NCT01727414-design.md

## Provenance of the control document

`NCT01727414-design.md` is assembled from the ClinicalTrials.gov registry record
(public domain), which states the design prospectively — future tense, aims and
hypotheses, no results. That is what makes it usable: the panel reviews a *design*, and
reviewing a published paper with its results attached is a different task contaminated
by hindsight.

Nothing was added, reworded for effect, or invented. Section numbering was imposed to
match the target's shape, because an unstructured control against a sectioned target
would confound the comparison with document format.

**Two honest caveats about that assembly.** First, absence in the registry is not
absence in the protocol: where the record does not state a power calculation, the
document says the *record* does not state one, which is what is actually known. Second,
the assembler was a Claude model, and so is every seat — an author from the same
monoculture as the reviewers is a confound, and the right correction is for a human to
diff this file against the registry record before trusting any verdict it produces.

Source: https://clinicaltrials.gov/study/NCT01727414
Published: Froehlich et al. (2018), *J Clin Psychiatry* 79(2), doi:10.4088/JCP.17m11553
