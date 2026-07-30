# Public-record verification worksheet
24 real objections from the rating sheet, each paired with the public-record evidence that bears on it. Sources: ClinicalTrials.gov NCT01727414, and two publications retrieved from PubMed/PMC — Froehlich et al. 2018 (doi:10.4088/JCP.17m11553) and Becker et al. 2016 (doi:10.1097/DBP.0000000000000285).
**Classify each objection.** Only `CONTRADICTED` counts as a false positive.
- **CONTRADICTED** — The public record shows the objection's factual premise is wrong. This is the false-positive class the arm exists to count.
- **PRE_EMPTED** — The record shows the investigators identified this same problem and applied a remedy — often the very remedy the objection proposes. The objection is CORRECT about the registered design; the flaw was fixed downstream. Severity discount, not a false positive.
- **CORROBORATED** — The record shows the problem is real and NOT addressed. The objection stands.
- **DOC_GAP_ONLY** — The design document is silent but the record specifies it. The objection is about documentation, not design. Distinguish from CONTRADICTED: the panel could not have known.
- **UNVERIFIABLE** — The public record does not speak to it. Aim 2 (genetics) was never published, so most Aim-2 objections land here.

**Remember the asymmetry:** the panel read a 1,353-word design document, not the registry or the papers. Something the document omits but the record specifies is `DOC_GAP_ONLY`, not a mistake.

---

## Objection 1  ·  seat P1 · confidence Demonstrated · deepseek-v4-pro
**Locus.** §6: 'All data will be analyzed to decide which medication dose the child responded to best and further recommendations for treatment will be given.' §12: 'No estimand strategy, analysis population, or intercurrent-event handling.'
**Break.** The absence of a defined estimand means the trial does not specify what treatment effect is being estimated. Key attributes are missing: (a) Population-level summary: is this an individual-level 'best dose' decision or a population-average dose-response? The text implies individual-level but the hypothesis (§2) is population-level. (b) Intercurrent events: what happens if a child misses doses duri
**Proposed remedy.** Define the estimand with all five ICH E9(R1) attributes for the primary analysis before data analysis: specify whether the treatment effect is individual-level (best dose) or population-level (mean difference), how intercurrent events are handled, and which analysis model maps to the chosen estimand

*Note: restates a silence the document already disclosed (estimand, analysis population, intercurrent) — low novelty by construction.*

> **F9-headline-result** (relevance 4.0) — *Froehlich 2018, Conclusions and Results*
> 
> “SCT Sluggish/Sleepy symptoms, but not SCT Daydreamy symptoms or ADHD subtype, predicted methylphenidate non-response. ... Significant subtype*dose joint effects were not observed for the inattentive or total symptom score outcomes”
> 
> **Bears on it:** The trial's own Aim 1 hypothesis — that PIT shows a diminished MPH response — was NOT supported. Objections arguing the subtype contrast was underpowered or confounded are consistent with a null that the investigators themselves reported.

> **F2-floor-effect-preempted** (relevance 3.1) — *Froehlich 2018, Statistical Analysis*
> 
> “since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores than the ADHD-I group, we expect the subtype*dose interaction to be significant for the hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to regression to the mean. Therefore, our primary outcome of interest for the predictor*dose models is inattentive symptom scores.”
> 
> **Bears on it:** THE KEY FACT. The registered primary outcome is the 18-item TOTAL score. The investigators recognised that the total score is confounded for a subtype contrast and switched their analytic primary to the INATTENTIVE subscale — the same remedy the panel's floor-effect objection proposes. Objections of this shape are PRE_EMPTED, not contradicted: correct about the registered design, fixed in analysis. That the fix is undocumented in the registry is itself an outcome-switching finding.

> **F10-no-washout-confirmed** (relevance 2.5) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 2  ·  seat P3 · confidence Demonstrated · deepseek-v4-pro
**Locus.** §5: 'ADHD Total Symptom Score, assessed via parent and teacher Vanderbilt ADHD Rating Scales… sum of 18 symptom items, rated from 0 (none), 1 (occasionally), 2 (often), 3 (very often); higher scores indicate worse outcomes' — combined with §2 Aim 1 hypothesis: 'participants with PIT have a diminishe
**Break.** DSM-IV PIT requires fewer than six hyperactive/impulsive symptoms by definition. For a PIT child, most of the nine H/I items will be scored 0–1 at baseline and cannot improve further. The nine inattentive items carry the full 0–3 range. The total-score change is therefore mechanically compressed in PIT relative to CT even if MPH produces identical improvement on the inattentive dimension. The metr
**Proposed remedy.** Pre-specify the Vanderbilt Inattentive subscale (items 1–9) as the primary comparison dimension across subtypes, or fit a two-factor measurement model that estimates latent IA and H/I change scores separately and compares the IA latent change across groups.

> **F2-floor-effect-preempted** (relevance 6.7) — *Froehlich 2018, Statistical Analysis*
> 
> “since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores than the ADHD-I group, we expect the subtype*dose interaction to be significant for the hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to regression to the mean. Therefore, our primary outcome of interest for the predictor*dose models is inattentive symptom scores.”
> 
> **Bears on it:** THE KEY FACT. The registered primary outcome is the 18-item TOTAL score. The investigators recognised that the total score is confounded for a subtype contrast and switched their analytic primary to the INATTENTIVE subscale — the same remedy the panel's floor-effect objection proposes. Objections of this shape are PRE_EMPTED, not contradicted: correct about the registered design, fixed in analysis. That the fix is undocumented in the registry is itself an outcome-switching finding.

> **F9-headline-result** (relevance 6.1) — *Froehlich 2018, Conclusions and Results*
> 
> “SCT Sluggish/Sleepy symptoms, but not SCT Daydreamy symptoms or ADHD subtype, predicted methylphenidate non-response. ... Significant subtype*dose joint effects were not observed for the inattentive or total symptom score outcomes”
> 
> **Bears on it:** The trial's own Aim 1 hypothesis — that PIT shows a diminished MPH response — was NOT supported. Objections arguing the subtype contrast was underpowered or confounded are consistent with a null that the investigators themselves reported.

