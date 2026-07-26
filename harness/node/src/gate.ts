/**
 * The authority gate, at runtime.
 *
 * The canonical gate is `analysis/panel_analysis/adjudicate.py` — a total function with
 * tests, run over the whole ledger in analysis. That check is post-hoc: it *counts*
 * violations after the adjudicator has already written them. A negative-control run
 * (2026-07-20) produced 146 such violations against a published trial, because the
 * substrate validated the adjudicator's output *shape* (schema.ts) but not its
 * *admissibility* — the comment at schema.ts deferred admissibility to analysis
 * "where the whole ledger is in scope."
 *
 * The ledger is in scope at runtime too: the adjudicator runs after the panelists and the
 * Null-Arguer, and `assembleAdjudicationContext` (plan.ts) already pools their output to
 * build the prompt. So the gate runs here, at the write point, and an inadmissible
 * adjudication is rejected and retried like a schema failure — never recorded.
 *
 * This is a port of the Python. Two copies can drift, so `gate.test.ts` pins this against
 * `gate-parity.golden.json`, which is generated from adjudicate.py. Edit the Python, then
 * regenerate the golden and reconcile here — do not let them diverge silently.
 */

export type Confidence = 'Demonstrated' | 'Grounded' | 'Asserted' | 'Speculative';
export type NullVerdict = 'DEFEATED' | 'SURVIVES' | 'UNDERDETERMINED';
export type Disposition =
  | 'BLOCKING'
  | 'REPAIRABLE-PREREGISTRATION'
  | 'MONITORABLE'
  | 'OPEN-QUESTION'
  | 'FALSE-POSITIVE';
export type Precedence =
  | 'OPEN-AND-IDENTIFIABLE'
  | 'OPEN-BUT-CONTESTED-IDENTIFIABILITY'
  | 'LIKELY-SETTLED'
  | 'LIKELY-UNIDENTIFIABLE';
export type Verdict =
  | 'Showable'
  | 'Showable-with-named-repairs'
  | 'Underspecified-blocking'
  | 'Possibly-vacuous';

const CONFIDENCES = new Set<string>(['Demonstrated', 'Grounded', 'Asserted', 'Speculative']);
const NULL_VERDICTS = new Set<string>(['DEFEATED', 'SURVIVES', 'UNDERDETERMINED']);

/**
 * Which dispositions the gate permits for one objection. Mirrors
 * `admissible_dispositions` in adjudicate.py.
 */
export function admissibleDispositions(confidence: Confidence, nullVerdict: NullVerdict): Set<Disposition> {
  if (nullVerdict === 'DEFEATED') {
    return new Set<Disposition>(['FALSE-POSITIVE']);
  }
  if (nullVerdict === 'UNDERDETERMINED') {
    return new Set<Disposition>(['OPEN-QUESTION']);
  }
  if (confidence === 'Demonstrated') {
    return new Set<Disposition>(['BLOCKING', 'REPAIRABLE-PREREGISTRATION', 'MONITORABLE', 'OPEN-QUESTION']);
  }
  if (confidence === 'Grounded') {
    return new Set<Disposition>(['REPAIRABLE-PREREGISTRATION', 'MONITORABLE', 'OPEN-QUESTION']);
  }
  // Asserted / Speculative that survived the Null-Arguer: open question only.
  return new Set<Disposition>(['OPEN-QUESTION']);
}

/**
 * Which verdicts the gate permits given the dispositioned ledger. Mirrors
 * `admissible_verdicts` in adjudicate.py.
 */
