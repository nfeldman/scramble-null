"""The authority gate, as code.

The panel document states the gate in prose: only Demonstrated objections may be
called Blocking; Repairable requires at least Grounded; Asserted and Speculative can
never block; Showable-with-named-repairs or above is unreachable unless the
precedence probe returned open-and-identifiable.

Every one of those is a pure function of the ledger, and prose rules decay under load
— specification failures are the largest documented category of multi-agent failure.
So the gate lives here, where it is a total function with tests, and the adjudicator
model is checked against it rather than trusted to remember it.

The split is deliberate and narrow. This module does not decide anything it cannot
derive: it computes the *admissible set* and the model picks within it. Whether a
Demonstrated objection is Blocking or merely Repairable is a judgment about whether
the fix is bounded, and that judgment is not encoded here. Whether an Asserted
objection may block is not a judgment at all, and that is.
"""

from __future__ import annotations

from enum import Enum


class Confidence(str, Enum):
    DEMONSTRATED = "Demonstrated"
    GROUNDED = "Grounded"
    ASSERTED = "Asserted"
    SPECULATIVE = "Speculative"


class NullVerdict(str, Enum):
    DEFEATED = "DEFEATED"
    SURVIVES = "SURVIVES"
    UNDERDETERMINED = "UNDERDETERMINED"


class Disposition(str, Enum):
    BLOCKING = "BLOCKING"
    REPAIRABLE = "REPAIRABLE-PREREGISTRATION"
    MONITORABLE = "MONITORABLE"
    OPEN_QUESTION = "OPEN-QUESTION"
    FALSE_POSITIVE = "FALSE-POSITIVE"


class Precedence(str, Enum):
    OPEN_AND_IDENTIFIABLE = "OPEN-AND-IDENTIFIABLE"
    OPEN_BUT_CONTESTED = "OPEN-BUT-CONTESTED-IDENTIFIABILITY"
    LIKELY_SETTLED = "LIKELY-SETTLED"
    LIKELY_UNIDENTIFIABLE = "LIKELY-UNIDENTIFIABLE"


class Verdict(str, Enum):
    SHOWABLE = "Showable"
    SHOWABLE_WITH_REPAIRS = "Showable-with-named-repairs"
    UNDERSPECIFIED_BLOCKING = "Underspecified-blocking"
    POSSIBLY_VACUOUS = "Possibly-vacuous"


def admissible_dispositions(confidence: Confidence, null_verdict: NullVerdict) -> set[Disposition]:
    """Which dispositions the gate permits for one objection.

    An objection the Null-Arguer defeated is a false positive and nothing else — it
    goes to the ledger so it is never relitigated. An UNDERDETERMINED objection is by
    construction an open question: the Null-Arguer said it cannot tell without
    evidence that does not exist yet, and an objection nobody can evaluate cannot
    carry standing.

    Otherwise the reviewer's own confidence rating caps what the objection may become.
    That cap is the reason the rating is worth collecting.
    """
    if null_verdict is NullVerdict.DEFEATED:
        return {Disposition.FALSE_POSITIVE}
    if null_verdict is NullVerdict.UNDERDETERMINED:
        return {Disposition.OPEN_QUESTION}

    if confidence is Confidence.DEMONSTRATED:
        return {
            Disposition.BLOCKING,
            Disposition.REPAIRABLE,
            Disposition.MONITORABLE,
            Disposition.OPEN_QUESTION,
        }
    if confidence is Confidence.GROUNDED:
        # "requires at least Grounded" -- so Repairable is reachable, Blocking is not.
        return {Disposition.REPAIRABLE, Disposition.MONITORABLE, Disposition.OPEN_QUESTION}
    # Asserted / Speculative that the Null-Arguer left standing: open question, with
    # the evidence that would settle it. It cannot be Blocking.
    return {Disposition.OPEN_QUESTION}


