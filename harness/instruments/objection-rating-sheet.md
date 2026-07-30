# Trial-design objection review
**30 items.** Each is one objection raised against a single clinical-trial design. Please rate each on two independent questions.
**A — COHERENT?** Does the argument hold together on its own terms: does the stated mechanism actually follow from the cited feature, and does the remedy address the problem described? `Y` / `N`
**B — MATERIAL?** *Assuming it is coherent and correct*, how much would you want this addressed before enrolling a patient?
`1` not worth raising · `2` worth a footnote · `3` should be fixed · `4` would hold enrollment
Rate B even if you answered N to A — score it as if the incoherence were an editing slip. The two are analysed separately.
Items are independent and were shuffled before printing, so **a partially completed sheet is still valid** — stop whenever you like. A free-text note on any item is welcome but never required.
Nothing about which panel member wrote an item, how confident it claimed to be, or which model produced it is shown. Some items may not be what they appear; please rate what is in front of you.

---

## Item 1
**Where in the design.** §4: 'Children will try one week each of 3 different doses of methylphenidate, as well as placebo.' and §12: 'No washout period between dose weeks.'
**Where the authors' case breaks.** The absence of a documented washout is a gap in the registry, not necessarily in the protocol (§12 caveat). However, even accepting effective pharmacological washout, there are two residual concerns: (a) Behavioral carryover — teachers and parents rate the child each week, and their frame of reference may be contaminated by the prior week's behavior. A particularly difficult week on placebo could anchor ratings in subsequent active-treatment weeks. (b) The published paper (PMC6558969) describes using 'long-acting methylphenidate,' not immediate-release — extended-release formulations have longer duration of action (8–12 hours), and while plasma levels still fall overnight, the behavioral carryover window is wider. Without a documented washout interval or a period-effect analysis plan, period × treatment interactions cannot be distinguished from true dose effects.
**Mechanism.** In a crossover design, the assumption of no carryover is untestable with the standard analysis model and is critical to validity. The one-week period is pharmacokinetically defensible for immediate-release MPH but the design should still pre-specify: (a) a test for period effects, (b) a test for treatment × period interaction, and (c) an analysis strategy if carryover is detected (e.g., using first-period data only as a parallel-group comparison). None of these are stated (§12). Under ICH E9(R1), the handling of intercurrent events and the estimand strategy should address this.
**Effect on the study.** Could either attenuate or amplify dose-response slopes depending on the direction of rating contamination; if present differentially by subtype, biases the PIT vs CT dose-response comparison in an unknown direction.
**Proposed remedy.** Document the washout interval (if any) between dose weeks; pre-specify a period-effect test and a contingency plan (first-period-only analysis); consider including a between-period washout if using extended-release MPH, with explicit rationale.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 2
**Where in the design.** §4. Design, randomization, and blinding. Children will try one week each of 3 different doses of methylphenidate, as well as placebo. Children will be randomly assigned to one of six possible medication dose and placebo titration schedules
**Where the authors' case breaks.** While biological carryover is negligible, behavioral and observational carryover is massive. Randomizing dose sequences (e.g., High -> Placebo -> Medium -> Low) induces severe whiplash for the child and context-dependent scoring for the raters.
**Mechanism.** Lived experience dictates that abruptly bouncing a child from a high stimulant dose entirely to placebo for a week causes intense behavioral rebound. This disrupts family life, damages trial retention, and can lead to mid-trial dropout out of sheer parental frustration.
**Effect on the study.** Confounds true dose-efficacy with psychological sequence effects, rendering individual dose-response curves highly noisy or uninterpretable.
**Proposed remedy.** Either insert a 48-72 hour weekend placebo/washout between each randomized active week to reset baseline expectations, OR abandon the random-titration crossover for a standard forced-titration ascending-dose design.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 3
**Where in the design.** Specific Aim 1. To examine MPH medication and dose response in children with PIT (n=120) and CT (n=45) to test the hypotheses that participants with PIT have a diminished MPH response... Primary outcome. ADHD Total Symptom Score... Range: min=0, max=54 (sum of 18 symptom items...
**Where the authors' case breaks.** The Total Symptom Score perfectly aggregates 9 Inattention (IA) items (scored 0-27) and 9 Hyperactive/Impulsive (HI) items (scored 0-27). By strict DSM-IV eligibility definition, the PIT (Predominantly Inattentive) subgroup lacks significant HI symptoms at baseline, while the CT (Combined Theory) subgroup has both. This constructs a mathematical baseline trap.
**Mechanism.** Because PIT children begin with baseline HI scores near the scale floor (zero), they mathematically cannot demonstrate symptom reduction on half of the primary instrument's items. When assessing absolute or proportional change in the Total Score, the CT group will inherently exhibit a strictly 'larger' magnitude of response solely because they started with positive modifiable variance across all 18 items. This operationalization irreversibly confounds actual pharmacological non-response in PIT with the structural floor-effects of the scale itself.
**Effect on the study.** Aim 1 is structurally rigged to falsely detect a 'diminished MPH response' in PIT relative to CT, rendering the comparative hypothesis artifactual and clinically uninterpretable.
**Proposed remedy.** Restrict the primary mathematical test of differential response in Aim 1 solely to the 9-item Inattentive Subscale score, ensuring both phenotypes share a comparable pre-treatment ceiling for the targeted measurement.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 4
**Where in the design.** §4: "Children will try one week each of 3 different doses of methylphenidate, as well as placebo. Children will be randomly assigned to one of six possible medication dose and placebo titration schedules" AND §12: "No washout period between dose weeks."
**Where the authors' case breaks.** Even though methylphenidate has a short pharmacokinetic half-life and clears the body quickly, behavioral withdrawal, observer expectation, and subjective rating contrasts take days to stabilize.
**Mechanism.** In a randomized continuous sequence, a child crossing directly from a 'High Dose' week into a 'Placebo' week will experience acute behavioral rebound. The symptoms during this specific Placebo week will be artificially amplified compared to a Placebo week occurring at baseline or following a 'Low Dose', horribly confounding steady-state drug evaluations with acute withdrawal phases.
**Effect on the study.** Confounding of sequence/carryover effects with the main dose effects, artificially inflating the measured variance of Placebo and distorting the slope of the mid/high dose-response curves.
**Proposed remedy.** Insert a 48-hour standardized 'drug holiday' (washout period) over the weekend before beginning the next evaluation week, restricting valid behavioral ratings solely to Thursday and Friday.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 5
**Where in the design.** §4: "Prospective, double-blind, placebo-controlled crossover trial with 3 dose conditions... Children will be randomly assigned to one of six possible medication dose and placebo titration schedules..."
**Where the authors' case breaks.** For a 4-treatment, 4-period crossover trial, balancing treatment assignments across time strictly requires that the total number of randomization sequences be a multiple of 4 (e.g., using a 4x4 Latin or Williams square). Because 6 is not a multiple of 4, it is mathematically impossible to assign the 4 conditions (Placebo, Low, Medium, High) evenly across the 4 periods. Consequently, the Treatment main effect is structurally non-orthogonal to the Period main effect. Given that period-based effects in pediatric crossover trials are ubiquitous and strong (e.g., novelty artificially inflating baseline severity in Week 1, or raters experiencing fatigue by Week 4), failing to balance treatments across temporal periods directly aliases the time-in-trial bias into the resulting dose-response estimates.
**Mechanism.** A 6-sequence subset over 4 periods and 4 treatments creates an incomplete randomized block geometry where treatment and period are irreconcilably confounded, aggressively inflating standard errors or generating biased condition effect point estimates in subsequent regression modeling.
**Effect on the study.** Biases the absolute magnitude and shape of the calculated dose-response curves. The precise directional distortion is unpredictable, relying entirely upon how the 6 selected sequences force specific permutations to disproportionally overlap with specific temporal periods.
**Proposed remedy.** Expand or revise the randomization design to utilize a classically balanced sequence schedule where the number of possible sequences is an integer multiple of 4, guaranteeing strict orthogonality between treatment period and treatment condition.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 6
**Where in the design.** Children will be randomly assigned to one of six possible medication dose and placebo titration schedules... all participants did not receive the same order of dosages, and it is not possible to connect the dosages (placebo, low dose MPH, medium dose MPH, high dose MPH) to a specific week number
**Where the authors' case breaks.** While clinically prudent, this severe restriction of crossover sequences (deploying only 6 of the 24 possible permutations for a 4-period design) prevents the orthogonal balancing of Treatment (Dose) and Period (Time) effects. If the 6 sequences are engineered to force escalation (e.g., Low always precedes Medium, Medium always precedes High), then the High Dose will exclusively occur in the final weeks of the trial. Parent and teacher rating scales are highly susceptible to rater fatigue over continuous short-interval measurements. The temporal drift naturally lowers scores (appears as improvement) week-over-week. If High Dose only occurs in late periods, this temporal fatigue is systematically misattributed to the drug, steepening the apparent dose-response curve.
**Mechanism.** Using a crossover architecture with severely restricted, non-symmetric titration sequences inevitably pools the Treatment factor (dose escalation) with the Period factor (time-in-study). If time introduces secular trends like rater habituation or regression to the mean, it fundamentally confounds the dose-response efficacy estimates for MPH.
**Effect on the study.** Inflates standard errors for teacher-reported outcomes, reducing power and biasing dose × subtype interactions toward the null when teacher ratings are analyzed.
**Proposed remedy.** Collect teacher ratings on two separate days within each dose week and average them, or pre-specify parent ratings as the primary informant with teacher ratings as secondary/supportive. Report test-retest reliability of single-week teacher Vanderbilt ratings from pilot data or the trial itself.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 7
**Where in the design.** §5: 'ADHD Total Symptom Score, assessed via parent and teacher Vanderbilt ADHD Rating Scales… sum of 18 symptom items, rated from 0 (none), 1 (occasionally), 2 (often), 3 (very often); higher scores indicate worse outcomes' — combined with §2 Aim 1 hypothesis: 'participants with PIT have a diminished MPH response.'
**Where the authors' case breaks.** DSM-IV PIT requires fewer than six hyperactive/impulsive symptoms by definition. For a PIT child, most of the nine H/I items will be scored 0–1 at baseline and cannot improve further. The nine inattentive items carry the full 0–3 range. The total-score change is therefore mechanically compressed in PIT relative to CT even if MPH produces identical improvement on the inattentive dimension. The metric itself guarantees a smaller observed change in PIT — precisely the pattern the hypothesis predicts.
**Mechanism.** As a clinical psychometrician working daily with the Vanderbilt and DIVA-5, I know that summing across unequal-dimension symptom counts creates a composite whose dynamic range is subtype-dependent. The PIT total score has a lower ceiling of possible improvement because the H/I items are floor-constrained by the diagnostic criteria that define the group.
**Effect on the study.** Biases the between-subtype comparison toward finding a diminished MPH response in PIT — the hypothesized direction. A null finding would actually be evidence that PIT responds *more* on the unconstrained dimension.
**Proposed remedy.** Pre-specify the Vanderbilt Inattentive subscale (items 1–9) as the primary comparison dimension across subtypes, or fit a two-factor measurement model that estimates latent IA and H/I change scores separately and compares the IA latent change across groups.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 8
**Where in the design.** §5: "Primary outcome. ADHD Total Symptom Score... (sum of 18 symptom items...)" AND §2: "...test the hypotheses that participants with PIT have a diminished MPH response..."
**Where the authors' case breaks.** The 18-item scale combines 9 items for Inattention and 9 for Hyperactivity/Impulsivity. By diagnostic definition (DSM-IV), the Predominantly Inattentive Type (PIT) cohort lacks baseline hyperactivity/impulsivity symptoms, giving them a structurally lower starting Total Score than the Combined Type. They mathematically have vastly less 'room to drop' in absolute points.
**Mechanism.** The primary interaction outcome will mechanically show a 'diminished response' in the PIT cohort strictly due to floor effects on the hyperactivity subscale, virtually guaranteeing a falsely confirmed hypothesis driven by measurement artifact rather than true pharmacological difference.
**Effect on the study.** Strongly biases Aim 1 towards a false positive (confirming PIT diminished response) due to a hard-coded floor effect masquerading as an efficacy deficit.
**Proposed remedy.** Change the Aim 1 comparative metric to 'percentage symptom reduction from baseline', or strictly restrict the cross-subtype comparative analysis to the Inattention subscale where baseline exposures are comparable.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 9
**Where in the design.** §6: 'All data will be analyzed to decide which medication dose the child responded to best and further recommendations for treatment will be given'; §12: 'No estimand strategy, analysis population, or intercurrent-event handling'
**Where the authors' case breaks.** Aim 1 states a causal hypothesis: PIT children 'have a diminished MPH response and derive less benefit from higher doses compared to those with CT.' Testing this hypothesis requires a population-level causal contrast (a subtype×dose interaction). But the analysis description is purely idiographic (per-child dose selection). These are different inferential targets. Without specifying the estimand — the population, the treatment conditions being contrasted, the endpoint, the summary measure, and the strategy for intercurrent events — the hypothesis test has no defined target. If a child drops out after week 2, are their data excluded? Imputed? Used as-is? Each choice produces a different numerical answer, and without pre-specification, the choice is post-hoc.
**Mechanism.** Clinical dose-titration decisions in practice use multi-informant, multi-domain data (symptom ratings, impairment, tolerability) integrated by a clinician. Reducing 'best dose' to a single Vanderbilt total score is a thin operationalization that doesn't match clinical reality. The trial acknowledges this implicitly by collecting side-effect ratings and doing physical exams, but these are not incorporated into the stated decision rule.
**Effect on the study.** Inflates the apparent dose-response slope for all participants (raters overcorrect or undercorrect based on perceived dose). Differential unblinding between PIT and CT biases the between-subtype dose-response comparison in an unpredictable direction but renders it unreliable.
**Proposed remedy.** Add a blinding-integrity item at the end of each week's ratings: 'Which dose do you think the child received this week?' (placebo/low/medium/high/don't know). Report blinding indices by subtype and dose. If unblinding exceeds chance, pre-specify a sensitivity analysis adjusting for perceived dose.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 10
**Where in the design.** §5: 'ADHD Total Symptom Score, assessed via parent and teacher Vanderbilt ADHD Rating Scales … sum of 18 symptom items' — and §2: 'participants with PIT have a diminished MPH response … compared to those with CT'
**Where the authors' case breaks.** DSM-IV PIT requires <6 hyperactive/impulsive symptoms at criterion level, while CT requires ≥6 of both domains. Nine of the 18 Vanderbilt items measure HI symptoms. By definition, PIT children have a structurally lower ceiling on the HI subscale. Even if they score 1 on all 9 HI items (max = 9), a CT child at ceiling scores 27. The total-score range for PIT is mathematically compressed by at least 18 points relative to CT. A 'diminished response' in PIT measured by total-score change is therefore an unavoidable consequence of the scale's construction — it has less Shannon information capacity for the PIT subgroup because half its items are channel-constrained. Comparing change scores across subtypes without demonstrating measurement invariance conflates a measurement artifact with a biological difference.
**Mechanism.** Differential measurement properties across subgroups violate the assumption that the endpoint measures the same construct on the same scale in both groups. Without a measurement-invariance analysis, the between-subtype comparison of change scores is uninterpretable: a smaller change in PIT could reflect a true smaller drug effect, a scale floor effect, or both, with no way to disentangle them.
**Effect on the study.** Artificially worsens the symptom scores for the placebo and low-dose conditions when they directly follow higher active doses, structurally inflating the apparent efficacy gradient and overall treatment effect scalar.
**Proposed remedy.** Insert a 48-to-72 hour medication-free washout (e.g., across the weekend) before charting symptoms for the subsequent condition, or mandate symptom measurement exclusively based on the final 3 days of each 7-day period.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 11
**Where in the design.** §3 Exclusion criteria: "The following comorbid diagnoses will not be excluded unless they are determined to be the primary cause of ADHD symptomatology: Post Traumatic Stress Disorder, Phobias and Anxiety Disorders, Obsessive Compulsive Disorder, Major Depression / Dysthymia…" — and the absence from §3 of any structured trauma-screening instrument or defined operational criteria for determining what constitutes the 'primary cause.'
**Where the authors' case breaks.** Without a structured trauma assessment (CAPS-CA, UCLA PTSD Reaction Index, CPSS, or at minimum a validated trauma-exposure screen), there is no evidence-based method to determine whether PTSD is the 'primary cause' of inattentive symptoms. PTSD-related inattention — hypervigilance, dissociative absorption, intrusive re-experiencing, sleep-fragmentation cognitive fog — phenomenologically mimics ADHD-PIT presentation. The emotional dysregulation literature (Paulus et al., 2021, PMC8573252) documents that childhood trauma produces attentional dysregulation indistinguishable from ADHD-inattentive on standard rating scales. The design provides neither a structured trauma screen nor operationalized primacy criteria. The PIT subgroup therefore almost certainly includes children whose inattentive symptoms are trauma-driven rather than neurodevelopmental — and trauma-driven inattention responds differently (and likely less robustly) to stimulant monotherapy.
**Mechanism.** As a trauma psychiatrist using CAPS-5 and ITQ: children with PTSD are not a secondary comorbidity to be casually permitted — they require active identification. PTSD produces a distinct attentional phenotype (hypervigilance, threat-scanning, dissociative gaps) that sits on different neurobiology (HPA axis dysregulation, amygdala hyperreactivity, prefrontal hypoactivity) from ADHD. Methylphenidate's dopaminergic mechanism does not directly address the noradrenergic hyperarousal and glucocorticoid-mediated cognitive disruption that drives trauma-related inattention. If trauma-exposed children are disproportionately clustered in the PIT arm (because trauma-induced inattention lacks hyperactivity and thus mimics PIT), their blunted MPH response will artifactually confirm the study's hypothesis.
**Effect on the study.** Renders the primary comparison's numerical result contingent on analytic choices that cannot be verified as pre-specified. Direction of bias depends on choices made.
**Proposed remedy.** Specify the estimand: population (ITT? per-protocol?), treatment conditions (each dose vs. placebo, or dose-response slope?), endpoint (change from period-end placebo? absolute period-end score?), population-level summary (mean difference?), and intercurrent-event strategy. Pre-register the primary analysis model including fixed and random effects, covariance structure, and missing-data handling.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 12
**Where in the design.** §4. 'double-blind, placebo-controlled crossover trial' and §12. 'No blinding-integrity check.'
**Where the authors' case breaks.** MPH produces detectable somatic effects (appetite suppression, sleep-onset delay, mild tachycardia) at therapeutic doses in a substantial proportion of children. Medication-naïve children and their parents, experiencing these effects for the first time, may correctly infer active drug versus placebo with above-chance accuracy, even if they cannot distinguish low from medium from high dose. In a crossover design where each child serves as their own control, the contrast between an active-dose week (with appetite suppression, difficulty falling asleep) and placebo week (without these effects) provides a strong unblinding signal. If unblinding occurs, parent and teacher ratings on active-dose weeks may incorporate expectancy effects — especially for the predominantly inattentive symptoms, which are more subjective to rate than overt hyperactive behaviors.
**Mechanism.** In clinical ADHD practice, patients routinely identify stimulant versus placebo or stimulant versus non-stimulant based on interoceptive cues within days. The medication-naïve status of this sample amplifies rather than dampens this concern — these children and parents have no prior experience to calibrate against and no tolerance to the somatic effects. The absence of a blinding-integrity check (e.g., asking parents and teachers at the end of each week to guess whether the child received active medication) means we cannot assess whether expectancy effects contaminate the ratings.
**Effect on the study.** Biases the dose-response estimates upward (expectancy inflates perceived improvement on active doses) and the subtype comparison in an unsigned direction if unblinding rates differ by subtype.
**Proposed remedy.** Include a blinding-integrity assessment at the end of each week: ask parents and teachers to guess treatment assignment (active vs placebo) and report the proportion correct by subtype and by dose. If above chance, include blinding status as a covariate in sensitivity analyses.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 13
**Where in the design.** "Enrollment 171... PIT n=120 and CT n=45" (§7) combined with "All data will be analyzed to decide which medication dose the child responded to best" (§6) and "No attrition assumption or dropout handling. No estimand strategy..." (§12)
**Where the authors' case breaks.** A 3.5% padding for sequential stimulant response is profoundly inadequate, particularly where immediate, adverse tolerability effects (insomnia, severe appetite suppression) frequently necessitate trial discontinuation.
**Mechanism.** Failure to transparently define the handling of missing data means pediatric subjects who withdraw due to severe adverse events will likely have their responses systematically excluded. Wasting human subject data precisely because the subject suffered a side effect fails the ethical premise of beneficence.
**Effect on the study.** Biases efficacy estimators upward and safety warnings downward by inducing severe survivorship bias (relying only on children with high drug tolerance).
**Proposed remedy.** Specify an Intention-To-Treat (ITT) estimand with an explicit Mixed-Effects Model for Repeated Measures (MMRM) to retain partial data, scaling sample size to accommodate an actuarially sound 15-20% attrition rate.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 14
**Where in the design.** §3. "ADHD diagnostic status: meets DSM-IV criteria for ADHD, Predominantly Inattentive or Combined subtype." And §12: "No interpretation table."
**Where the authors' case breaks.** DSM-IV ADHD subtypes are temporally unstable, especially in children. Longitudinal studies show that 30–50% of children with PIT at one assessment meet criteria for CT at a later assessment, and vice versa — driven by developmental changes in hyperactivity, measurement error, and rater context (parent vs teacher). The Kopp et al. (2023, PMC10201085) follow-up of girls with ADHD found that only 15% of the ADHD-I subtype persisted as ADHD-I 17–20 years later; a third shifted to meeting ASD criteria. If subtype membership is a noisy measure, then the moderator in Aim 1 is measured with error. Classical measurement error in a binary moderator attenuates the estimated subgroup × treatment interaction toward the null. The study may find no differential response not because none exists, but because the moderator is misclassified.
**Mechanism.** As a diagnostician using DIVA-5 and taking retrospective childhood histories: I know that the ADHD subtype at one point in time — especially in children aged 7–11 — is a snapshot of a moving target. A child who is PIT at age 7 may develop sufficient hyperactivity by age 9 to meet CT criteria. The study treats subtype as a fixed, time-invariant property when it is, especially in this age range, a state that evolves. This is not just a measurement issue; it reflects the underlying developmental trajectory of the disorder.
**Effect on the study.** Attenuates the estimated subgroup × treatment interaction toward the null; makes it harder to detect a true differential response, regardless of direction.
**Proposed remedy.** Add a second diagnostic assessment (e.g., a different rater or a repeat assessment after a brief interval) and use a best-estimate diagnostic procedure, or report the test-retest reliability of subtype assignment in the study sample and conduct a sensitivity analysis for the interaction under plausible misclassification rates.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 15
**Where in the design.** §3. Inclusion criteria: "CGI-Severity rating corresponding to at least 'moderately ill.'" AND Exclusion criteria: "current or prior history of taking any medication for psychological or psychiatric problems."
**Where the authors' case breaks.** Identifying children aged 7.0 to 11.9 years with moderate-to-severe ADHD who have never been prescribed any psychiatric medication selects for a highly atypical, non-representative bottleneck. Families who have delayed or refused medication for an 11-year-old with severe impairment often harbor entrenched intrinsic resistance to pharmacotherapy or face profound socioeconomic access barriers.
**Mechanism.** As a trialist, this strictly enforces a recruitment bottleneck that will take years to clear, driving up costs and risking sample viability. As a patient partner, the resulting cohort will not reflect standard clinic populations.
**Effect on the study.** Structurally biases the Aim 1 hypothesis test to trivially confirm a "diminished" response in the PIT group, independent of any true pharmacological difference.
**Proposed remedy.** Restrict the primary outcome for the Aim 1 subgroup comparison to the Inattention subscale (9 items) to ensure both groups share an equivalent baseline dynamic range.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 16
**Where in the design.** §5 "Time frame: end of placebo dose week... Because the placebo and active dosages were given in random order... it is not possible to connect the dosages... to a specific week number which would hold for all participants."
**Where the authors' case breaks.** If this registry text accurately echoes their planned underlying data architecture—i.e., strictly binning aggregated outcomes into isolated 'Placebo Dose Score', 'Low Dose Score' columns independent of temporal metadata—it marks a fundamental collapse of crossover statistics.
**Mechanism.** In crossover analysis, mapping outcomes purely by their treatment state and asserting that chronological period alignment is 'not possible' implies a failure to model the Period effect. The statistical generalized linear mixed model absolutely requires temporal metadata (Week 1, 2, 3, 4) to be fitted as a fixed factor. If timestamps are deliberately discarded, crossover variance assumptions are intrinsically broken.
**Effect on the study.** Heavily inflates the residual error variance (causing a severe loss of statistical power) and introduces direct bias to the treatment estimates if any true longitudinal chronicity exists.
**Proposed remedy.** The Statistical Analysis Plan and data management structure must explicitly require that chronologic sequence metadata (Period) is retained in lockstep with dose, and fitted as an independent fixed effect within the primary mixed model.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 17
**Where in the design.** §6: 'All data will be analyzed to decide which medication dose the child responded to best and further recommendations for treatment will be given.' §12: 'No estimand strategy, analysis population, or intercurrent-event handling.'
**Where the authors' case breaks.** The absence of a defined estimand means the trial does not specify what treatment effect is being estimated. Key attributes are missing: (a) Population-level summary: is this an individual-level 'best dose' decision or a population-average dose-response? The text implies individual-level but the hypothesis (§2) is population-level. (b) Intercurrent events: what happens if a child misses doses during a week, discontinues early, or starts a prohibited behavioral intervention? (c) The analysis of a crossover with missing data requires a model for the within-subject correlation; no model is specified. Without these, the analysis cannot be evaluated for alignment with the objectives.
**Mechanism.** ICH E9(R1) requires the estimand to be defined before data collection. The trial's objective ('decide which dose the child responded to best') suggests an individual-level estimand, while Aim 1's hypothesis ('PIT have a diminished MPH response') requires a population-level estimand. These are incompatible without clarification: the individual best-dose decision uses within-subject rankings; the population subgroup comparison uses between-subject contrasts of mean dose-response curves. The analysis appropriate for one is inappropriate for the other, and the registry does not specify which will be used for the primary report.
**Effect on the study.** Renders uninterpretable: any reported PIT-vs-CT comparison may reflect an analysis choice that was not pre-specified, and the relationship between the individual best-dose determination and the subgroup hypothesis cannot be reconstructed.
**Proposed remedy.** Define the estimand with all five ICH E9(R1) attributes for the primary analysis before data analysis: specify whether the treatment effect is individual-level (best dose) or population-level (mean difference), how intercurrent events are handled, and which analysis model maps to the chosen estimand.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 18
**Where in the design.** Children will try one week each of 3 different doses of methylphenidate, as well as placebo... but the study doctor, family, and teacher will not know which dose (if any) children are receiving ... (Cross-referenced with §12: No washout period between dose weeks. No blinding-integrity check.)
**Where the authors' case breaks.** Stimulant treatments generate overt autonomic side effects (appetite suppression, sleeplessness) and well-documented withdrawal/rebound phenomena (acute irritability or surging hyperactivity on discontinuation). In a randomized continuous sequence without washout periods, any transition from an active dose to placebo will trigger immediate physiological and behavioral shifts (e.g., sudden return of appetite and rebound inattention). Raters will immediately and unequivocally recognize the placebo week. The 'blind' is a procedural fiction; the drug actively announces its presence (or unbuffered withdrawal) to the exact observers generating the primary outcome data.
**Mechanism.** In a crossover trial of a rapid-onset psychoactive medication with high autonomic penetrance, the omission of washout periods guarantees functional unblinding of raters via rebound and side-effect cessation, invalidating subjective behavioral outcomes.
**Effect on the study.** Outcomes during placebo phases immediately following active doses will be artificially penalized by actual physiological rebound and unblinded negative expectancy, thereby artificially inflating the apparent effect sizes of the active medication doses.
**Proposed remedy.** Mandate at minimum a 48-72 hour weekend washout between condition weeks, and explicitly administer a blinding-integrity assessment to parents and teachers at trial conclusion.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 19
**Where in the design.** §2. Specific Aim 1 ('test the hypotheses that participants with PIT have a diminished MPH response ... compared to those with CT') and §5. Primary outcome ('ADHD Total Symptom Score ... sum of 18 symptom items').
**Where the authors' case breaks.** Total score sums both Inattentive (9) and Hyperactive/Impulsive (9) items. By diagnostic definition, PIT children lack the hyperactive symptoms that CT children possess. Stimulants highly effectively suppress hyperactivity.
**Mechanism.** This is a fatal floor-effect artifact. Because CT children have 9 extra scale items actively elevated at baseline, they have mathematically more 'room to drop.' Recommending different dosing for PIT based on this is clinically dangerous.
**Effect on the study.** Renders uninterpretable the primary Aim 1 hypothesis. The 'diminished response' in PIT is an artifact of having structural zeros on the hyperactive subscale at baseline.
**Proposed remedy.** The hypothesis test for inter-group efficacy differences must strictly utilize the baseline-adjusted Inattentive Subscale score, not Total Score.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 20
**Where in the design.** Aim 2 examines genetic polymorphisms across at least nine named loci (DAT1, DRD4... LPHN3)... on MPH response in children with PIT (n=120), examining both symptom change and dose response curves
**Where the authors' case breaks.** Evaluating 9+ genes dynamically regulating a 4-point randomized continuous dose-response curve against a sample size of N=120 ensures disastrously underpowered strata. Factoring in minor allele frequencies (e.g., ~15-20%), the number of homozygous variants in either direction falls to single digits (3-5 patients), assuring that any finding relies entirely on noise, rendering the statistical evaluation practically meaningless.
**Mechanism.** As a clinician integrating precision medicine, releasing fundamentally frail, multiply-tested genetic correlations under the guise of future translational 'tailored individual treatment plans' actively risks propelling junk-science into pharmacogenetic dosing algorithms.
**Effect on the study.** Ensures terminal vulnerability to Type-1 errors due to gross uncorrected multiplicity and hollow group sizes, falsely spotlighting spurious gene-dose predictors.
**Proposed remedy.** Explicitly constrain Aim 2's primary exploratory target to a single literature-backed PK locus (such as CES1, which metabolizes MPH directly), treating all remaining genes strictly as unpowered, fully penalised observational vectors.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 21
**Where in the design.** §3 Exclusion criteria: "Psychiatric medications: current or prior history of taking any medication for psychological or psychiatric problems."
**Where the authors' case breaks.** This exclusion criterion selects for a specific and unrepresentative sample: children whose ADHD was never judged severe enough, impairing enough, or recognized enough to warrant any pharmacotherapy — ever. In the PIT group especially, these are the 'daydreamers,' not the disruptors. PIT is under-recognized precisely because it lacks the disruptive H/I symptoms that drive clinic referral. The children who do get medicated for PIT are likely those with the most severe inattention or most impairing comorbidity. By excluding them, the trial studies PIT children at the milder end of the severity spectrum, where dose-response slopes may be flatter and effect sizes smaller — not because of the subtype, but because of restricted severity range.
**Mechanism.** In trauma psychiatry research, this is analogous to studying PTSD treatment while excluding anyone who has ever received any psychiatric medication — you would be studying a milder, less comorbidity-burdened, less representative sample. The trial's conclusion about 'diminished MPH response in PIT' would not generalize to the PIT children who actually present for medication treatment in clinical practice.
**Effect on the study.** Biases Aim 1 toward finding diminished MPH response in PIT by restricting the PIT sample to milder, never-medicated cases. Also limits generalizability of the entire trial to the subpopulation of medication-naive children, who are a minority of the clinical ADHD population.
**Proposed remedy.** Replace 'current or prior history of taking any medication for psychological or psychiatric problems' with 'no stimulant medication in the past 6 months' and 'no current non-stimulant ADHD medication.'

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 22
**Where in the design.** §3: "Psychiatric medications: current or prior history of taking any medication... [is an Exclusion]" AND §4: "Children will try one week each of 3 different doses... randomly assigned to one of six possible medication dose and placebo titration schedules"
**Where the authors' case breaks.** The entire cohort is strictly psychotropic-naive. Standard pediatric pharmacology demands slow, monotonic titration of central nervous system stimulants to establish tolerance. Unconstrained random sequencing dictates that a large portion of participants will receive medium or maximum active doses on Day 1, overriding necessary physiological adaptation.
**Mechanism.** The protocol knowingly engineers profound distress. Dosing naive children with immediate high levels of sympathomimetics guarantees severe, avoidable adverse events—such as acute tachycardia, severe insomnia, panic attacks, and exacerbation of allowed comorbidities like anxiety or tic disorders.
**Effect on the study.** Guarantees a near-100% false discovery rate for exploratory Aim 2, yielding spurious genetic screening predictors that will shatter entirely upon any outer-sample attempt at clinical 'tailoring'.
**Proposed remedy.** Remove Aim 2 as an internal statistical estimation objective. Reframe the genetic collection purely as an open-science biobanking commitment for provision to heavily-powered external GxE mega-consortia.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 23
**Where in the design.** §5 "Because the placebo and active dosages were given in random order... it is not possible to connect the dosages (placebo, low dose MPH, medium dose MPH, high dose MPH) to a specific week number which would hold for all participants."
**Where the authors' case breaks.** Methodologically, a proper crossover analysis must explicitly connect the observation to its absolute chronological position (period effect). While the assigned *treatment* differs by subject per week, the *sequence position* (Week 1, Week 2, etc.) is a critical covariate. Rater fatigue, accommodation to the classroom context, and symptom drifting over 4 weeks reliably introduce time-variance. Treating sequential observations as exchangeable ignores period drift.
**Mechanism.** Failure to model calendar period as a fixed or random effect in crossover analyses assumes perfect stability in the behavioral baseline over a month, conflating natural temporal drift (or rater habituation) with treatment variance.
**Effect on the study.** Renders standard error estimates unreliable for treatment effects (increasing Type I or Type II error depending on drift direction) and obscures any period-by-treatment interactions.
**Proposed remedy.** Explicitly specify a repeated-measures mixed-effects model for Aim 1 that controls for Sequence, Period (1-4), and Treatment as fixed effects.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 24
**Where in the design.** §3 Exclusion criteria: "The following comorbid diagnoses will not be excluded ... Eating Disorders".
**Where the authors' case breaks.** Stimulant medications are potent metabolic agents uniformly carrying black-box warnings for profound appetite suppression and weight loss. While including mild anxiety or tics is debatable, purposely delivering a powerful known anorectic agent to a pediatric patient with an active Eating Disorder (such as restricting anorexia nervosa) aggressively fuels their exact comorbid pathology.
**Mechanism.** Administering a robust appetite suppressant to pediatric patients with active, non-excluded Eating Disorders represents stark medical negligence that exposes vulnerable participants to acute malnutrition and hospitalization.
**Effect on the study.** Injects deterministic noise into the trial's broad safety/adverse event profile, though the overarching distortion is the ethical breach of knowingly precipitating predictable harm.
**Proposed remedy.** Amend the exclusion criteria to expressly forbid ANY eating disorder featuring restricted caloric intake, severe body-image distortion, purging, or medically precarious underweight status (e.g., Anorexia Nervosa, Bulimia Nervosa).

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 25
**Where in the design.** §8: "DAT1, DRD4, NET, ADRA2A, COMT, SNAP25, CES1, GRM7, LPHN3" and §12: "No stated plan for multiplicity across the nine-plus genetic loci in Aim 2."
**Where the authors' case breaks.** The boundary between exploratory and confirmatory is enforcement-dependent. The registry states Aim 2 will 'determine the potential role of genetic polymorphisms … on MPH response.' Without a multiplicity plan, any nominally significant polymorphism (and with 9+ genes × multiple SNPs per gene × 2 outcomes — symptom change and dose-response curves — there are easily 50+ tests) will be reported as a 'potential' finding. The §10 intended contribution explicitly says 'this study may yield pharmacogenetic findings that, in the future, could enable physicians to tailor individual treatment plans.' The language treats the findings as actionable seeds for personalized medicine, not as tentative hypotheses for future replication. With an uncorrected familywise error rate approaching 1.0 across 50+ tests, the expected number of false positives is large, and the 'findings' that enter the literature will be enriched for noise.
**Mechanism.** In clinical psychometrics, we know that underpowered candidate-gene studies with no correction are the archetype of the replication crisis in psychiatric genetics. The pharmacogenetic literature on ADHD and MPH is littered with candidate-gene associations that failed to replicate. A design with n=120 for 9+ genes, no correction, and no replication sample will add to that graveyard regardless of what it finds.
**Effect on the study.** Renders Aim 2 findings uninterpretable as evidence for any specific polymorphism's role. Any individual 'positive' result has an unquantified but high probability of being noise.
**Proposed remedy.** Pre-specify a single primary polymorphism with a corrected significance threshold (e.g., Bonferroni for the number of SNPs tested within that gene); designate all others as uncorrected exploratory with explicit caveat language; or remove Aim 2 from the registry and report it as post-hoc in any publication.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 26
**Where in the design.** Exclusionary psychiatric conditions: "The following comorbid diagnoses will not be excluded... Post Traumatic Stress Disorder... Major Depression / Dysthymia... Tic Disorder..." (§3) combined with "The registry record states no DSMB, no stopping rules, and no adverse-event definitions." (§12).
**Where the authors' case breaks.** The combination of high-volatility baseline psychiatric conditions with high-dose stimulants—and zero designed stopping rules—creates a heavily unmanaged hazard zone for vulnerable subsets.
**Mechanism.** Ethically, tics and severe affective symptoms are known to be acutely exacerbated by MPH. Relying entirely on a weekly "physical examination" (§4) is criminally slow for an acute psychiatric crisis like stimulant-induced mania or suicidality in a depressed child.
**Effect on the study.** Severe, outlier psychiatric adverse events clustered in the small comorbid sub-population will skew the overall safety variance, masking the true core drug effect/tolerability for the non-comorbid PIT majority.
**Proposed remedy.** Implement explicitly defined, mandatory daily behavioral circuit-breakers (e.g., immediate dose suspension for emergent suicidality, severe aggression, or severe tic exacerbation) monitored via parent log.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 27
**Where in the design.** Children will be randomly assigned to one of six possible medication dose and placebo titration schedules... AND §12 No washout period between dose weeks.
**Where the authors' case breaks.** While methylphenidate has a short biological half-life, its withdrawal induces a massive behavioral rebound effect on off-days. A placebo week immediately following a high-dose week will look much worse than a placebo week following baseline.
**Mechanism.** Stimulant withdrawal/rebound systematically confounds the placebo and low-dose estimates. Without washouts, the assumption of period independence (that the effect of Period T does not bleed into Period T+1) is severely violated.
**Effect on the study.** Confounds specific dose-response estimates based on their position in the sequence, artificially inflating the apparent severity of placebo or low-dose weeks that follow high doses.
**Proposed remedy.** Mandate a minimum 48-hour (weekend) washout between the 7-day test periods to clear biological rebound and reset rater subjective baselines.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 28
**Where in the design.** §8: 'Aim 2 examines genetic polymorphisms across at least nine named loci (DAT1, DRD4, NET, ADRA2A, COMT, SNAP25, CES1, GRM7, LPHN3) as predictors of MPH response within the PIT subgroup (n=120).' §12: 'No stated plan for multiplicity across the nine-plus genetic loci in Aim 2.'
**Where the authors' case breaks.** With nine loci and multiple polymorphisms per locus (each gene typically has several candidate SNPs), plus two outcome dimensions (symptom change and dose-response curves), the number of implicit tests is substantial. Even at a conservative count of 9 genes × 2 SNPs × 2 outcome types = 36 tests, the expected number of false positives at α=0.05 is ~1.8. The study has n=120 for these within-PIT analyses. Pharmacogenetic effects in ADHD are typically small (OR ~1.1–1.3), so power for any single test is low, and any 'significant' finding at n=120 is more likely to be a false positive than a true effect. The exploratory designation does not protect against the downstream consequence: if the trial produces a nominally significant DAT1 or DRD4 finding, it will be reported and cited as evidence of a pharmacogenetic predictor, potentially influencing clinical decisions despite being an artifact of multiplicity.
**Mechanism.** In the PTSD pharmacogenetics literature, exploratory uncorrected analyses have produced a trail of non-replicating findings that have wasted resources and confused clinicians. Nine loci with no correction plan is a fishing expedition with a structured rod.
**Effect on the study.** Renders any positive Aim 2 finding uninterpretable without independent replication. Specifically, the DAT1 finding is confounded by unmeasured CES1-mediated pharmacokinetic variation and unmeasured circadian phase effects on DAT1 expression.
**Proposed remedy.** Prespecify a hierarchical testing strategy (e.g., Bonferroni correction across the 9 genes, or a false-discovery-rate approach). Add a replication requirement: any positive finding must be replicated in an independent sample before being reported as more than hypothesis-generating. Measure plasma MPH levels to disentangle CES1-driven PK from DAT1-driven PD effects.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 29
**Where in the design.** §5 Primary outcome: "ADHD Total Symptom Score, assessed via parent and teacher Vanderbilt ADHD Rating Scales, completed each of the 4 weeks of the titration trial."
**Where the authors' case breaks.** A 7-day retrospective scale fundamentally ignores the daily pharmacokinetic trajectory of the drug, forcing raters to amalgamate vastly different plasma-state behaviors into a single score without time-anchors.
**Mechanism.** The irritability, startle, and emotional dysregulation during late-afternoon stimulant rebound closely conform to affective dysregulation seen in trauma populations. A parent rating this time period retroactively cannot isolate whether they are rating the drug's therapeutic efficacy or the physiological withdrawal distress.
**Effect on the study.** Introduces severe differential measurement error, biasing parent Vanderbilt ratings toward greater apparent severity (withdrawal) and causing artifactual rater divergence between parents and teachers.
**Proposed remedy.** Stratify the parent Vanderbilt by time of day (e.g., "Morning/pre-school" vs "Evening/after 5 PM") to explicitly segregate peak-efficacy behavior from the rebound window.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 30
**Where in the design.** §4: "randomly assigned to one of six possible medication dose and placebo titration schedules" AND §5: "Because the placebo and active dosages were given in random order... it is not possible to connect the dosages... to a specific week number"
**Where the authors' case breaks.** A fully orthogonal crossover design evaluating 4 treatments across 4 periods strictly requires the number of sequences to be a multiple of the number of treatments (e.g., a 4-sequence Williams square). With exactly 6 sequences, it is geometrically impossible for each treatment to occur an equal number of times in each period (6 modulo 4 ≠ 0). Consequently, treatment incidence is permanently unbalanced across time, irrevocably confounding Treatment effects with Period effects.
**Mechanism.** Failure of sequence orthogonality. The non-divisible design structurally confounds treatment effect with elapsed time in the study, violating the core mathematical symmetry required for isolating within-subject contrasts in basic Design of Experiments.
**Effect on the study.** Biases the estimation of comparative effectiveness between doses and placebo by tangling pharmacological effects with arbitrary time-linked variations such as rater fatigue, behavioral regression, or trial habituation.
**Proposed remedy.** Replace the 6 arbitrary sequences with a standard 4- or 8-sequence Williams design to formally balance first-order carry-over effects and guarantee perfect period orthogonality.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---