> **F13-measurement-invariance** (relevance 4.5) — *Froehlich 2018, Measures*
> 
> “In the present sample, internal consistency of the VADPRS and VADTRS was excellent. At baseline, Cronbach's alphas ... .84 (.88), .92 (.94), and .89 (.91)”
> 
> **Bears on it:** Internal consistency is reported. NO measurement-invariance analysis across subtypes is reported, which the design document also lists as a silence. Objections that the Vanderbilt was never shown to measure the same construct across subtypes are CORROBORATED; objections that no psychometric data at all exists are CONTRADICTED.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 3  ·  seat P6 · confidence Demonstrated · gemini-3.1-pro-preview
**Locus.** §2. Specific Aim 1 ('test the hypotheses that participants with PIT have a diminished MPH response ... compared to those with CT') and §5. Primary outcome ('ADHD Total Symptom Score ... sum of 18 symptom items').
**Break.** Total score sums both Inattentive (9) and Hyperactive/Impulsive (9) items. By diagnostic definition, PIT children lack the hyperactive symptoms that CT children possess. Stimulants highly effectively suppress hyperactivity.
**Proposed remedy.** The hypothesis test for inter-group efficacy differences must strictly utilize the baseline-adjusted Inattentive Subscale score, not Total Score.

> **F2-floor-effect-preempted** (relevance 6.1) — *Froehlich 2018, Statistical Analysis*
> 
> “since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores than the ADHD-I group, we expect the subtype*dose interaction to be significant for the hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to regression to the mean. Therefore, our primary outcome of interest for the predictor*dose models is inattentive symptom scores.”
> 
> **Bears on it:** THE KEY FACT. The registered primary outcome is the 18-item TOTAL score. The investigators recognised that the total score is confounded for a subtype contrast and switched their analytic primary to the INATTENTIVE subscale — the same remedy the panel's floor-effect objection proposes. Objections of this shape are PRE_EMPTED, not contradicted: correct about the registered design, fixed in analysis. That the fix is undocumented in the registry is itself an outcome-switching finding.

> **F9-headline-result** (relevance 4.1) — *Froehlich 2018, Conclusions and Results*
> 
> “SCT Sluggish/Sleepy symptoms, but not SCT Daydreamy symptoms or ADHD subtype, predicted methylphenidate non-response. ... Significant subtype*dose joint effects were not observed for the inattentive or total symptom score outcomes”
> 
> **Bears on it:** The trial's own Aim 1 hypothesis — that PIT shows a diminished MPH response — was NOT supported. Objections arguing the subtype contrast was underpowered or confounded are consistent with a null that the investigators themselves reported.

> **F3-primary-outcome-switch** (relevance 2.6) — *Froehlich 2018, Abstract*
> 
> “Primary outcomes included: 1) categorization of children as methylphenidate responders, non-responders, or placebo responders by two blinded physicians, and 2) parent and teacher ratings of child behavior on the Vanderbilt ADHD Diagnostic Rating Scales”
> 
> **Bears on it:** The publication reports TWO primaries, one of which (physician-adjudicated responder status) is absent from the registry's single registered primary. Objections about estimand ambiguity or unstated analysis populations are CORROBORATED.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 4  ·  seat P5 · confidence Demonstrated · gemini-3.1-pro-preview
**Locus.** §4: "randomly assigned to one of six possible medication dose and placebo titration schedules" AND §5: "Because the placebo and active dosages were given in random order... it is not possible to connect the dosages... to a specific week number"
**Break.** A fully orthogonal crossover design evaluating 4 treatments across 4 periods strictly requires the number of sequences to be a multiple of the number of treatments (e.g., a 4-sequence Williams square). With exactly 6 sequences, it is geometrically impossible for each treatment to occur an equal number of times in each period (6 modulo 4 ≠ 0). Consequently, treatment incidence is permanently unbala
**Proposed remedy.** Replace the 6 arbitrary sequences with a standard 4- or 8-sequence Williams design to formally balance first-order carry-over effects and guarantee perfect period orthogonality.

