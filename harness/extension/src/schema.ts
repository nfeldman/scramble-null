/**
 * Output schemas, one per seat kind.
 *
 * The panel markdown specifies the objection block in prose. Prose schemas decay —
 * that is the largest documented failure category for multi-agent specification — so
 * every seat is held to a validated JSON envelope instead, with a bounded repair loop.
 *
 * Note what the panelist schema does NOT have: any disposition field. The rule "you
 * may not label an objection fatal or blocking" is enforced structurally — there is
 * nowhere to put it — rather than by asking the model to restrain itself.
 *
 * The authority gate proper (which confidence levels admit which dispositions) is
 * enforced in analysis/panel_analysis/adjudicate.py, where the whole ledger is in scope.
 */

export const CONFIDENCE = ['Demonstrated', 'Grounded', 'Asserted', 'Speculative'] as const;
export type Confidence = (typeof CONFIDENCE)[number];

export const PRECEDENCE_VERDICTS = [
  'OPEN-AND-IDENTIFIABLE',
  'OPEN-BUT-CONTESTED-IDENTIFIABILITY',
  'LIKELY-SETTLED',
  'LIKELY-UNIDENTIFIABLE',
] as const;

export const PANEL_VERDICTS = [
  'Showable',
  'Showable-with-named-repairs',
  'Underspecified-blocking',
  'Possibly-vacuous',
] as const;

export const NULL_VERDICTS = ['DEFEATED', 'SURVIVES', 'UNDERDETERMINED'] as const;

export type SeatKind = 'panelist' | 'precedence' | 'null-arguer' | 'adjudicator';

export function seatKind(seat: string): SeatKind {
  if (/^P[1-6]$/.test(seat)) {
    return 'panelist';
  }
  if (seat === 'adjudicator-null') {
    // The null runs the real adjudicator, so it is held to the real schema.
    return 'adjudicator';
  }
  if (seat === 'precedence' || seat === 'null-arguer' || seat === 'adjudicator') {
    return seat;
  }
  throw new Error(`Unknown seat: ${seat}`);
}

// --- validation helpers -----------------------------------------------------

type Err = string;

function isObj(v: unknown): v is Record<string, unknown> {
  return typeof v === 'object' && v !== null && !Array.isArray(v);
}

function reqStr(o: Record<string, unknown>, k: string, where: string, errs: Err[]): void {
  const v = o[k];
  if (typeof v !== 'string' || v.trim() === '') {
    errs.push(`${where}.${k}: expected a non-empty string, got ${JSON.stringify(v)}`);
  }
}

function reqStrArray(o: Record<string, unknown>, k: string, where: string, errs: Err[]): void {
  const v = o[k];
  if (!Array.isArray(v) || v.some((x) => typeof x !== 'string')) {
    errs.push(`${where}.${k}: expected an array of strings`);
  }
}

function reqEnum(
  o: Record<string, unknown>,
  k: string,
  allowed: readonly string[],
  where: string,
  errs: Err[]
): void {
  const v = o[k];
  if (typeof v !== 'string' || !allowed.includes(v)) {
    errs.push(`${where}.${k}: expected one of ${allowed.join(' | ')}, got ${JSON.stringify(v)}`);
  }
}

function reqArray(o: Record<string, unknown>, k: string, where: string, errs: Err[]): unknown[] {
  const v = o[k];
  if (!Array.isArray(v)) {
    errs.push(`${where}.${k}: expected an array`);
    return [];
  }
  return v;
}

// --- per-seat validation ----------------------------------------------------

function validatePanelist(root: Record<string, unknown>, errs: Err[]): void {
  const objections = reqArray(root, 'objections', 'root', errs);
  objections.forEach((raw, i) => {
    const where = `objections[${i}]`;
    if (!isObj(raw)) {
      errs.push(`${where}: expected an object`);
      return;
    }
    for (const k of [
      'id',
      'locus',
      'steelman',
      'break',
      'primary',
      'oblique',
      'distortion',
      'consequence',
      'needs_verify',
    ]) {
      reqStr(raw, k, where, errs);
    }
    reqEnum(raw, 'confidence', CONFIDENCE, where, errs);
    const terr = raw['territory'];
    if (
      !Array.isArray(terr) ||
      terr.length === 0 ||
      terr.some((t) => !Number.isInteger(t) || (t as number) < 1 || (t as number) > 10)
    ) {
      errs.push(`${where}.territory: expected a non-empty array of integers in 1..10`);
    }
  });
  reqStrArray(root, 'searched_and_clear', 'root', errs);
  reqStrArray(root, 'concerns_i_could_not_anchor', 'root', errs);
}

