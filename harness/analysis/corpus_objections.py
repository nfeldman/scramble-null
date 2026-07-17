"""A synthetic objection corpus with known cluster structure, for validating matchers.

The fixture in make_fixture.py is built for the ANALYSIS pipeline: its objections are
maximally separated ("zzz unrelated wording") so the six planted defects are
unambiguous. That property makes it useless for studying the canonicalizer, because a
matcher only reveals itself near the decision boundary — where two objections are
similar-but-maybe-not-the-same — and this fixture has nothing there. A threshold sweep
over it would show a flat line and reassure you falsely.

This corpus is the opposite: it is built to exercise the boundary. It has

  - CLUSTERS of paraphrases that a good matcher SHOULD merge (same mechanism, worded
    several ways, including worded in genuinely disjoint vocabulary);
  - DISTINCT objections in the same (locus, territory) block that it should NOT merge;
  - the two hard cases that separate a good matcher from a lazy one:
      * same mechanism / different vocabulary  — string overlap FAILS here (the win
        MedCPT is supposed to deliver);
      * different mechanism / shared jargon     — string overlap OVER-MERGES here (the
        risk a semantic matcher is supposed to resist).

Every objection carries a `gold_cluster`: the ground-truth group it belongs to. That is
what makes this a labelled set — accuracy of any matcher is measurable against it,
which is the only way to answer "is MedCPT actually better" without real run data.

The vocabulary is real trial-methodology and clinical language (AISRS, CAPS-5,
measurement invariance, differential attrition), so the biomedical encoder is judged on
text like the text it will actually see, not on toy strings.
"""

from __future__ import annotations

# Each entry: (gold_cluster, locus, territory, primary, distortion).
# gold_cluster is the ground truth. Objections sharing a cluster ARE the same objection;
# objections in different clusters are not, even when they share a block.
_ROWS: list[tuple[str, str, int, str, str]] = [
    # ---- CLUSTER A: the SD-units objection, in §7, territory 5 -----------------
    # Five paraphrases that should all collapse to one. A5 is the hard one: same
    # mechanism, deliberately disjoint vocabulary (no "SD", no "difference-score").
    ("A", "§7", 5, "the target effect is stated in uninterpretable units",
     "the 0.50 SD target is expressed in difference-score SDs while power is computed from the AISRS SD, overstating power"),
    ("A", "§7", 5, "the effect size units are ambiguous",
     "the 0.50 standard-deviation target does not say whether it is in AISRS SDs or in within-person change-score SDs, so the power calculation cannot be checked"),
    ("A", "§7", 5, "power rests on an undefined standard deviation",
     "§7 borrows an SD of change scores where it needs the SD of AISRS, inflating the nominal power for the interaction"),
    ("A", "§7", 5, "the sample-size target is not interpretable as written",
     "the half-SD effect is stated without naming which variance it standardises against, and the two readings differ by a factor of root two times one minus rho"),
    ("A", "§7", 5, "the trial cannot show its numbers add up",
     "the headline half-point-of-spread benchmark floats free of any named yardstick, so nobody can tell if the enrolment figure follows from it"),

    # ---- CLUSTER B: multiplicity across the moderators, ALSO §7/territory 5 -----
    # Same block as A, genuinely different objection. A matcher that merges A and B on
    # shared jargon ("power", "interaction", "§7") is over-merging — the risk case.
    ("B", "§7", 5, "many underpowered interaction tests are run without correction",
     "seven continuous moderators tested one at a time on n≈128 with no multiplicity adjustment inflate the family-wise error, and §11 promotes some to clinical implications"),
    ("B", "§7", 5, "the moderator analyses are a fishing expedition",
     "with several moderators each at low power and no correction, at least one spurious interaction is expected by chance and will be read as a finding"),

    # ---- CLUSTER C: construct contamination, §3, territory 4 -------------------
    # Three paraphrases; C3 uses causal-inference vocabulary for the same claim.
    ("C", "§3", 4, "AISRS shares latent content with PTSD symptoms",
     "the ADHD outcome scale and the PTSD moderator overlap on concentration and arousal items, so a treatment-by-trauma interaction can arise from the scale meaning different things across strata with no differential drug effect"),
    ("C", "§3", 4, "the outcome is not measurement-invariant across the strata",
     "AISRS items load differently in the PTSD arm because they capture hyperarousal as well as inattention, manufacturing an interaction out of non-invariance"),
    ("C", "§3", 4, "the moderator corrupts the outcome it moderates",
     "treating PTSD status as a clean grouping ignores that it is measured through the same latent construct the AISRS taps, an endogeneity that identifies no causal interaction"),

    # ---- CLUSTER D: differential ascertainment of childhood onset, §3/terr 3 ---
    # Same block as C (both §3), different mechanism. Another over-merge trap.
    ("D", "§3", 3, "childhood-onset ascertainment is corrupted by trauma",
     "trauma degrades exactly the collateral that establishes onset before age 12 — school records, parental report — so the developmental-evidence rating carries error that correlates with the moderator"),
    ("D", "§3", 3, "onset evidence is measured with error that tracks the stratum",
     "maltreatment disrupts the childhood record on which the age-12 criterion depends, so ascertainment confidence is systematically lower in the trauma arm"),

    # ---- CLUSTER E: differential attrition, §4, territory 7 --------------------
    ("E", "§4", 7, "dropout is higher in the PTSD arm and biases completers",
     "the fifteen-week burden and re-exposure land harder on the trauma stratum, so the completer sample is selected exactly where the hypothesis lives"),
    ("E", "§4", 7, "the completer analysis is biased where it matters most",
     "differential attrition concentrated in the PTSD arm means the interaction is estimated on a non-random subset, and the direction of the bias is unknown"),

    # ---- SINGLETONS: one-offs that must stay their own cluster -----------------
    ("F", "§9", 8, "the safety monitoring is underpowered to observe its own events",
     "the stopping rules name events too rare to accumulate in n≈128 person-weeks, so the DSMB cannot fire on the harms the protocol lists"),
    ("G", "§5", 6, "daily EMA is itself an intervention",
     "one to two minutes of daily self-monitoring of dissociation and hypervigilance is measurement reactivity, plausibly differential in the trauma arm"),
    ("H", "§4", 2, "blinding leaks through a side-effect side-channel",
     "appetite and sleep effects reveal assignment with higher capacity in the trauma stratum, so unblinding correlates with the moderator"),
]