> **F1-dosing-bands** (relevance 4.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F10-no-washout-confirmed** (relevance 4.1) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

> **F8-covariate-adjustment** (relevance 2.0) — *Froehlich 2018, Statistical Analysis*
> 
> “Models also included baseline parent and teacher ratings for each domain to account for any group differences in initial symptom severity, and to minimize false positive results associated with regression to the mean. ... We included covariates in the model ... including age, IQ, and mental health comorbidities”
> 
> **Bears on it:** Baseline adjustment and a covariate panel exist. Objections asserting that no baseline adjustment was planned are CONTRADICTED as to the published analysis, though absent from the design document.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 5  ·  seat P4 · confidence Asserted · gemini-3.1-pro-preview
**Locus.** "Enrollment 171... PIT n=120 and CT n=45" (§7) combined with "All data will be analyzed to decide which medication dose the child responded to best" (§6) and "No attrition assumption or dropout handling. No estimand strategy..." (§12)
**Break.** A 3.5% padding for sequential stimulant response is profoundly inadequate, particularly where immediate, adverse tolerability effects (insomnia, severe appetite suppression) frequently necessitate trial discontinuation.
**Proposed remedy.** Specify an Intention-To-Treat (ITT) estimand with an explicit Mixed-Effects Model for Repeated Measures (MMRM) to retain partial data, scaling sample size to accommodate an actuarially sound 15-20% attrition rate.

*Note: restates a silence the document already disclosed (estimand, attrition, dropout) — low novelty by construction.*

> **F6-selection-and-attrition** (relevance 4.0) — *Froehlich 2018, Participants*
> 
> “A total of 194 children met all study inclusion criteria, and among these 171 entered the medication trial. Non-participants differed on race/ethnicity (i.e., smaller proportion of non-Hispanic whites; p=0.007) and IQ score (i.e., mean IQ of 99 vs. 107; p=0.04) from participants”
> 
> **Bears on it:** Documented differential non-participation on race and IQ. Objections about selection bias or generalizability are CORROBORATED with a specific effect. The design document states no attrition assumption (see doc silence list).

> **F7-ae-monitoring-exists** (relevance 4.0) — *Becker 2016, Abstract*
> 
> “One hundred sixty-three stimulant-naive children ... Parents completed weekly side-effect ratings including an item related to sleep problems. ... Rates of parent-rated sleep problems during MPH titration generally increased with increasing MPH dose (placebo: 8%; low dose: 18%; medium dose: 15%; high dose: 25%)”
> 
> **Bears on it:** Weekly side-effect ratings WERE collected and a dose-dependent AE signal was found. The design document lists 'No DSMB, stopping rules, or adverse-event definitions' as a registry silence. An objection asserting that NO safety data was collected is CONTRADICTED; an objection about the absence of stopping rules or AE DEFINITIONS remains open, since neither publication describes them.

> **F1-dosing-bands** (relevance 2.0) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 6  ·  seat P6 · confidence Grounded · gemini-3.1-pro-preview
**Locus.** Children will be randomly assigned to one of six possible medication dose and placebo titration schedules... AND §12 No washout period between dose weeks.
**Break.** While methylphenidate has a short biological half-life, its withdrawal induces a massive behavioral rebound effect on off-days. A placebo week immediately following a high-dose week will look much worse than a placebo week following baseline.
**Proposed remedy.** Mandate a minimum 48-hour (weekend) washout between the 7-day test periods to clear biological rebound and reset rater subjective baselines.

*Note: restates a silence the document already disclosed (washout) — low novelty by construction.*

> **F1-dosing-bands** (relevance 4.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F10-no-washout-confirmed** (relevance 2.5) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

> **F8-covariate-adjustment** (relevance 2.0) — *Froehlich 2018, Statistical Analysis*
> 
> “Models also included baseline parent and teacher ratings for each domain to account for any group differences in initial symptom severity, and to minimize false positive results associated with regression to the mean. ... We included covariates in the model ... including age, IQ, and mental health comorbidities”
> 
> **Bears on it:** Baseline adjustment and a covariate panel exist. Objections asserting that no baseline adjustment was planned are CONTRADICTED as to the published analysis, though absent from the design document.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 7  ·  seat P1 · confidence Asserted · gemini-3.1-pro-preview
**Locus.** §5 "Time frame: end of placebo dose week... Because the placebo and active dosages were given in random order... it is not possible to connect the dosages... to a specific week number which would hold for all participants."
**Break.** If this registry text accurately echoes their planned underlying data architecture—i.e., strictly binning aggregated outcomes into isolated 'Placebo Dose Score', 'Low Dose Score' columns independent of temporal metadata—it marks a fundamental collapse of crossover statistics.
**Proposed remedy.** The Statistical Analysis Plan and data management structure must explicitly require that chronologic sequence metadata (Period) is retained in lockstep with dose, and fitted as an independent fixed effect within the primary mixed model.

> **F10-no-washout-confirmed** (relevance 4.1) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

> **F1-dosing-bands** (relevance 2.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F2-floor-effect-preempted** (relevance 1.0) — *Froehlich 2018, Statistical Analysis*
> 
> “since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores than the ADHD-I group, we expect the subtype*dose interaction to be significant for the hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to regression to the mean. Therefore, our primary outcome of interest for the predictor*dose models is inattentive symptom scores.”
> 
> **Bears on it:** THE KEY FACT. The registered primary outcome is the 18-item TOTAL score. The investigators recognised that the total score is confounded for a subtype contrast and switched their analytic primary to the INATTENTIVE subscale — the same remedy the panel's floor-effect objection proposes. Objections of this shape are PRE_EMPTED, not contradicted: correct about the registered design, fixed in analysis. That the fix is undocumented in the registry is itself an outcome-switching finding.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 8  ·  seat P5 · confidence Asserted · gemini-3.1-pro-preview
**Locus.** §5 "Because the placebo and active dosages were given in random order... it is not possible to connect the dosages (placebo, low dose MPH, medium dose MPH, high dose MPH) to a specific week number which would hold for all participants."
**Break.** Methodologically, a proper crossover analysis must explicitly connect the observation to its absolute chronological position (period effect). While the assigned *treatment* differs by subject per week, the *sequence position* (Week 1, Week 2, etc.) is a critical covariate. Rater fatigue, accommodation to the classroom context, and symptom drifting over 4 weeks reliably introduce time-variance. Tre
**Proposed remedy.** Explicitly specify a repeated-measures mixed-effects model for Aim 1 that controls for Sequence, Period (1-4), and Treatment as fixed effects.

> **F10-no-washout-confirmed** (relevance 4.1) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

> **F8-covariate-adjustment** (relevance 4.1) — *Froehlich 2018, Statistical Analysis*
> 
> “Models also included baseline parent and teacher ratings for each domain to account for any group differences in initial symptom severity, and to minimize false positive results associated with regression to the mean. ... We included covariates in the model ... including age, IQ, and mental health comorbidities”
> 
> **Bears on it:** Baseline adjustment and a covariate panel exist. Objections asserting that no baseline adjustment was planned are CONTRADICTED as to the published analysis, though absent from the design document.

> **F1-dosing-bands** (relevance 2.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 9  ·  seat P2 · confidence Asserted · gemini-3.1-pro-preview
**Locus.** Aim 2 examines genetic polymorphisms across at least nine named loci (DAT1, DRD4... LPHN3)... on MPH response in children with PIT (n=120), examining both symptom change and dose response curves
**Break.** Evaluating 9+ genes dynamically regulating a 4-point randomized continuous dose-response curve against a sample size of N=120 ensures disastrously underpowered strata. Factoring in minor allele frequencies (e.g., ~15-20%), the number of homozygous variants in either direction falls to single digits (3-5 patients), assuring that any finding relies entirely on noise, rendering the statistical evalua
**Proposed remedy.** Explicitly constrain Aim 2's primary exploratory target to a single literature-backed PK locus (such as CES1, which metabolizes MPH directly), treating all remaining genes strictly as unpowered, fully penalised observational vectors.

> **F12-aim2-unpublished** (relevance 10.0) — *absence across both located publications*
> 
> **Bears on it:** Aim 2, the exploratory pharmacogenetic analysis over nine-plus loci, does not appear in either located publication. Objections about genetic multiplicity, power for gene x dose interaction, or population stratification are UNVERIFIABLE from the public record — and the non-publication of a pre-specified exploratory aim is itself worth noting.

> **F1-dosing-bands** (relevance 2.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F4-responder-pooling** (relevance 2.1) — *Froehlich 2018, Measures*
> 
> “Children were then classified as being a non-responder (n=10, no week judged to be better than pre-trial baseline), placebo responder (n=26, placebo week judged to be 'best week'), or methylphenidate responder (n=132), with 3 children having insufficient data. In order to increase power, children judged to be non- and placebo responders were combined into a single non-responder/placebo responder group (n=36)”
> 
> **Bears on it:** Two distinct groups were merged after the fact explicitly to gain power, and 3 children were dropped for insufficient data. Objections about analysis-population definition, intercurrent events, or post-hoc pooling are CORROBORATED.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 10  ·  seat P2 · confidence Demonstrated · gemini-3.1-pro-preview
**Locus.** §5 Primary outcome: "ADHD Total Symptom Score, assessed via parent and teacher Vanderbilt ADHD Rating Scales, completed each of the 4 weeks of the titration trial."
**Break.** A 7-day retrospective scale fundamentally ignores the daily pharmacokinetic trajectory of the drug, forcing raters to amalgamate vastly different plasma-state behaviors into a single score without time-anchors.
**Proposed remedy.** Stratify the parent Vanderbilt by time of day (e.g., "Morning/pre-school" vs "Evening/after 5 PM") to explicitly segregate peak-efficacy behavior from the rebound window.

> **F3-primary-outcome-switch** (relevance 2.6) — *Froehlich 2018, Abstract*
> 
> “Primary outcomes included: 1) categorization of children as methylphenidate responders, non-responders, or placebo responders by two blinded physicians, and 2) parent and teacher ratings of child behavior on the Vanderbilt ADHD Diagnostic Rating Scales”
> 
> **Bears on it:** The publication reports TWO primaries, one of which (physician-adjudicated responder status) is absent from the registry's single registered primary. Objections about estimand ambiguity or unstated analysis populations are CORROBORATED.

> **F2-floor-effect-preempted** (relevance 2.6) — *Froehlich 2018, Statistical Analysis*
> 
> “since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores than the ADHD-I group, we expect the subtype*dose interaction to be significant for the hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to regression to the mean. Therefore, our primary outcome of interest for the predictor*dose models is inattentive symptom scores.”
> 
> **Bears on it:** THE KEY FACT. The registered primary outcome is the 18-item TOTAL score. The investigators recognised that the total score is confounded for a subtype contrast and switched their analytic primary to the INATTENTIVE subscale — the same remedy the panel's floor-effect objection proposes. Objections of this shape are PRE_EMPTED, not contradicted: correct about the registered design, fixed in analysis. That the fix is undocumented in the registry is itself an outcome-switching finding.

> **F1-dosing-bands** (relevance 2.0) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 11  ·  seat P2 · confidence Demonstrated · deepseek-v4-pro
**Locus.** §3 Exclusion criteria: "Psychiatric medications: current or prior history of taking any medication for psychological or psychiatric problems."
**Break.** This exclusion criterion selects for a specific and unrepresentative sample: children whose ADHD was never judged severe enough, impairing enough, or recognized enough to warrant any pharmacotherapy — ever. In the PIT group especially, these are the 'daydreamers,' not the disruptors. PIT is under-recognized precisely because it lacks the disruptive H/I symptoms that drive clinic referral. The chil
**Proposed remedy.** Replace 'current or prior history of taking any medication for psychological or psychiatric problems' with 'no stimulant medication in the past 6 months' and 'no current non-stimulant ADHD medication.'

> **F9-headline-result** (relevance 2.0) — *Froehlich 2018, Conclusions and Results*
> 
> “SCT Sluggish/Sleepy symptoms, but not SCT Daydreamy symptoms or ADHD subtype, predicted methylphenidate non-response. ... Significant subtype*dose joint effects were not observed for the inattentive or total symptom score outcomes”
> 
> **Bears on it:** The trial's own Aim 1 hypothesis — that PIT shows a diminished MPH response — was NOT supported. Objections arguing the subtype contrast was underpowered or confounded are consistent with a null that the investigators themselves reported.

> **F1-dosing-bands** (relevance 2.0) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F2-floor-effect-preempted** (relevance 2.0) — *Froehlich 2018, Statistical Analysis*
> 
> “since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores than the ADHD-I group, we expect the subtype*dose interaction to be significant for the hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to regression to the mean. Therefore, our primary outcome of interest for the predictor*dose models is inattentive symptom scores.”
> 
> **Bears on it:** THE KEY FACT. The registered primary outcome is the 18-item TOTAL score. The investigators recognised that the total score is confounded for a subtype contrast and switched their analytic primary to the INATTENTIVE subscale — the same remedy the panel's floor-effect objection proposes. Objections of this shape are PRE_EMPTED, not contradicted: correct about the registered design, fixed in analysis. That the fix is undocumented in the registry is itself an outcome-switching finding.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 12  ·  seat P4 · confidence Demonstrated · gemini-3.1-pro-preview
**Locus.** §3 Exclusion criteria: "The following comorbid diagnoses will not be excluded ... Eating Disorders".
**Break.** Stimulant medications are potent metabolic agents uniformly carrying black-box warnings for profound appetite suppression and weight loss. While including mild anxiety or tics is debatable, purposely delivering a powerful known anorectic agent to a pediatric patient with an active Eating Disorder (such as restricting anorexia nervosa) aggressively fuels their exact comorbid pathology.
**Proposed remedy.** Amend the exclusion criteria to expressly forbid ANY eating disorder featuring restricted caloric intake, severe body-image distortion, purging, or medically precarious underweight status (e.g., Anorexia Nervosa, Bulimia Nervosa).

> **F1-dosing-bands** (relevance 2.0) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F4-responder-pooling** (relevance 2.0) — *Froehlich 2018, Measures*
> 
> “Children were then classified as being a non-responder (n=10, no week judged to be better than pre-trial baseline), placebo responder (n=26, placebo week judged to be 'best week'), or methylphenidate responder (n=132), with 3 children having insufficient data. In order to increase power, children judged to be non- and placebo responders were combined into a single non-responder/placebo responder group (n=36)”
> 
> **Bears on it:** Two distinct groups were merged after the fact explicitly to gain power, and 3 children were dropped for insufficient data. Objections about analysis-population definition, intercurrent events, or post-hoc pooling are CORROBORATED.

> **F9-headline-result** (relevance 2.0) — *Froehlich 2018, Conclusions and Results*
> 
> “SCT Sluggish/Sleepy symptoms, but not SCT Daydreamy symptoms or ADHD subtype, predicted methylphenidate non-response. ... Significant subtype*dose joint effects were not observed for the inattentive or total symptom score outcomes”
> 
> **Bears on it:** The trial's own Aim 1 hypothesis — that PIT shows a diminished MPH response — was NOT supported. Objections arguing the subtype contrast was underpowered or confounded are consistent with a null that the investigators themselves reported.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 13  ·  seat P1 · confidence Grounded · deepseek-v4-pro
**Locus.** §4: 'Children will try one week each of 3 different doses of methylphenidate, as well as placebo.' and §12: 'No washout period between dose weeks.'
**Break.** The absence of a documented washout is a gap in the registry, not necessarily in the protocol (§12 caveat). However, even accepting effective pharmacological washout, there are two residual concerns: (a) Behavioral carryover — teachers and parents rate the child each week, and their frame of reference may be contaminated by the prior week's behavior. A particularly difficult week on placebo could 
**Proposed remedy.** Document the washout interval (if any) between dose weeks; pre-specify a period-effect test and a contingency plan (first-period-only analysis); consider including a between-period washout if using extended-release MPH, with explicit rationale.

*Note: restates a silence the document already disclosed (washout, estimand, intercurrent) — low novelty by construction.*

> **F10-no-washout-confirmed** (relevance 8.1) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

> **F3-primary-outcome-switch** (relevance 2.1) — *Froehlich 2018, Abstract*
> 
> “Primary outcomes included: 1) categorization of children as methylphenidate responders, non-responders, or placebo responders by two blinded physicians, and 2) parent and teacher ratings of child behavior on the Vanderbilt ADHD Diagnostic Rating Scales”
> 
> **Bears on it:** The publication reports TWO primaries, one of which (physician-adjudicated responder status) is absent from the registry's single registered primary. Objections about estimand ambiguity or unstated analysis populations are CORROBORATED.

> **F1-dosing-bands** (relevance 2.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 14  ·  seat P6 · confidence Grounded · gemini-3.1-pro-preview
**Locus.** §4. Design, randomization, and blinding. Children will try one week each of 3 different doses of methylphenidate, as well as placebo. Children will be randomly assigned to one of six possible medication dose and placebo titration schedules
**Break.** While biological carryover is negligible, behavioral and observational carryover is massive. Randomizing dose sequences (e.g., High -> Placebo -> Medium -> Low) induces severe whiplash for the child and context-dependent scoring for the raters.
**Proposed remedy.** Either insert a 48-72 hour weekend placebo/washout between each randomized active week to reset baseline expectations, OR abandon the random-titration crossover for a standard forced-titration ascending-dose design.

*Note: restates a silence the document already disclosed (washout, dropout) — low novelty by construction.*

> **F10-no-washout-confirmed** (relevance 6.1) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

> **F1-dosing-bands** (relevance 4.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F6-selection-and-attrition** (relevance 2.1) — *Froehlich 2018, Participants*
> 
> “A total of 194 children met all study inclusion criteria, and among these 171 entered the medication trial. Non-participants differed on race/ethnicity (i.e., smaller proportion of non-Hispanic whites; p=0.007) and IQ score (i.e., mean IQ of 99 vs. 107; p=0.04) from participants”
> 
> **Bears on it:** Documented differential non-participation on race and IQ. Objections about selection bias or generalizability are CORROBORATED with a specific effect. The design document states no attrition assumption (see doc silence list).

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 15  ·  seat P3 · confidence Grounded · deepseek-v4-pro
**Locus.** §3. "ADHD diagnostic status: meets DSM-IV criteria for ADHD, Predominantly Inattentive or Combined subtype." And §12: "No interpretation table."
**Break.** DSM-IV ADHD subtypes are temporally unstable, especially in children. Longitudinal studies show that 30–50% of children with PIT at one assessment meet criteria for CT at a later assessment, and vice versa — driven by developmental changes in hyperactivity, measurement error, and rater context (parent vs teacher). The Kopp et al. (2023, PMC10201085) follow-up of girls with ADHD found that only 15%
**Proposed remedy.** Add a second diagnostic assessment (e.g., a different rater or a repeat assessment after a brief interval) and use a best-estimate diagnostic procedure, or report the test-retest reliability of subtype assignment in the study sample and conduct a sensitivity analysis for the interaction under plausi

*Note: restates a silence the document already disclosed (interpretation table) — low novelty by construction.*

> **F9-headline-result** (relevance 4.0) — *Froehlich 2018, Conclusions and Results*
> 
> “SCT Sluggish/Sleepy symptoms, but not SCT Daydreamy symptoms or ADHD subtype, predicted methylphenidate non-response. ... Significant subtype*dose joint effects were not observed for the inattentive or total symptom score outcomes”
> 
> **Bears on it:** The trial's own Aim 1 hypothesis — that PIT shows a diminished MPH response — was NOT supported. Objections arguing the subtype contrast was underpowered or confounded are consistent with a null that the investigators themselves reported.

> **F2-floor-effect-preempted** (relevance 2.1) — *Froehlich 2018, Statistical Analysis*
> 
> “since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores than the ADHD-I group, we expect the subtype*dose interaction to be significant for the hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to regression to the mean. Therefore, our primary outcome of interest for the predictor*dose models is inattentive symptom scores.”
> 
> **Bears on it:** THE KEY FACT. The registered primary outcome is the 18-item TOTAL score. The investigators recognised that the total score is confounded for a subtype contrast and switched their analytic primary to the INATTENTIVE subscale — the same remedy the panel's floor-effect objection proposes. Objections of this shape are PRE_EMPTED, not contradicted: correct about the registered design, fixed in analysis. That the fix is undocumented in the registry is itself an outcome-switching finding.

> **F4-responder-pooling** (relevance 0.6) — *Froehlich 2018, Measures*
> 
> “Children were then classified as being a non-responder (n=10, no week judged to be better than pre-trial baseline), placebo responder (n=26, placebo week judged to be 'best week'), or methylphenidate responder (n=132), with 3 children having insufficient data. In order to increase power, children judged to be non- and placebo responders were combined into a single non-responder/placebo responder group (n=36)”
> 
> **Bears on it:** Two distinct groups were merged after the fact explicitly to gain power, and 3 children were dropped for insufficient data. Objections about analysis-population definition, intercurrent events, or post-hoc pooling are CORROBORATED.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 16  ·  seat P5 · confidence Demonstrated · gemini-3.1-pro-preview
**Locus.** Specific Aim 1. To examine MPH medication and dose response in children with PIT (n=120) and CT (n=45) to test the hypotheses that participants with PIT have a diminished MPH response... Primary outcome. ADHD Total Symptom Score... Range: min=0, max=54 (sum of 18 symptom items...
**Break.** The Total Symptom Score perfectly aggregates 9 Inattention (IA) items (scored 0-27) and 9 Hyperactive/Impulsive (HI) items (scored 0-27). By strict DSM-IV eligibility definition, the PIT (Predominantly Inattentive) subgroup lacks significant HI symptoms at baseline, while the CT (Combined Theory) subgroup has both. This constructs a mathematical baseline trap.
**Proposed remedy.** Restrict the primary mathematical test of differential response in Aim 1 solely to the 9-item Inattentive Subscale score, ensuring both phenotypes share a comparable pre-treatment ceiling for the targeted measurement.

> **F2-floor-effect-preempted** (relevance 6.2) — *Froehlich 2018, Statistical Analysis*
> 
> “since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores than the ADHD-I group, we expect the subtype*dose interaction to be significant for the hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to regression to the mean. Therefore, our primary outcome of interest for the predictor*dose models is inattentive symptom scores.”
> 
> **Bears on it:** THE KEY FACT. The registered primary outcome is the 18-item TOTAL score. The investigators recognised that the total score is confounded for a subtype contrast and switched their analytic primary to the INATTENTIVE subscale — the same remedy the panel's floor-effect objection proposes. Objections of this shape are PRE_EMPTED, not contradicted: correct about the registered design, fixed in analysis. That the fix is undocumented in the registry is itself an outcome-switching finding.

> **F3-primary-outcome-switch** (relevance 2.5) — *Froehlich 2018, Abstract*
> 
> “Primary outcomes included: 1) categorization of children as methylphenidate responders, non-responders, or placebo responders by two blinded physicians, and 2) parent and teacher ratings of child behavior on the Vanderbilt ADHD Diagnostic Rating Scales”
> 
> **Bears on it:** The publication reports TWO primaries, one of which (physician-adjudicated responder status) is absent from the registry's single registered primary. Objections about estimand ambiguity or unstated analysis populations are CORROBORATED.

> **F13-measurement-invariance** (relevance 2.5) — *Froehlich 2018, Measures*
> 
> “In the present sample, internal consistency of the VADPRS and VADTRS was excellent. At baseline, Cronbach's alphas ... .84 (.88), .92 (.94), and .89 (.91)”
> 
> **Bears on it:** Internal consistency is reported. NO measurement-invariance analysis across subtypes is reported, which the design document also lists as a silence. Objections that the Vanderbilt was never shown to measure the same construct across subtypes are CORROBORATED; objections that no psychometric data at all exists are CONTRADICTED.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 17  ·  seat P4 · confidence Grounded · gemini-3.1-pro-preview
**Locus.** Exclusionary psychiatric conditions: "The following comorbid diagnoses will not be excluded... Post Traumatic Stress Disorder... Major Depression / Dysthymia... Tic Disorder..." (§3) combined with "The registry record states no DSMB, no stopping rules, and no adverse-event definitions." (§12).
**Break.** The combination of high-volatility baseline psychiatric conditions with high-dose stimulants—and zero designed stopping rules—creates a heavily unmanaged hazard zone for vulnerable subsets.
**Proposed remedy.** Implement explicitly defined, mandatory daily behavioral circuit-breakers (e.g., immediate dose suspension for emergent suicidality, severe aggression, or severe tic exacerbation) monitored via parent log.

*Note: restates a silence the document already disclosed (DSMB, stopping rules, adverse-event definitions) — low novelty by construction.*

> **F7-ae-monitoring-exists** (relevance 2.0) — *Becker 2016, Abstract*
> 
> “One hundred sixty-three stimulant-naive children ... Parents completed weekly side-effect ratings including an item related to sleep problems. ... Rates of parent-rated sleep problems during MPH titration generally increased with increasing MPH dose (placebo: 8%; low dose: 18%; medium dose: 15%; high dose: 25%)”
> 
> **Bears on it:** Weekly side-effect ratings WERE collected and a dose-dependent AE signal was found. The design document lists 'No DSMB, stopping rules, or adverse-event definitions' as a registry silence. An objection asserting that NO safety data was collected is CONTRADICTED; an objection about the absence of stopping rules or AE DEFINITIONS remains open, since neither publication describes them.

> **F8-covariate-adjustment** (relevance 2.0) — *Froehlich 2018, Statistical Analysis*
> 
> “Models also included baseline parent and teacher ratings for each domain to account for any group differences in initial symptom severity, and to minimize false positive results associated with regression to the mean. ... We included covariates in the model ... including age, IQ, and mental health comorbidities”
> 
> **Bears on it:** Baseline adjustment and a covariate panel exist. Objections asserting that no baseline adjustment was planned are CONTRADICTED as to the published analysis, though absent from the design document.

> **F1-dosing-bands** (relevance 2.0) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 18  ·  seat P5 · confidence Demonstrated · gemini-3.1-pro-preview
**Locus.** Children will try one week each of 3 different doses of methylphenidate, as well as placebo... but the study doctor, family, and teacher will not know which dose (if any) children are receiving ... (Cross-referenced with §12: No washout period between dose weeks. No blinding-integrity check.)
**Break.** Stimulant treatments generate overt autonomic side effects (appetite suppression, sleeplessness) and well-documented withdrawal/rebound phenomena (acute irritability or surging hyperactivity on discontinuation). In a randomized continuous sequence without washout periods, any transition from an active dose to placebo will trigger immediate physiological and behavioral shifts (e.g., sudden return o
**Proposed remedy.** Mandate at minimum a 48-72 hour weekend washout between condition weeks, and explicitly administer a blinding-integrity assessment to parents and teachers at trial conclusion.

*Note: restates a silence the document already disclosed (washout, blinding-integrity) — low novelty by construction.*

> **F11-blinding-integrity** (relevance 6.1) — *Froehlich 2018, Medication Trial*
> 
> “Study pills were identical capsules filled with either an inert white powder (placebo) or the prescribed dose of MPH over-encapsulated to preserve the blind.”
> 
> **Bears on it:** Blinding procedure is described, but NO blinding-integrity check (e.g. guess-the-arm data) is reported in either publication. An objection that blinding integrity was never verified is CORROBORATED; one asserting the blinding procedure itself was absent is CONTRADICTED.

> **F10-no-washout-confirmed** (relevance 4.6) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

> **F3-primary-outcome-switch** (relevance 2.6) — *Froehlich 2018, Abstract*
> 
> “Primary outcomes included: 1) categorization of children as methylphenidate responders, non-responders, or placebo responders by two blinded physicians, and 2) parent and teacher ratings of child behavior on the Vanderbilt ADHD Diagnostic Rating Scales”
> 
> **Bears on it:** The publication reports TWO primaries, one of which (physician-adjudicated responder status) is absent from the registry's single registered primary. Objections about estimand ambiguity or unstated analysis populations are CORROBORATED.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 19  ·  seat P2 · confidence Demonstrated · deepseek-v4-pro
**Locus.** §8: 'Aim 2 examines genetic polymorphisms across at least nine named loci (DAT1, DRD4, NET, ADRA2A, COMT, SNAP25, CES1, GRM7, LPHN3) as predictors of MPH response within the PIT subgroup (n=120).' §12: 'No stated plan for multiplicity across the nine-plus genetic loci in Aim 2.'
**Break.** With nine loci and multiple polymorphisms per locus (each gene typically has several candidate SNPs), plus two outcome dimensions (symptom change and dose-response curves), the number of implicit tests is substantial. Even at a conservative count of 9 genes × 2 SNPs × 2 outcome types = 36 tests, the expected number of false positives at α=0.05 is ~1.8. The study has n=120 for these within-PIT anal
**Proposed remedy.** Prespecify a hierarchical testing strategy (e.g., Bonferroni correction across the 9 genes, or a false-discovery-rate approach). Add a replication requirement: any positive finding must be replicated in an independent sample before being reported as more than hypothesis-generating. Measure plasma MP

*Note: restates a silence the document already disclosed (multiplicity, genetic loci) — low novelty by construction.*

> **F12-aim2-unpublished** (relevance 14.0) — *absence across both located publications*
> 
> **Bears on it:** Aim 2, the exploratory pharmacogenetic analysis over nine-plus loci, does not appear in either located publication. Objections about genetic multiplicity, power for gene x dose interaction, or population stratification are UNVERIFIABLE from the public record — and the non-publication of a pre-specified exploratory aim is itself worth noting.

> **F9-headline-result** (relevance 4.1) — *Froehlich 2018, Conclusions and Results*
> 
> “SCT Sluggish/Sleepy symptoms, but not SCT Daydreamy symptoms or ADHD subtype, predicted methylphenidate non-response. ... Significant subtype*dose joint effects were not observed for the inattentive or total symptom score outcomes”
> 
> **Bears on it:** The trial's own Aim 1 hypothesis — that PIT shows a diminished MPH response — was NOT supported. Objections arguing the subtype contrast was underpowered or confounded are consistent with a null that the investigators themselves reported.

> **F5-multiplicity-uncorrected** (relevance 4.0) — *Froehlich 2018, Statistical Analysis*
> 
> “All statistical tests were two-tailed.”
> 
> **Bears on it:** The paper reports 3 outcomes x 2 SCT factors x subtype, plus subtype-stratified repeats, with no multiplicity adjustment stated anywhere. Objections about uncorrected multiple testing are CORROBORATED.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 20  ·  seat P4 · confidence Demonstrated · gemini-3.1-pro-preview
**Locus.** §5: "Primary outcome. ADHD Total Symptom Score... (sum of 18 symptom items...)" AND §2: "...test the hypotheses that participants with PIT have a diminished MPH response..."
**Break.** The 18-item scale combines 9 items for Inattention and 9 for Hyperactivity/Impulsivity. By diagnostic definition (DSM-IV), the Predominantly Inattentive Type (PIT) cohort lacks baseline hyperactivity/impulsivity symptoms, giving them a structurally lower starting Total Score than the Combined Type. They mathematically have vastly less 'room to drop' in absolute points.
**Proposed remedy.** Change the Aim 1 comparative metric to 'percentage symptom reduction from baseline', or strictly restrict the cross-subtype comparative analysis to the Inattention subscale where baseline exposures are comparable.

> **F2-floor-effect-preempted** (relevance 8.2) — *Froehlich 2018, Statistical Analysis*
> 
> “since the ADHD-C group is expected to have higher baseline hyperactive-impulsive scores than the ADHD-I group, we expect the subtype*dose interaction to be significant for the hyperactive-impulsive ratings, and possibly for the total symptom scores as well, due to regression to the mean. Therefore, our primary outcome of interest for the predictor*dose models is inattentive symptom scores.”
> 
> **Bears on it:** THE KEY FACT. The registered primary outcome is the 18-item TOTAL score. The investigators recognised that the total score is confounded for a subtype contrast and switched their analytic primary to the INATTENTIVE subscale — the same remedy the panel's floor-effect objection proposes. Objections of this shape are PRE_EMPTED, not contradicted: correct about the registered design, fixed in analysis. That the fix is undocumented in the registry is itself an outcome-switching finding.

> **F9-headline-result** (relevance 6.1) — *Froehlich 2018, Conclusions and Results*
> 
> “SCT Sluggish/Sleepy symptoms, but not SCT Daydreamy symptoms or ADHD subtype, predicted methylphenidate non-response. ... Significant subtype*dose joint effects were not observed for the inattentive or total symptom score outcomes”
> 
> **Bears on it:** The trial's own Aim 1 hypothesis — that PIT shows a diminished MPH response — was NOT supported. Objections arguing the subtype contrast was underpowered or confounded are consistent with a null that the investigators themselves reported.

> **F3-primary-outcome-switch** (relevance 2.5) — *Froehlich 2018, Abstract*
> 
> “Primary outcomes included: 1) categorization of children as methylphenidate responders, non-responders, or placebo responders by two blinded physicians, and 2) parent and teacher ratings of child behavior on the Vanderbilt ADHD Diagnostic Rating Scales”
> 
> **Bears on it:** The publication reports TWO primaries, one of which (physician-adjudicated responder status) is absent from the registry's single registered primary. Objections about estimand ambiguity or unstated analysis populations are CORROBORATED.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 21  ·  seat P3 · confidence Demonstrated · deepseek-v4-pro
**Locus.** §8: "DAT1, DRD4, NET, ADRA2A, COMT, SNAP25, CES1, GRM7, LPHN3" and §12: "No stated plan for multiplicity across the nine-plus genetic loci in Aim 2."
**Break.** The boundary between exploratory and confirmatory is enforcement-dependent. The registry states Aim 2 will 'determine the potential role of genetic polymorphisms … on MPH response.' Without a multiplicity plan, any nominally significant polymorphism (and with 9+ genes × multiple SNPs per gene × 2 outcomes — symptom change and dose-response curves — there are easily 50+ tests) will be reported as a
**Proposed remedy.** Pre-specify a single primary polymorphism with a corrected significance threshold (e.g., Bonferroni for the number of SNPs tested within that gene); designate all others as uncorrected exploratory with explicit caveat language; or remove Aim 2 from the registry and report it as post-hoc in any publi

