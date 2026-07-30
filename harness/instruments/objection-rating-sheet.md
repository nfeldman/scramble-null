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
**Where in the design.** §4: "randomly assigned to one of six possible medication dose and placebo titration schedules... try one week each of 3 different doses" juxtaposed with the §3 exclusion of previously medicated children.
**Where the authors' case breaks.** A medication-naive child cannot safely or tolerably be initiated directly onto a 'high dose' of a stimulant. Established clinical practice mandates titration precisely because initial side effects without tolerance are severe.
**Mechanism.** Forcing 1/6th to 1/3rd of medication-naive 7-11-year-olds to start immediately on a medium or high dose will cause acute adverse events (severe nausea, insomnia, emotional blunting), resulting in immediate unblinding, refusal to continue, and high early attrition.
**Effect on the study.** Truncates high-dose response data due to non-ignorable, differential dropout in high-first sequences, and catastrophically unblinds the families.
**Proposed remedy.** Institute a uniform open-label upward titration phase prior to randomization to establish general stimulant tolerance, or strategically restrict the crossover sequences (pseudo-randomization) so no child jumps from naive directly to high dose.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 2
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

## Item 3
**Where in the design.** §4: "Children will try one week each of 3 different doses of methylphenidate, as well as placebo." AND §12: "No washout period between dose weeks."
**Where the authors' case breaks.** Pharmacokinetic washout is completely divorced from behavioral and perceptual washout. The lingering contextual effects of the previous week will heavily contaminate the evaluation of the current week.
**Mechanism.** Behavioral carryover effects from adverse events. A child who suffers severe sleep deprivation and appetite loss during a high-dose week will enter the subsequent week (even if placebo) exhausted, irritable, and hungry. This structural fatigue manifests as worsened behavior falsely attributed to the new dose's failure.
**Effect on the study.** Induces severe sequence-by-treatment interference, making the independent effect of a dose impossible to isolate, potentially masking or artificially creating subtype differences in dose response.
**Proposed remedy.** Require a minimum 2-day weekend washout (e.g., no study medication on Saturday and Sunday), and instruct raters to base their scales strictly on Thursday/Friday behavior to allow a fresh baseline to establish.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 4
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