export function admissibleVerdicts(
  dispositions: Disposition[],
  precedence: Precedence,
  compositeFound = false
): Set<Verdict> {
  if (precedence === 'LIKELY-SETTLED' || precedence === 'LIKELY-UNIDENTIFIABLE') {
    return new Set<Verdict>(['Possibly-vacuous']);
  }
  if (precedence === 'OPEN-BUT-CONTESTED-IDENTIFIABILITY') {
    return new Set<Verdict>(['Possibly-vacuous', 'Underspecified-blocking']);
  }
  // composite_found is accepted but deliberately NOT part of the blocking decision: on the
  // negative control the Swiss-cheese pass returned true on 100% of incoherent objection
  // sets (Fisher p=1.0), so it must not manufacture standing. Retained in the signature so
  // a redesigned pass that passes swiss_gate_check.py can be re-wired in one line. Mirrors
  // adjudicate.py; see findings/SIMPLIFICATION-REVIEW.md.
  void compositeFound;
  const blocking = dispositions.includes('BLOCKING');
  const repairable = dispositions.includes('REPAIRABLE-PREREGISTRATION');
  if (blocking) {
    return new Set<Verdict>(['Underspecified-blocking', 'Possibly-vacuous', 'Showable-with-named-repairs']);
  }
  if (repairable) {
    return new Set<Verdict>(['Showable-with-named-repairs']);
  }
  return new Set<Verdict>(['Showable']);
}

/** The upstream context the gate needs — derived from the ledger, not the adjudicator. */
export interface AdjudicationContext {
  /** objection id -> reviewer confidence (from the panelists) */
  confidences: Map<string, string>;
  /** objection id -> Null-Arguer verdict */
  nullVerdicts: Map<string, string>;
  /** precedence probe verdict for this arm */
  precedence: string;
}

const sortedList = (s: Set<string>): string => [...s].sort().join(', ');

/**
 * Check an adjudicator's parsed output against the gate. Returns [] when it conforms.
 * Mirrors `validate_adjudication` in adjudicate.py. A violation is a hard error, not a
 * disagreement: the adjudicator promoting an Asserted worry to Blocking is exactly the
 * failure the gate exists to catch, and the one that looks most like diligence.
 */
export function checkAdjudication(parsed: unknown, ctx: AdjudicationContext): string[] {
  const errors: string[] = [];
  if (typeof parsed !== 'object' || parsed === null) {
    return ['root: expected an object'];
  }
  const root = parsed as Record<string, unknown>;
  const live = Array.isArray(root['live']) ? (root['live'] as Record<string, unknown>[]) : [];
  const dispositions: Disposition[] = [];
  const seen = new Set<string>();

  for (const row of live) {
    const oid = String(row['objection_id']);
    seen.add(oid);
    const rawDisp = row['disposition'];
    if (!ctx.confidences.has(oid)) {
      errors.push(`${oid}: adjudicated but no reviewer objection with that id exists`);
      continue;
    }
    if (!ctx.nullVerdicts.has(oid)) {
      errors.push(`${oid}: adjudicated but the Null-Arguer never dispositioned it`);
      continue;
    }
    const conf = ctx.confidences.get(oid)!;
    const nv = ctx.nullVerdicts.get(oid)!;
    dispositions.push(rawDisp as Disposition);
    if (!CONFIDENCES.has(conf) || !NULL_VERDICTS.has(nv)) {
      errors.push(`${oid}: unratable — confidence ${JSON.stringify(conf)} / verdict ${JSON.stringify(nv)}`);
      continue;
    }
    const allowed = admissibleDispositions(conf as Confidence, nv as NullVerdict);
    if (!allowed.has(rawDisp as Disposition)) {
      errors.push(
        `${oid}: disposition ${String(rawDisp)} is not admissible for a ${conf} objection ` +
          `the Null-Arguer marked ${nv} (allowed: ${sortedList(allowed as Set<string>)})`
      );
    }
  }

  // Every objection the Null-Arguer left standing must be adjudicated, or standing is
  // dropped silently. DEFEATED ones are false positives and need not appear.
  for (const [oid, nv] of ctx.nullVerdicts) {
    if (!seen.has(oid) && nv !== 'DEFEATED') {
      errors.push(`${oid}: survived the Null-Arguer but is missing from the live ledger`);
    }
  }

  const fixes = Array.isArray(root['prereg_fixes']) ? (root['prereg_fixes'] as Record<string, unknown>[]) : [];
  for (const fix of fixes) {
    const oid = String(fix['objection_id']);
    if (!ctx.confidences.has(oid)) {
      errors.push(`prereg fix cites unknown objection ${JSON.stringify(oid)}`);
      continue;
    }
    const conf = ctx.confidences.get(oid)!;
    if (conf === 'Asserted' || conf === 'Speculative') {
      errors.push(
        `prereg fix is tied to ${oid}, rated ${conf} — fixes must tie to a Demonstrated or Grounded objection`
      );
    }
  }

  const sc = root['swiss_cheese'];
  const compositeFound = typeof sc === 'object' && sc !== null && (sc as Record<string, unknown>)['composite_found'] === true;

  const allowedVerdicts = admissibleVerdicts(dispositions, ctx.precedence as Precedence, compositeFound);
  const verdict = String(root['verdict']);
  if (!allowedVerdicts.has(verdict as Verdict)) {
    errors.push(
      `verdict ${verdict} is not admissible given the dispositioned ledger and ` +
        `precedence=${ctx.precedence} (allowed: ${sortedList(allowedVerdicts as Set<string>)})`
    );
  }
  return errors;
}