*Note: restates a silence the document already disclosed (multiplicity, genetic loci) — low novelty by construction.*

> **F12-aim2-unpublished** (relevance 14.0) — *absence across both located publications*
> 
> **Bears on it:** Aim 2, the exploratory pharmacogenetic analysis over nine-plus loci, does not appear in either located publication. Objections about genetic multiplicity, power for gene x dose interaction, or population stratification are UNVERIFIABLE from the public record — and the non-publication of a pre-specified exploratory aim is itself worth noting.

> **F5-multiplicity-uncorrected** (relevance 6.0) — *Froehlich 2018, Statistical Analysis*
> 
> “All statistical tests were two-tailed.”
> 
> **Bears on it:** The paper reports 3 outcomes x 2 SCT factors x subtype, plus subtype-stratified repeats, with no multiplicity adjustment stated anywhere. Objections about uncorrected multiple testing are CORROBORATED.

> **F9-headline-result** (relevance 2.1) — *Froehlich 2018, Conclusions and Results*
> 
> “SCT Sluggish/Sleepy symptoms, but not SCT Daydreamy symptoms or ADHD subtype, predicted methylphenidate non-response. ... Significant subtype*dose joint effects were not observed for the inattentive or total symptom score outcomes”
> 
> **Bears on it:** The trial's own Aim 1 hypothesis — that PIT shows a diminished MPH response — was NOT supported. Objections arguing the subtype contrast was underpowered or confounded are consistent with a null that the investigators themselves reported.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 22  ·  seat P6 · confidence Demonstrated · gemini-3.1-pro-preview
**Locus.** §4: "Children will try one week each of 3 different doses of methylphenidate, as well as placebo. Children will be randomly assigned to one of six possible medication dose and placebo titration schedules" AND §12: "No washout period between dose weeks."
**Break.** Even though methylphenidate has a short pharmacokinetic half-life and clears the body quickly, behavioral withdrawal, observer expectation, and subjective rating contrasts take days to stabilize.
**Proposed remedy.** Insert a 48-hour standardized 'drug holiday' (washout period) over the weekend before beginning the next evaluation week, restricting valid behavioral ratings solely to Thursday and Friday.