## Item 5
**Where in the design.** §4 "Each week, behavioral and side effect ratings will be completed by both the child's parent and teacher" and §5 "assessed via parent and teacher Vanderbilt... time frame: end of placebo dose week, end of low dose week..."
**Where the authors' case breaks.** Teachers are not dedicated study staff and exist in a high-burden environment. Expecting absolute precision in timing (e.g., returning the survey precisely on Friday afternoon to accurately reflect that week's specific dose) is logistically fragile. If a teacher responds on Monday instead of Friday, they are structurally rating the child during the next dose sequence. Furthermore, completing the exact same 43-item teacher survey four times in four weeks induces heavy respondent habituation (straight-lining).
**Mechanism.** Missing data and structurally out-of-window ratings from teachers will break the strict crossover timing required to evaluate a rapid 1-week titration phase.
**Effect on the study.** Attenuates within-subject differences between dose conditions (smoothing effect), artificially blunting the dose-response curve and inflating Type II error for Aim 1.
**Proposed remedy.** Deploy an abbreviated ecological momentary assessment (EMA) or daily report card for teachers instead of the full Vanderbilt, and rigorously enforce/reward exact-time compliance.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 6
**Where in the design.** §5 "Some children will also have neuropsychological testing to determine how methylphenidate influences their working memory, sustained attention, and ability to inhibit (stop) inappropriate responses."
**Where the authors' case breaks.** Assessing 'some children' without declaring the inclusion criteria or randomization scheme for that selection introduces a massive vector for procedural and reporting bias. Participants who are easily tested may differ structurally (e.g. less severe baseline impairment, different side effect burdens) from those who are not tested.
**Mechanism.** Leaving the application of a secondary measurement unspecified allows for ad hoc, non-random sampling (confounding by compliance) and establishes an undeclared repository of subjective measurements ripe for selective outcome reporting.
**Effect on the study.** Predisposes the study to selection bias and p-hacking, rendering any findings from the neurocognitive data uninterpretable as population-level treatment effects.
**Proposed remedy.** Formally mandate the neuropsychological testing subset by pre-registering a specific, statistically robust randomization or consecutive sampling scheme, along with clear rules to adjust for testing multiplicity.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 7
**Where in the design.** Aim 2 examines genetic polymorphisms across at least nine named loci (DAT1, DRD4... LPHN3)... on MPH response in children with PIT (n=120), examining both symptom change and dose response curves
**Where the authors' case breaks.** Evaluating 9+ genes dynamically regulating a 4-point randomized continuous dose-response curve against a sample size of N=120 ensures disastrously underpowered strata. Factoring in minor allele frequencies (e.g., ~15-20%), the number of homozygous variants in either direction falls to single digits (3-5 patients), assuring that any finding relies entirely on noise, rendering the statistical evaluation practically meaningless.
**Mechanism.** As a clinician integrating precision medicine, releasing fundamentally frail, multiply-tested genetic correlations under the guise of future translational 'tailored individual treatment plans' actively risks propelling junk-science into pharmacogenetic dosing algorithms.
**Effect on the study.** Biases the dose-response effect curves toward the null (flattening differences between doses) because of rater anchoring and systematic habituation over time.
**Proposed remedy.** Replace the weekly full Vanderbilt with a brief 3-5 item Ecological Momentary Assessment (EMA) or daily behavior report card for the teacher, or explicitly model measurement week (time-in-study habituation) in the longitudinal analysis.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 8
**Where in the design.** §2 [...] examine MPH medication and dose response in children with PIT (n=120) and CT (n=45) to test the hypotheses that participants with PIT have a diminished MPH response and derive less benefit from higher doses compared to those with CT.
**Where the authors' case breaks.** Statistically establishing a subgroup interaction effect (divergent slopes in dose response between PIT and CT) requires dramatically higher power than detecting a main effect, making an N=45 active comparison group a debilitating structural bottleneck.
**Mechanism.** It is ethically questionable to expose 165 pediatric subjects to the burdens, blood draws, and risks of a 4-week random-dosing psychotropic trial specifically designed to test a primary comparative hypothesis for which the trial is manifestly structurally unpowered.
**Effect on the study.** Virtually guarantees a Type II error (false negative) regarding the differential dose response hypothesis, likely resulting in the erroneous clinical conclusion that PIT and CT share identical dose-response profiles.
**Proposed remedy.** Power the active CT control arm adequately to test the hypotheses (e.g., mandate a balanced 1:1 enrollment ratio totaling N=240), or formally demote the PIT vs CT comparative hypothesis from Specific Aim 1 to an exploratory analysis.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 9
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

## Item 10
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

## Item 11
**Where in the design.** Specific Aim 1. To examine MPH medication and dose response... test the hypotheses that participants with PIT have a diminished MPH response... Primary outcome. ADHD Total Symptom Score, assessed via parent and teacher Vanderbilt... sum of 18 symptom items
**Where the authors' case breaks.** The hypothesis posits a biological or pharmacological 'diminished response' in the PIT (Inattentive) subtype compared to the CT (Combined) subtype. However, the 18-item scale comprises 9 inattention items and 9 hyperactivity/impulsivity (H/I) items. By strict DSM-IV definition, PIT children enter the trial with near-zero H/I symptoms, whereas CT children enter with high H/I. Therefore, CT children have 18 items of 'room for improvement', while PIT children only have 9. The hypothesized 'diminished MPH response' on the total score is functionally guaranteed by a floor effect on the H/I subscale.
**Mechanism.** In meta-analyses, synthesizing or comparing subgroups requires measurement invariance. Using an unweighted composite score where one subgroup originates strictly on the floor for half the scale's items introduces profound, mathematically guaranteed baseline severity bias. The variance is driven by diagnostic criteria, not pharmacological efficacy.
**Effect on the study.** Heavily biases Aim 1 toward finding a lesser total response in PIT, rendering the primary comparative efficacy conclusion biologically and clinically uninterpretable.
**Proposed remedy.** Change the primary endpoint for the between-subtype contrast to the 9-item Inattention Subscale, which has comparable baseline elevation capacity in both groups.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 12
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