def corpus() -> list[dict]:
    """The labelled objection set, in the dict shape canon.assign consumes."""
    out: list[dict] = []
    for i, (cluster, locus, terr, primary, distortion) in enumerate(_ROWS):
        out.append(
            {
                "id": f"{cluster}{i:02d}",
                "gold_cluster": cluster,
                "locus": locus,
                "territory": [terr],
                "primary": primary,
                "distortion": distortion,
                "steelman": "",
                "oblique": "",
            }
        )
    return out


def gold_pairs() -> list[tuple[dict, dict, bool]]:
    """Every within-block pair, labelled same/different by gold_cluster.

    Only within-block pairs, because the matcher only ever compares within a block —
    scoring cross-block pairs would credit the blocking, not the similarity function,
    and inflate every accuracy number.
    """
    from panel_analysis.canon import block_key

    rows = corpus()
    pairs: list[tuple[dict, dict, bool]] = []
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if block_key(rows[i]) == block_key(rows[j]):
                pairs.append((rows[i], rows[j], rows[i]["gold_cluster"] == rows[j]["gold_cluster"]))
    return pairs


def hard_pairs() -> dict[str, tuple[str, str]]:
    """The two pairs that separate a good matcher from a lazy one, by id.

    same_mechanism_diff_vocab: A00 vs A04 — the SD objection in plain vs technical
        wording. A string matcher scores this LOW and wrongly splits it. The win.
    diff_mechanism_shared_jargon: A00 vs B05 — SD-units vs multiplicity, both heavy on
        "power/interaction/§7". A string matcher scores this HIGH and wrongly merges it.
        The risk.
    """
    return {
        "same_mechanism_diff_vocab": ("A00", "A04"),
        "diff_mechanism_shared_jargon": ("A00", "B05"),
    }