function validatePrecedence(root: Record<string, unknown>, errs: Err[]): void {
  reqEnum(root, 'verdict', PRECEDENCE_VERDICTS, 'root', errs);
  const claims = reqArray(root, 'claims', 'root', errs);
  claims.forEach((raw, i) => {
    const where = `claims[${i}]`;
    if (!isObj(raw)) {
      errs.push(`${where}: expected an object`);
      return;
    }
    reqStr(raw, 'claim', where, errs);
    reqStr(raw, 'confidence', where, errs);
    const sources = reqArray(raw, 'sources', where, errs);
    sources.forEach((s, j) => {
      const sw = `${where}.sources[${j}]`;
      if (!isObj(s)) {
        errs.push(`${sw}: expected an object`);
        return;
      }
      reqStr(s, 'title', sw, errs);
      reqStr(s, 'url_or_doi', sw, errs);
      reqEnum(s, 'access', ['directly-read', 'snippet'], sw, errs);
    });
  });
  reqStrArray(root, 'searched', 'root', errs);
  reqStrArray(root, 'could_not_reach', 'root', errs);
}

function validateNullArguer(root: Record<string, unknown>, errs: Err[]): void {
  const ds = reqArray(root, 'dispositions', 'root', errs);
  ds.forEach((raw, i) => {
    const where = `dispositions[${i}]`;
    if (!isObj(raw)) {
      errs.push(`${where}: expected an object`);
      return;
    }
    reqStr(raw, 'objection_id', where, errs);
    reqStr(raw, 'argument', where, errs);
    reqEnum(raw, 'verdict', NULL_VERDICTS, where, errs);
    // "quote the document when you claim it already handles something" — enforced.
    if (raw['verdict'] === 'DEFEATED') {
      reqStr(raw, 'document_quote', where, errs);
    }
    if (raw['verdict'] === 'UNDERDETERMINED') {
      reqStr(raw, 'evidence_needed', where, errs);
    }
  });
}

function validateAdjudicator(root: Record<string, unknown>, errs: Err[]): void {
  reqEnum(root, 'verdict', PANEL_VERDICTS, 'root', errs);
  reqStr(root, 'expert_paragraph', 'root', errs);

  const live = reqArray(root, 'live', 'root', errs);
  live.forEach((raw, i) => {
    const where = `live[${i}]`;
    if (!isObj(raw)) {
      errs.push(`${where}: expected an object`);
      return;
    }
    reqStr(raw, 'objection_id', where, errs);
    reqStr(raw, 'rationale', where, errs);
    reqEnum(
      raw,
      'disposition',
      ['BLOCKING', 'REPAIRABLE-PREREGISTRATION', 'MONITORABLE', 'OPEN-QUESTION'],
      where,
      errs
    );
  });

  const sc = root['swiss_cheese'];
  if (!isObj(sc)) {
    errs.push('root.swiss_cheese: expected an object');
  } else {
    if (typeof sc['composite_found'] !== 'boolean') {
      errs.push('root.swiss_cheese.composite_found: expected a boolean');
    }
    reqStr(sc, 'argument', 'root.swiss_cheese', errs);
  }

  reqArray(root, 'false_positive_ledger', 'root', errs);
  reqArray(root, 'diagnosticity', 'root', errs);
  reqArray(root, 'stratigraphy', 'root', errs);
  reqArray(root, 'prereg_fixes', 'root', errs);
}

/** Returns [] when the payload conforms. */
export function validate(seat: string, parsed: unknown): Err[] {
  const errs: Err[] = [];
  if (!isObj(parsed)) {
    return ['root: expected a JSON object'];
  }
  switch (seatKind(seat)) {
    case 'panelist':
      validatePanelist(parsed, errs);
      break;
    case 'precedence':
      validatePrecedence(parsed, errs);
      break;
    case 'null-arguer':
      validateNullArguer(parsed, errs);
      break;
    case 'adjudicator':
      validateAdjudicator(parsed, errs);
      break;
  }
  return errs;
}

// --- serialization envelopes ------------------------------------------------