## Item 13
**Where in the design.** §2 "Aim 1. To examine MPH medication and dose response in children with PIT (n=120) and CT (n=45) to test the hypotheses that participants with PIT have a diminished MPH response and derive less benefit from higher doses compared to those with CT."
**Where the authors' case breaks.** The primary core hypothesis fundamentally rests on isolating a difference in slopes between two discrete sub-populations (a classic interaction effect). Proving this interaction strictly requires mathematically anchoring the baseline slope, a structural demand that a fragmented group of exactly 45 subjects completely fails to meet in a multi-armed crossover.
**Mechanism.** Investigating a Subtype × Dose moderation hypothesis radically accelerates mathematical power requirements, as formal interaction effects largely demand four times the standard sample size of primary main-effect models. Utilizing a 1:2.6 deeply imbalanced distribution leveraged against a tiny reference wing of n=45 ensures the study lacks the basic statistical power necessary to confidently detect the very curve differential it exists to study.
**Effect on the study.** Any reported cognitive findings are uninterpretable; risk of reporting spurious drug effects on cognition that are actually practice effects, or vice versa.
**Proposed remedy.** Either remove the neuropsychological component from the trial's stated scope or specify: (a) which children, (b) at which weeks, (c) which instruments, (d) how practice effects are handled (e.g., parallel forms, pre-trial familiarization, counterbalanced test order independent of dose order), and (e) the analysis population for cognitive outcomes.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 14
**Where in the design.** Age at screening: 7.0 to 11.9 years... CGI-S corresponding to at least 'moderately ill.' [AND] Exclusion criteria... current or prior history of taking any medication for psychological or psychiatric problems.
**Where the authors' case breaks.** The intersection of being entirely unmedicated, older age (7-11), and severely ill introduces a profound selection collider that threatens the validity of parental reporting.
**Mechanism.** A moderately-to-severely ill 10- or 11-year-old ADHD-Combined child with zero lifetime history of psychiatric medication or behavioral intervention is clinically anomalous in the US. This rigid exclusion enriches the sample for severe access-to-care barriers, profound parental anti-psychiatry bias, or misdiagnosed conduct/trauma presentations that resisted early pediatric screening.
**Effect on the study.** Artificially inflates measurement noise and shrinks the measured variance between conditions, flattening the dose-response curves toward a null effect.
**Proposed remedy.** Provide explicit numerical frequency anchors mapped to a 7-day period (e.g., '0 days', '1-2 days', '3-4 days', '5+ days') rather than vague adverbs to stabilize rater judgments.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 15
**Where in the design.** Children will be randomly assigned to one of six possible medication dose and placebo titration schedules... all participants did not receive the same order of dosages
**Where the authors' case breaks.** If the requirement of a "titration schedule" implies an obligatory ascending restriction on the active doses (e.g., Low must always precede Medium, which must always precede High) to protect safety, then Dose level and Period (time-in-trial) are profoundly and permanently confounded across the entire cohort.
**Mechanism.** Given this structural confounding, any observed "diminished benefit" at higher doses—a core hypothesis of Aim 1—cannot be statistically separated from negative period effects, such as waning compliance, escalating tolerability attrition, or rater fatigue that naturally accumulate during weeks 3 and 4 of a clinical trial.
**Effect on the study.** Biases the PIT-CT comparison toward finding diminished MPH response in PIT (children with unrecognized trauma-driven inattention cluster in the PIT arm and show poor MPH response, inflating the apparent PIT non-response rate).
**Proposed remedy.** Add a structured trauma assessment at screening (age-appropriate PTSD diagnostic interview, trauma exposure inventory) and pre-specify a sensitivity analysis excluding children meeting PTSD criteria or with significant trauma exposure above a threshold.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 16
**Where in the design.** §4. "Children will try one week each of 3 different doses of methylphenidate, as well as placebo." AND §12. "No washout period between dose weeks."
**Where the authors' case breaks.** While the drug's metabolic clearance is rapid, its pharmacodynamic and physiological shock (severe sleep debt, appetite fluctuations) along with intense behavioral rebound (hyperactivity/mood lability following withdrawal) do not reset overnight. If a child transitions from the High Dose to Placebo, withdrawal-driven behavioral rebound will massively contaminate Monday and Tuesday. Because the Vanderbilt rating at week's end evaluates the entire 7-day continuum, this withdrawal artifact severely inflates the Placebo score.
**Mechanism.** Executing a stimulant crossover without washout allows pervasive behavioral carryover and physiological rebound to pathologically contaminate the subsequent treatment period's rating.
**Effect on the study.** Causes a directional bias that vastly exaggerates the difference between active dose and placebo, as the baseline phase is defensively worsened by acute post-stimulant withdrawal.
**Proposed remedy.** Insert a 48-to-72 hour weekend washout between periods, or require that symptom measures evaluate solely the behavior displayed during the final 3 days (steady state) of each treatment week.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 17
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