def admissible_verdicts(
    dispositions: list[Disposition],
    precedence: Precedence,
    composite_found: bool = False,
) -> set[Verdict]:
    """Which verdicts the gate permits, given the dispositioned ledger.

    The precedence probe is a hard gate, not an input to be weighed: if the
    interaction is already estimated or unidentifiable as designed, no panel
    eloquence downstream can make the trial showable.

    `composite_found` is the Swiss-cheese pass. The document says an aligned composite
    is itself Blocking even where each hole alone is only Grounded — the one place
    where Grounded objections can compose past their individual cap.
    """
    if precedence in (Precedence.LIKELY_SETTLED, Precedence.LIKELY_UNIDENTIFIABLE):
        return {Verdict.POSSIBLY_VACUOUS}

    if precedence is Precedence.OPEN_BUT_CONTESTED:
        # "Showable-with-named-repairs or above is only reachable if the Precedence
        # probe returns 'open and identifiable'."
        return {Verdict.POSSIBLY_VACUOUS, Verdict.UNDERSPECIFIED_BLOCKING}

    blocking = Disposition.BLOCKING in dispositions or composite_found
    repairable = Disposition.REPAIRABLE in dispositions

    if blocking:
        # Blocking does not by itself decide between "specify it and we can judge",
        # "no execution rescues this", and "bounded prereg fix". That is judgment.
        return {
            Verdict.UNDERSPECIFIED_BLOCKING,
            Verdict.POSSIBLY_VACUOUS,
            Verdict.SHOWABLE_WITH_REPAIRS,
        }
    if repairable:
        return {Verdict.SHOWABLE_WITH_REPAIRS}
    # "objections are all Monitorable or below"
    return {Verdict.SHOWABLE}


def validate_adjudication(
    live: list[dict],
    confidences: dict[str, str],
    null_verdicts: dict[str, str],
    verdict: str,
    precedence: str,
    composite_found: bool = False,
    prereg_fixes: list[dict] | None = None,
) -> list[str]:
    """Check an adjudicator's output against the gate. Returns [] when it conforms.

    `live` is the adjudicator's list of {objection_id, disposition}; `confidences` and
    `null_verdicts` are keyed by objection id and come from upstream ledger rows, not
    from the adjudicator — it does not get to restate what the reviewer rated.

    A violation here is a hard error rather than a disagreement. The adjudicator
    promoting an Asserted worry to Blocking is exactly the failure the gate exists to
    catch, and it is the failure that looks most like diligence.
    """
    errors: list[str] = []
    dispositions: list[Disposition] = []

    for row in live:
        oid = row.get("objection_id")
        raw_disp = row.get("disposition")
        if oid not in confidences:
            errors.append(f"{oid}: adjudicated but no reviewer objection with that id exists")
            continue
        if oid not in null_verdicts:
            errors.append(f"{oid}: adjudicated but the Null-Arguer never dispositioned it")
            continue
        try:
            disp = Disposition(raw_disp)
        except ValueError:
            errors.append(f"{oid}: unknown disposition {raw_disp!r}")
            continue

        dispositions.append(disp)
        # A malformed upstream confidence/verdict string must be flagged on one line, not
        # crash the whole run — the same guard the Disposition/Precedence/Verdict
        # constructions already have. A missing 'confidence' key stringifies to "None".
        try:
            conf, nv = Confidence(confidences[oid]), NullVerdict(null_verdicts[oid])
        except ValueError as e:
            errors.append(f"{oid}: unratable — {e}")
            continue
        allowed = admissible_dispositions(conf, nv)
        if disp not in allowed:
            errors.append(
                f"{oid}: disposition {disp.value} is not admissible for a "
                f"{confidences[oid]} objection the Null-Arguer marked {null_verdicts[oid]} "
                f"(allowed: {', '.join(sorted(d.value for d in allowed))})"
            )

    for oid in confidences:
        if oid not in {r.get("objection_id") for r in live} and null_verdicts.get(oid) != "DEFEATED":
            errors.append(f"{oid}: survived the Null-Arguer but is missing from the live ledger")

    for fix in prereg_fixes or []:
        oid = fix.get("objection_id")
        if oid not in confidences:
            errors.append(f"prereg fix cites unknown objection {oid!r}")
            continue
        try:
            fix_conf = Confidence(confidences[oid])
        except ValueError as e:
            errors.append(f"prereg fix cites {oid} with an unratable confidence — {e}")
            continue
        if fix_conf in (Confidence.ASSERTED, Confidence.SPECULATIVE):
            errors.append(
                f"prereg fix is tied to {oid}, rated {confidences[oid]} — "
                f"fixes must tie to a Demonstrated or Grounded objection"
            )

    try:
        allowed_verdicts = admissible_verdicts(dispositions, Precedence(precedence), composite_found)
    except ValueError:
        errors.append(f"unknown precedence verdict {precedence!r}")
        return errors

    try:
        v = Verdict(verdict)
    except ValueError:
        errors.append(f"unknown verdict {verdict!r}")
        return errors

    if v not in allowed_verdicts:
        errors.append(
            f"verdict {v.value} is not admissible given the dispositioned ledger and "
            f"precedence={precedence} (allowed: {', '.join(sorted(x.value for x in allowed_verdicts))})"
        )
    return errors