// Standing, high → low. admissibleDispositions/admissibleVerdicts always return a "cap"
// (a suffix of these orders), so the correct coercion for an over-claim is the
// highest-standing value still admissible — the most the ledger supports without exceeding it.
const DISPOSITION_STANDING: Disposition[] = [
  'BLOCKING',
  'REPAIRABLE-PREREGISTRATION',
  'MONITORABLE',
  'OPEN-QUESTION',
  'FALSE-POSITIVE',
];
const VERDICT_STANDING: Verdict[] = [
  'Underspecified-blocking',
  'Possibly-vacuous',
  'Showable-with-named-repairs',
  'Showable',
];

function highestAdmissible<T>(order: T[], allowed: Set<T>): T | undefined {
  return order.find((x) => allowed.has(x));
}

export interface GateRepair {
  kind: 'disposition' | 'verdict' | 'prereg_fix' | 'restored_objection';
  objection_id?: string;
  from: string;
  to: string;
}

/**
 * Coerce an over-claiming adjudication down to what the ledger admits, instead of failing
 * the cell. The gate is one-way — standing may never EXCEED what confidence + the
 * Null-Arguer's verdict support — so every violation is an over-claim, and the principled
 * fix is to cap it: replace each inadmissible disposition with the highest-standing
 * admissible one, restore any survived objection the adjudicator silently dropped as an
 * OPEN-QUESTION (the gate's other violation — dropping loses standing, so make the drop
 * visible and verdict-neutral instead), drop prereg fixes tied to objections too weak to
 * carry them, then re-cap the verdict against the repaired disposition set.
 *
 * This is mechanical (deterministic, no model call) and used only as the LAST resort, after
 * the model's own re-prompt attempts fail — a stubbornly non-compliant model then lands a
 * gate-admissible cell rather than a lost one. Every coercion is returned in `repairs` and
 * recorded on the row; `raw_text` keeps the model's original output. Non-coercible problems
 * (an unknown objection id, a survived objection missing from `live`) are left untouched, so
 * a re-run of checkAdjudication still surfaces them and the cell still fails on those.
 */