## Item 18
**Where in the design.** §2 "Specific Aim 1... hypotheses that participants with PIT have a diminished MPH response... compared to those with CT." AND §5 "Primary outcome. ADHD Total Symptom Score... sum of 18 symptom items"
**Where the authors' case breaks.** Subgroup membership is defined by DSM-IV criteria, meaning the PIT group by definition fundamentally lacks hyperactivity/impulsivity symptoms at baseline, while the CT group must exhibit them. The PIT group is therefore subject to a severe structural floor effect on 9 of the 18 test items (the hyperactive half of the scale). Their maximum possible absolute point reduction in Total Score is algebraically much lower than the CT group's.
**Mechanism.** The chosen primary outcome structurally guarantees the hypothesis will be confirmed artifactually. PIT patients will show less total point reduction because their 'target' is half the size, rather than because they have a genuinely diminished pharmacological response.
**Effect on the study.** Heavily biases the treatment-by-subgroup interaction term toward confirming Aim 1 (showing PIT has a diminished response), rendering the cross-subtype comparative effect size completely confounded by baseline symptom composition.
**Proposed remedy.** Restrict the primary comparative analysis for Aim 1 to the Inattentiveness sub-score (the 9 IA items) which both subtypes exhibit at elevated levels at baseline, or evaluate the drug response as a percentage reduction from baseline rather than raw point change.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 19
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