const PANELIST_ENVELOPE = `
---
OUTPUT FORMAT (this section governs serialization only; it does not change the work above).

Return your entire response as a single JSON object in a \`\`\`json fenced block, and
nothing else. No prose before or after.

{
  "objections": [
    {
      "id": "<seat>-<n>, e.g. P1-1",
      "locus": "the section / table / sentence in the STUDY DOCUMENT. Quote it verbatim where you can; an objection with no locus does not belong here.",
      "steelman": "the strongest reading of why a competent trialist made that choice",
      "break": "why the steelman fails",
      "primary": "the objection from your primary domain",
      "oblique": "the attack your SECONDARY lens reaches that the primary would not",
      "distortion": "which named result it biases and in which direction, or 'renders uninterpretable'",
      "consequence": "ONE concrete, minimal design change that would address it",
      "territory": [1],
      "confidence": "Demonstrated | Grounded | Asserted | Speculative",
      "needs_verify": "the citation, computation, or pilot number that would move or kill it"
    }
  ],
  "searched_and_clear": ["territories you actively checked and found this design handles"],
  "concerns_i_could_not_anchor": ["worries with no locus yet"]
}

"territory" is a non-empty array of integers in 1..10 indexing the concern-territory list.
Both trailing lists are findings; an empty array is a claim, so only use one if you mean it.
Rate honestly: over-rating is the failure the confidence gate exists to prevent.
`.trim();

const PRECEDENCE_ENVELOPE = `
---
OUTPUT FORMAT (serialization only).

Return a single JSON object in a \`\`\`json fenced block, nothing else.

{
  "verdict": "OPEN-AND-IDENTIFIABLE | OPEN-BUT-CONTESTED-IDENTIFIABILITY | LIKELY-SETTLED | LIKELY-UNIDENTIFIABLE",
  "claims": [
    {
      "claim": "the claim",
      "confidence": "Replicated | Corroborated | Single-source | Expert-opinion | Grey | Contested | Inferred | Unverified",
      "sources": [{"title": "...", "url_or_doi": "...", "access": "directly-read | snippet"}]
    }
  ],
  "searched": ["what you actually searched — 'no prior art found' is inadmissible without this"],
  "could_not_reach": ["what you could not reach"]
}
`.trim();

const NULL_ARGUER_ENVELOPE = `
---
OUTPUT FORMAT (serialization only).

Return a single JSON object in a \`\`\`json fenced block, nothing else.

{
  "dispositions": [
    {
      "objection_id": "the id from the objection block you are answering",
      "verdict": "DEFEATED | SURVIVES | UNDERDETERMINED",
      "argument": "the strongest good-faith case, or what survives it",
      "document_quote": "REQUIRED when DEFEATED: the verbatim study-document text that defuses it",
      "survives_trimmed_to": "when SURVIVES: what the strongest defense trims it down to",
      "evidence_needed": "REQUIRED when UNDERDETERMINED: the specific evidence that would settle it"
    }
  ]
}

Return exactly one disposition per objection id you were given.
`.trim();

const ADJUDICATOR_ENVELOPE = `
---
OUTPUT FORMAT (serialization only).

Return a single JSON object in a \`\`\`json fenced block, nothing else.

{
  "verdict": "Showable | Showable-with-named-repairs | Underspecified-blocking | Possibly-vacuous",
  "live": [{"objection_id": "...", "disposition": "BLOCKING | REPAIRABLE-PREREGISTRATION | MONITORABLE | OPEN-QUESTION", "rationale": "..."}],
  "false_positive_ledger": [{"objection_id": "...", "defeating_evidence": "..."}],
  "swiss_cheese": {"composite_found": true, "path": ["objection ids that align"], "argument": "..."},
  "diagnosticity": [{"symptom": "...", "diagnoses": [{"name": "...", "status": "Established | Probable | Underdetermined", "discriminating_observation": "..."}]}],
  "stratigraphy": [{"objection_id": "...", "layer": "foundational | intermediate | superficial"}],
  "prereg_fixes": [{"objection_id": "...", "fix": "..."}],
  "expert_paragraph": "the one-paragraph statement a domain expert could read at a glance"
}

Your disposition assignments are checked against the authority gate mechanically after
the fact. An assignment the gate forbids (e.g. BLOCKING on an objection its reviewer
rated Asserted) is a hard error, not a judgment call — so assign within the gate.
`.trim();

export function envelopeFor(seat: string): string {
  switch (seatKind(seat)) {
    case 'panelist':
      return PANELIST_ENVELOPE;
    case 'precedence':
      return PRECEDENCE_ENVELOPE;
    case 'null-arguer':
      return NULL_ARGUER_ENVELOPE;
    case 'adjudicator':
      return ADJUDICATOR_ENVELOPE;
  }
}