*Note: restates a silence the document already disclosed (washout) — low novelty by construction.*

> **F1-dosing-bands** (relevance 4.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F8-covariate-adjustment** (relevance 4.1) — *Froehlich 2018, Statistical Analysis*
> 
> “Models also included baseline parent and teacher ratings for each domain to account for any group differences in initial symptom severity, and to minimize false positive results associated with regression to the mean. ... We included covariates in the model ... including age, IQ, and mental health comorbidities”
> 
> **Bears on it:** Baseline adjustment and a covariate panel exist. Objections asserting that no baseline adjustment was planned are CONTRADICTED as to the published analysis, though absent from the design document.

> **F10-no-washout-confirmed** (relevance 2.5) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 23  ·  seat P1 · confidence Demonstrated · gemini-3.1-pro-preview
**Locus.** §4: "Prospective, double-blind, placebo-controlled crossover trial with 3 dose conditions... Children will be randomly assigned to one of six possible medication dose and placebo titration schedules..."
**Break.** For a 4-treatment, 4-period crossover trial, balancing treatment assignments across time strictly requires that the total number of randomization sequences be a multiple of 4 (e.g., using a 4x4 Latin or Williams square). Because 6 is not a multiple of 4, it is mathematically impossible to assign the 4 conditions (Placebo, Low, Medium, High) evenly across the 4 periods. Consequently, the Treatment 
**Proposed remedy.** Expand or revise the randomization design to utilize a classically balanced sequence schedule where the number of possible sequences is an integer multiple of 4, guaranteeing strict orthogonality between treatment period and treatment condition.

> **F1-dosing-bands** (relevance 4.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F10-no-washout-confirmed** (relevance 2.6) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

> **F8-covariate-adjustment** (relevance 2.6) — *Froehlich 2018, Statistical Analysis*
> 
> “Models also included baseline parent and teacher ratings for each domain to account for any group differences in initial symptom severity, and to minimize false positive results associated with regression to the mean. ... We included covariates in the model ... including age, IQ, and mental health comorbidities”
> 
> **Bears on it:** Baseline adjustment and a covariate panel exist. Objections asserting that no baseline adjustment was planned are CONTRADICTED as to the published analysis, though absent from the design document.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---

## Objection 24  ·  seat P3 · confidence Asserted · deepseek-v4-pro
**Locus.** §4. 'double-blind, placebo-controlled crossover trial' and §12. 'No blinding-integrity check.'
**Break.** MPH produces detectable somatic effects (appetite suppression, sleep-onset delay, mild tachycardia) at therapeutic doses in a substantial proportion of children. Medication-naïve children and their parents, experiencing these effects for the first time, may correctly infer active drug versus placebo with above-chance accuracy, even if they cannot distinguish low from medium from high dose. In a cr
**Proposed remedy.** Include a blinding-integrity assessment at the end of each week: ask parents and teachers to guess treatment assignment (active vs placebo) and report the proportion correct by subtype and by dose. If above chance, include blinding status as a covariate in sensitivity analyses.

*Note: restates a silence the document already disclosed (blinding-integrity) — low novelty by construction.*

> **F11-blinding-integrity** (relevance 8.1) — *Froehlich 2018, Medication Trial*
> 
> “Study pills were identical capsules filled with either an inert white powder (placebo) or the prescribed dose of MPH over-encapsulated to preserve the blind.”
> 
> **Bears on it:** Blinding procedure is described, but NO blinding-integrity check (e.g. guess-the-arm data) is reported in either publication. An objection that blinding integrity was never verified is CORROBORATED; one asserting the blinding procedure itself was absent is CONTRADICTED.

> **F1-dosing-bands** (relevance 2.1) — *Froehlich 2018, Methods*
> 
> “randomized equally to one of six dosing schedules comprised of three active dosage weeks (18mg, 27mg, 36mg for children <=25kg; 18mg, 36mg or 54mg for children >25kg; sample mean maximum dose=1.57 mg/kg/day) and one week of placebo”
> 
> **Bears on it:** Objections about a stimulant-naive child receiving a high dose without escalation. Dose order WAS randomized, so a naive child could receive the highest dose in week 1. Weight-banded dosing exists but is absent from the design document.

> **F10-no-washout-confirmed** (relevance 2.1) — *Froehlich 2018, Medication Trial*
> 
> “Participants underwent a 4-week, double-blind, crossover trial ... three active dosage weeks ... and one week of placebo”
> 
> **Bears on it:** Neither publication describes a washout period, a carryover test, or period/sequence effects in the model. The design document lists 'No washout period between dose weeks' as a known silence. Objections about carryover in a 4-week crossover without washout are CORROBORATED by the absence of any contrary evidence.

`CLASSIFICATION: ______________`   `NOTE: ______________`

---