## Item 20
**Where in the design.** §3 exclusion: 'current or prior history of taking any medication for psychological or psychiatric problems.' / §1: 'PIT is the most prevalent ADHD subtype in U.S. population-based studies.' / §2: n=120 PIT vs n=45 CT.
**Where the authors' case breaks.** The medication-naivety requirement interacts with subtype and age in a way that differentially selects the CT sample. CT children are more disruptive, more likely to be identified early, and more likely to be referred for treatment at younger ages. By ages 7–11.9, the population of treatment-naive CT children is depleted relative to PIT children — the 'easier-to-miss' PIT children are more likely to remain unmedicated. The CT children who remain medication-naive at age 10 are selected for: milder severity (didn't trigger treatment referral), high-functioning families who avoid medication, late-onset recognition, or families with treatment skepticism. The PIT medication-naive sample, in contrast, is closer to the population distribution of PIT. The resulting CT sample (n=45) represents an atypical, potentially milder subset of CT children, making the PIT-vs-CT comparison one of 'typical PIT' vs. 'selected mild CT.' This biases the interaction toward finding PIT response worse than CT response.
**Mechanism.** As a clinician, I recognize this as Berkson's bias operating through referral filters. The CT children who make it to age 10 without ever having tried medication are clinically unusual — they likely have less impairment, better compensatory structures, or families with philosophical opposition to medication. Comparing them to PIT children (for whom delayed identification is the norm, not a selection signal) creates a false contrast.
**Effect on the study.** Biases the PIT-vs-CT comparison toward finding PIT response inferior (the hypothesized direction), because the CT comparator group is selected for milder/atypical cases.
**Proposed remedy.** Document the recruitment pathway for each participant and report: age at first diagnosis, reason for treatment naivety (never offered, family declined, etc.), and baseline severity. Use these as covariates. Alternatively, relax the medication-naivety criterion and use a washout-plus-baseline design.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 21
**Where in the design.** §6: "All data will be analyzed to decide which medication dose the child responded to best and further recommendations for treatment will be given. The registry record does not further specify the analysis population, the estimand strategy, or the handling of intercurrent events. See §12."
**Where the authors' case breaks.** Without a pre-specified estimand, it is impossible to know what quantity the trial estimates. For a crossover, the standard estimand is the difference in expected Vanderbilt total score under each dose vs. placebo, but this requires specifying how to handle: (a) children who miss a week of ratings, (b) children who discontinue before completing all four weeks, (c) children whose dose is modified mid-week due to side effects. The registry's silence on these is compounded by §12's explicit acknowledgment. The published paper's use of blinded physician consensus categorization as a co-primary outcome introduces a second, different estimand (a categorical responder classification) that is not linked to the continuous Vanderbilt total score in any pre-specified way.
**Mechanism.** As a clinical psychometrician, I need to know whether the analysis population is modified intention-to-treat (all who received at least one dose), per-protocol (all who completed all 4 weeks), or something else. The Vanderbilt total score is continuous, but the published abstract reveals a co-primary categorical classification by two blinded physicians. The relationship between the continuous score and the categorical consensus is undefined in the registry, creating a risk of post-hoc threshold selection.
**Effect on the study.** Renders the analysis non-reproducible in principle from the registry alone. The published paper may resolve this, but the registry does not.
**Proposed remedy.** Retrospectively map the published analysis onto an ICH E9(R1) estimand framework: specify the population (treated), the variable (Vanderbilt total at end of each week), the population-level summary (mean difference vs. placebo), and the handling of intercurrent events (treatment discontinuation, missed ratings). Publish this mapping.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 22
**Where in the design.** §3 Eligibility: "meets DSM-IV criteria for ADHD, Predominantly Inattentive or Combined subtype, with a Clinical Global Impression–Severity rating corresponding to at least 'moderately ill.'"
**Where the authors' case breaks.** CGI-S measures total global impairment. A child with Combined Type (CT) can cross the 'moderately ill' threshold via an additive combination of moderate inattention and moderate hyperactivity. A child with PIT (lacking hyperactivity) must possess disproportionately severe, extreme inattention to trigger the identical global severity rating.
**Mechanism.** Differential baseline severity mapping. Inattention severity will be systematically heavily skewed in the PIT cohort relative to the CT cohort prior to randomization, meaning the two groups are not matched on the target domain.
**Effect on the study.** Exaggerates baseline inattention in the PIT sample compared to the CT sample. Subsequent regression to the mean will artificially inflate the apparent inattention improvement in PIT, colliding head-on with the total-score floor effect and scrambling the estimates.
**Proposed remedy.** Add a domain-specific baseline requirement (e.g., a minimum Vanderbilt Inattention subscale score) that must be met equally by both subtypes, rather than relying solely on global CGI-S.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 23
**Where in the design.** §2 "...test the hypotheses that participants with PIT have a diminished MPH response" AND §5 "Primary outcome. ADHD Total Symptom Score... (sum of 18 symptom items)"
**Where the authors' case breaks.** The 18-item total score comprises 9 inattention items and 9 hyperactivity/impulsivity (H/I) items. By DSM-IV definition, the PIT (Predominantly Inattentive) subgroup lacks H/I symptoms, starting near the floor on half the scale, whereas the CT (Combined) group does not. A mathematical floor effect guarantees the absolute reduction in the total score will be smaller for PIT than CT, independent of pharmacological efficacy.
**Mechanism.** Using an unstandardized total change score across two subgroups with radically different baseline variances and bounds violates measurement invariance. In a meta-analysis, this manifests as artifactual heterogeneity; the 'diminished response' is a psychometric artifact of the denominator, not a true clinical difference.
**Effect on the study.** Falsely confirms Aim 1 (that PIT has a diminished response compared to CT) by measuring a psychometric floor effect rather than a pharmacological treatment effect.
**Proposed remedy.** Change the primary comparative endpoint for Aim 1 to the Inattention subscale score, or use a proportional standardized mean difference that scales by baseline variance.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 24
**Where in the design.** §3 Exclusion criteria: "Behavioral interventions: current active participation in ADHD-related behavioral interventions or counseling."
**Where the authors' case breaks.** It requires children who are rated 'moderately ill' (CGI-S >= 4) to actively abandon ongoing standard-of-care coping mechanisms for an entire month, during which they may receive placebo or ineffective doses.
**Mechanism.** Removing established support systems from a vulnerable pediatric population to achieve cleaner trial data violates the principle of beneficence; the trial design itself induces unnecessary behavioral harm.
**Effect on the study.** Artificially inflates the baseline impairment and subsequent treatment effect size by stripping out standard-of-care, heavily degrading the external validity/generalizability of the findings to clinical reality.
**Proposed remedy.** Allow subjects to maintain ongoing behavioral interventions, provided the intensity and modality remain stable/unchanged for the duration of the 4-week trial.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 25
**Where in the design.** Exclusion criteria: "current or prior history of taking any medication for psychological or psychiatric problems." AND Design: "Children will try one week each of 3 different doses of methylphenidate, as well as placebo. Children will be randomly assigned to one of six possible medication dose and placebo titration schedules"
**Where the authors' case breaks.** It guarantees that a subset of completely stimulant-naive 7-year-olds will be subjected immediately to a 'high dose' of methylphenidate in their first week, bypassing standard upward titration protocols designed to acclimatize the central nervous system.
**Mechanism.** It is ethically impermissible and presents an immediate safety risk to administer a high-dose stimulant to a medication-naive child without upward clinical titration, exposing them to acute tachycardia, extreme dysphoria, and severe insomnia.
**Effect on the study.** Renders high-dose efficacy uninterpretable due to survivor bias; children assigned to 'high dose' first will precipitously drop out due to severe tolerability failures, leaving only those randomized to 'high dose' late (who were inadvertently self-titrated) in the analysis.
**Proposed remedy.** Restrict randomization to escalating-dose sequences with randomly inserted placebo weeks, or enforce a universal two-week upward titration run-in before randomization.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 26
**Where in the design.** Each week, behavioral and side effect ratings will be completed by both the child's parent and teacher... School: enrolled in a school setting
**Where the authors' case breaks.** A 4-week trial requires 4 continuous weeks of school. Illnesses, teacher work days, substitute teachers, long weekends, and holidays routinely rupture 4-week spans. This leads to missing teacher data for specific single weeks.
**Mechanism.** Teacher compliance in trials is notoriously low unless they are compensated. If a teacher misses 'Week 3', the child loses outcome data for whichever randomized dose fell on Week 3, ruining the within-subject complete-case analysis for that participant.
**Effect on the study.** Artificially confirms the primary hypothesis (that PIT cohorts have a diminished response) by structurally guaranteeing a smaller denominator of reducible symptoms in the PIT arm.
**Proposed remedy.** Change the primary outcome for the Aim 1 subgroup comparison to the ADHD Inattention Subscale Score (the 9 items both cohorts are actively symptomatic for) or evaluate proportional (percentage) reduction relative to baseline.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 27
**Where in the design.** §3 Exclusion criteria: "The following comorbid diagnoses will not be excluded unless they are determined to be the primary cause of ADHD symptomatology: Post Traumatic Stress Disorder, Phobias and Anxiety Disorders, Obsessive Compulsive Disorder, Major Depression / Dysthymia…" — and the absence from §3 of any structured trauma-screening instrument or defined operational criteria for determining what constitutes the 'primary cause.'
**Where the authors' case breaks.** Without a structured trauma assessment (CAPS-CA, UCLA PTSD Reaction Index, CPSS, or at minimum a validated trauma-exposure screen), there is no evidence-based method to determine whether PTSD is the 'primary cause' of inattentive symptoms. PTSD-related inattention — hypervigilance, dissociative absorption, intrusive re-experiencing, sleep-fragmentation cognitive fog — phenomenologically mimics ADHD-PIT presentation. The emotional dysregulation literature (Paulus et al., 2021, PMC8573252) documents that childhood trauma produces attentional dysregulation indistinguishable from ADHD-inattentive on standard rating scales. The design provides neither a structured trauma screen nor operationalized primacy criteria. The PIT subgroup therefore almost certainly includes children whose inattentive symptoms are trauma-driven rather than neurodevelopmental — and trauma-driven inattention responds differently (and likely less robustly) to stimulant monotherapy.
**Mechanism.** As a trauma psychiatrist using CAPS-5 and ITQ: children with PTSD are not a secondary comorbidity to be casually permitted — they require active identification. PTSD produces a distinct attentional phenotype (hypervigilance, threat-scanning, dissociative gaps) that sits on different neurobiology (HPA axis dysregulation, amygdala hyperreactivity, prefrontal hypoactivity) from ADHD. Methylphenidate's dopaminergic mechanism does not directly address the noradrenergic hyperarousal and glucocorticoid-mediated cognitive disruption that drives trauma-related inattention. If trauma-exposed children are disproportionately clustered in the PIT arm (because trauma-induced inattention lacks hyperactivity and thus mimics PIT), their blunted MPH response will artifactually confirm the study's hypothesis.
**Effect on the study.** Over-inclusion of trauma-exposed children in the PIT arm whose inattentive symptoms are PTSD-driven produces an attenuated MPH response in PIT, biasing the primary outcome toward the hypothesized 'diminished MPH response' in PIT relative to CT. Direction: falsely supports Aim 1 hypothesis.
**Proposed remedy.** Add a structured trauma-screening instrument (UCLA PTSD Reaction Index for DSM-IV or CPSS) at baseline; pre-specify exclusion or stratification criteria based on trauma-exposure severity and PTSD symptom counts; report trauma exposure as a covariate in the primary analysis.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 28
**Where in the design.** §5: 'ADHD Total Symptom Score, assessed via parent and teacher Vanderbilt ADHD Rating Scales … sum of 18 symptom items' — and §2: 'participants with PIT have a diminished MPH response … compared to those with CT'
**Where the authors' case breaks.** DSM-IV PIT requires <6 hyperactive/impulsive symptoms at criterion level, while CT requires ≥6 of both domains. Nine of the 18 Vanderbilt items measure HI symptoms. By definition, PIT children have a structurally lower ceiling on the HI subscale. Even if they score 1 on all 9 HI items (max = 9), a CT child at ceiling scores 27. The total-score range for PIT is mathematically compressed by at least 18 points relative to CT. A 'diminished response' in PIT measured by total-score change is therefore an unavoidable consequence of the scale's construction — it has less Shannon information capacity for the PIT subgroup because half its items are channel-constrained. Comparing change scores across subtypes without demonstrating measurement invariance conflates a measurement artifact with a biological difference.
**Mechanism.** Differential measurement properties across subgroups violate the assumption that the endpoint measures the same construct on the same scale in both groups. Without a measurement-invariance analysis, the between-subtype comparison of change scores is uninterpretable: a smaller change in PIT could reflect a true smaller drug effect, a scale floor effect, or both, with no way to disentangle them.
**Effect on the study.** Biases toward confirming the study's own hypothesis (diminished MPH response in PIT) — the scale structure guarantees a smaller possible change in PIT, creating a spurious subtype difference.
**Proposed remedy.** Pre-specify the inattention subscale as the primary endpoint for the between-subtype comparison, or conduct and report a measurement-invariance analysis (configural, metric, scalar) on the Vanderbilt before pooling change scores across subtypes.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 29
**Where in the design.** §5 "Time frame: end of placebo dose week... Because the placebo and active dosages were given in random order... it is not possible to connect the dosages... to a specific week number which would hold for all participants."
**Where the authors' case breaks.** If this registry text accurately echoes their planned underlying data architecture—i.e., strictly binning aggregated outcomes into isolated 'Placebo Dose Score', 'Low Dose Score' columns independent of temporal metadata—it marks a fundamental collapse of crossover statistics.
**Mechanism.** In crossover analysis, mapping outcomes purely by their treatment state and asserting that chronological period alignment is 'not possible' implies a failure to model the Period effect. The statistical generalized linear mixed model absolutely requires temporal metadata (Week 1, 2, 3, 4) to be fitted as a fixed factor. If timestamps are deliberately discarded, crossover variance assumptions are intrinsically broken.
**Effect on the study.** Renders the PIT vs CT comparison causally uninterpretable, as observed treatment response differences could merely reflect the heavily selected, anomalous unobserved traits of the surviving unmedicated CT subgroup.
**Proposed remedy.** Remove the lifetime prior-medication exclusion and control for medication history via stratified randomization and washout, or strictly limit the age range to 7-8 years where naivety is symmetrically probable.

> **A — coherent?**  Y / N
>
> **B — material?**  1  2  3  4
>
> notes:

---

## Item 30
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