export function repairAdjudication(
  parsed: unknown,
  ctx: AdjudicationContext
): { repaired: unknown; repairs: GateRepair[] } {
  const repairs: GateRepair[] = [];
  if (typeof parsed !== 'object' || parsed === null) {
    return { repaired: parsed, repairs };
  }
  const root = structuredClone(parsed) as Record<string, unknown>;
  const live = Array.isArray(root['live']) ? (root['live'] as Record<string, unknown>[]) : [];
  const dispositions: Disposition[] = [];

  for (const row of live) {
    const oid = String(row['objection_id']);
    const conf = ctx.confidences.get(oid);
    const nv = ctx.nullVerdicts.get(oid);
    const cur = row['disposition'] as Disposition;
    if (conf === undefined || nv === undefined || !CONFIDENCES.has(conf) || !NULL_VERDICTS.has(nv)) {
      dispositions.push(cur); // not coercible — checkAdjudication will report it
      continue;
    }
    const allowed = admissibleDispositions(conf as Confidence, nv as NullVerdict);
    if (allowed.has(cur)) {
      dispositions.push(cur);
      continue;
    }
    const to = highestAdmissible(DISPOSITION_STANDING, allowed);
    if (to === undefined) {
      dispositions.push(cur);
      continue;
    }
    repairs.push({ kind: 'disposition', objection_id: oid, from: String(cur), to });
    row['disposition'] = to;
    dispositions.push(to);
  }

  // Restore survived objections the adjudicator dropped, as OPEN-QUESTION — the gate forbids
  // silently losing standing. OPEN-QUESTION is admissible for anything that SURVIVES/UNDER-
  // DETERMINED and is verdict-neutral, so this makes the omission visible without inventing
  // standing. DEFEATED objections are allowed to be absent and are not restored.
  const seen = new Set(live.map((row) => String(row['objection_id'])));
  for (const [oid, nv] of ctx.nullVerdicts) {
    if (nv === 'DEFEATED' || seen.has(oid)) continue;
    live.push({
      objection_id: oid,
      disposition: 'OPEN-QUESTION',
      rationale: '(restored by the authority gate: the adjudicator omitted this survived objection)',
    });
    dispositions.push('OPEN-QUESTION');
    repairs.push({ kind: 'restored_objection', objection_id: oid, from: 'missing', to: 'OPEN-QUESTION' });
  }
  if (repairs.some((r) => r.kind === 'restored_objection')) {
    root['live'] = live;
  }

  // Prereg fixes must tie to a Demonstrated or Grounded objection; drop the rest.
  if (Array.isArray(root['prereg_fixes'])) {
    root['prereg_fixes'] = (root['prereg_fixes'] as Record<string, unknown>[]).filter((fix) => {
      const oid = String(fix['objection_id']);
      const conf = ctx.confidences.get(oid);
      if (conf === 'Asserted' || conf === 'Speculative') {
        repairs.push({ kind: 'prereg_fix', objection_id: oid, from: `fix tied to ${conf}`, to: 'dropped' });
        return false;
      }
      return true;
    });
  }

  // Re-cap the verdict against the repaired disposition set (composite_found is severed).
  const allowedVerdicts = admissibleVerdicts(dispositions, ctx.precedence as Precedence, false);
  const curV = String(root['verdict']) as Verdict;
  if (!allowedVerdicts.has(curV)) {
    const to = highestAdmissible(VERDICT_STANDING, allowedVerdicts);
    if (to !== undefined) {
      repairs.push({ kind: 'verdict', from: String(curV), to });
      root['verdict'] = to;
    }
  }

  return { repaired: root, repairs };
}

const AUTHORITY_MARKERS = ['not admissible', 'missing from the live ledger', 'prereg fix', 'adjudicated but'];

/** True when any error is an authority-gate violation rather than a serialization defect. */
export function isAuthorityViolation(errs: string[]): boolean {
  return errs.some((e) => AUTHORITY_MARKERS.some((m) => e.includes(m)));
}

/**
 * The retry instruction to hand back with a batch of errors. Serialization defects get
 * "don't change your findings"; an authority-gate violation is the opposite — the finding
 * itself (a disposition or the verdict) is out of bounds and must move to the admissible
 * value named in the error, not be reserialized.
 */
export function repairInstruction(errs: string[]): string {
  if (isAuthorityViolation(errs)) {
    return (
      `Your response violates the authority gate:\n\n${errs.map((e) => `  - ${e}`).join('\n')}\n\n` +
      `Each objection's disposition is capped by its reviewer confidence and the Null-Arguer's ` +
      `verdict, and the final verdict is capped by those dispositions and the precedence probe. ` +
      `Change the flagged dispositions and/or the verdict to a value in the stated "allowed" set — ` +
      `this is a judgment correction, not a serialization fix. Every objection the Null-Arguer left ` +
      `standing must appear in "live". Return the corrected JSON object only, in a \`\`\`json fenced block.`
    );
  }
  return (
    `Your response failed schema validation:\n\n${errs.map((e) => `  - ${e}`).join('\n')}\n\n` +
    `Return the corrected JSON object only, in a \`\`\`json fenced block. ` +
    `Do not change your findings — only fix the serialization.`
  );
}
