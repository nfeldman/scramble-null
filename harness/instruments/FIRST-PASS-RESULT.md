# Public-record verification: first-pass result

**24 real objections from the rating sheet, classified against the public record for
NCT01727414.** Sources: ClinicalTrials.gov, and two publications retrieved from PubMed/PMC —
Froehlich et al. 2018 (doi:10.4088/JCP.17m11553) and Becker et al. 2016
(doi:10.1097/DBP.0000000000000285). Classified by Claude, 2026-07-30, and **not yet
independently adjudicated** — every call below is checkable against the quoted evidence in
`evidence/dossier.json` and should be checked.

## Tally

| class | n | meaning |
|---|---|---|
| CONTRADICTED | **0** | false positives — none found |
| PRE_EMPTED | 4 | correct about the registered design; investigators fixed it in analysis |
| CORROBORATED | 13 | real and unaddressed in the published record |
| DOC_GAP_ONLY | 4 | the document is silent, the record specifies it |
| UNVERIFIABLE | 3 | Aim 2 (genetics) was never published |

## The strongest result

Four objections (2, 3, 16, 20) argue that the registered primary — the 18-item Vanderbilt
TOTAL score — is confounded for a PIT-vs-CT contrast, because PIT children lack hyperactive
symptoms and so face a differential floor. Their proposed remedy is to test the **inattentive
subscale** instead.

The investigators did exactly that, for exactly that reason:

> "since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores
> than the ADHD-I group, we expect the subtype\*dose interaction to be significant for the
> hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to
> regression to the mean. Therefore, our primary outcome of interest for the predictor\*dose
> models is inattentive symptom scores."
> — Froehlich et al. 2018, Statistical Analysis

This is the arm's most consequential finding, and it cuts in the panel's favour: it identified
a real defect in the registered design and proposed the same fix a team of actual trialists
adopted. Note it is **PRE_EMPTED, not CONTRADICTED** — scoring it as a false positive because
the published analysis was fine would punish the panel for being right. The registry still
lists the total score as primary, so the undocumented switch is itself an outcome-switching
observation.

## The finding that cuts the other way

**~60% of the sample restates a silence the document itself disclosed.** The design document's
§12 lists nine known gaps. Against that list:

| theme | objections | on the §12 list? |
|---|---|---|
| washout / carryover | 6, 7, 8, 13, 14, 18, 22 — **7 of 24** | yes |
| estimand / analysis population | 1, 5 | yes |
| Aim 2 genetic multiplicity | 9, 19, 21 | yes |
| blinding-integrity check | 24 | yes |

Seven of twenty-four objections are the washout point restated in different words. The panel
reads as productive partly because it is paraphrasing a list of gaps it was handed. **Apparent
yield is high; novelty is much lower.** Any claim about the panel's value has to be net of
§12, and no measurement in this project has been.

## Genuinely novel (not on the §12 list)

- **Objection 12** — comorbid eating disorders are not excluded, yet the intervention is an
  appetite-suppressing stimulant. A real safety objection, absent from §12, and unaddressed in
  the published record.
- **Objections 2, 3, 16, 20** — the floor-effect argument above.
- **Objections 4, 23** — the six sequences are not carryover-balanced; proposes a Williams
  design. A specific methodological upgrade rather than "no washout."
- **Objection 10** — diurnal variation in parent ratings of a once-daily long-acting
  stimulant; proposes stratifying by time of day.

## A false positive I nearly recorded

Objection 15 asks for a second diagnostic rater. The record shows the trial already used
parent DISC **and** teacher Vanderbilt with dual symptom-count thresholds **and** clinician
confirmation — so on the trial as conducted, the premise looks wrong. But the design document
says only "meets DSM-IV criteria ... with a CGI-S of at least moderately ill" and never
describes the procedure. `DOC_GAP_ONLY`, not `CONTRADICTED`. **This distinction is the whole
methodological load of this arm**: without checking what the panel could actually see, the
false-positive count would have been inflated by documentation gaps.

## What this arm does and does not establish

**Does:** the objections' factual premises survive the public record. Zero contradicted in 24.
The panel is not confabulating checkable facts about this trial.

**Does not:** that the objections are *valuable*. Corroborating a §12 silence is not insight,
and materiality still needs a trialist. This arm removes one hypothesis — that the objections
are plausible-sounding but factually wrong — and leaves the founding question open.

**Next, if it is worth more spend:** score novelty net of §12 mechanically across all 4,072
objections. That is free, needs no expert, and would put a number on the paraphrase rate the
sample of 24 estimates at ~60%.
