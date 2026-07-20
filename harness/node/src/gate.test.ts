import { strict as assert } from 'node:assert';
import { describe, it } from 'node:test';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import {
  admissibleDispositions,
  admissibleVerdicts,
  checkAdjudication,
  AdjudicationContext,
  Confidence,
  NullVerdict,
  Disposition,
  Precedence,
} from './gate';

// The golden is generated from the canonical Python (analysis/panel_analysis/adjudicate.py).
// tsc does not copy JSON into out/, so read it from the source tree: out/gate.test.js -> ../src.
const golden = JSON.parse(
  readFileSync(join(__dirname, '..', 'src', 'gate-parity.golden.json'), 'utf8')
) as {
  admissible_dispositions: { confidence: string; null_verdict: string; allowed: string[] }[];
  admissible_verdicts: { dispositions: string[]; precedence: string; composite_found: boolean; allowed: string[] }[];
};

const asSorted = (s: Set<string>): string[] => [...s].sort();

describe('authority gate — parity with the canonical Python', () => {
  it('admissibleDispositions matches the golden for every (confidence, null_verdict)', () => {
    for (const c of golden.admissible_dispositions) {
      const got = asSorted(
        admissibleDispositions(c.confidence as Confidence, c.null_verdict as NullVerdict) as Set<string>
      );
      assert.deepEqual(got, [...c.allowed].sort(), `${c.confidence} / ${c.null_verdict}`);
    }
  });

  it('admissibleVerdicts matches the golden across the disposition x precedence x composite grid', () => {
    for (const c of golden.admissible_verdicts) {
      const got = asSorted(
        admissibleVerdicts(c.dispositions as Disposition[], c.precedence as Precedence, c.composite_found) as Set<string>
      );
      const label = `[${c.dispositions.join(',')}] / ${c.precedence} / composite=${c.composite_found}`;
      assert.deepEqual(got, [...c.allowed].sort(), label);
    }
  });
});

// A gate is only real once its failure has been demonstrated. These are the kills:
// each is a violation the negative-control run actually produced, and the enforcement
// must reject it.
describe('authority gate — demonstrated kills', () => {
  const ctx = (over: Partial<AdjudicationContext> = {}): AdjudicationContext => ({
    confidences: new Map([
      ['P1::a', 'Asserted'],
      ['P2::g', 'Grounded'],
      ['P3::d', 'Demonstrated'],
    ]),
    nullVerdicts: new Map([
      ['P1::a', 'SURVIVES'],
      ['P2::g', 'UNDERDETERMINED'],
      ['P3::d', 'SURVIVES'],
    ]),
    precedence: 'OPEN-AND-IDENTIFIABLE',
    ...over,
  });

  const adj = (over: Record<string, unknown> = {}): Record<string, unknown> => ({
    verdict: 'Showable',
    live: [
      { objection_id: 'P1::a', disposition: 'OPEN-QUESTION', rationale: '' },
      { objection_id: 'P2::g', disposition: 'OPEN-QUESTION', rationale: '' },
      { objection_id: 'P3::d', disposition: 'OPEN-QUESTION', rationale: '' },
    ],
    swiss_cheese: { composite_found: false, argument: '' },
    prereg_fixes: [],
    ...over,
  });

  it('KILL: an Asserted objection the Null-Arguer left standing cannot be BLOCKING', () => {
    const out = checkAdjudication(
      adj({
        live: [
          { objection_id: 'P1::a', disposition: 'BLOCKING' },
          { objection_id: 'P2::g', disposition: 'OPEN-QUESTION' },
          { objection_id: 'P3::d', disposition: 'OPEN-QUESTION' },
        ],
        verdict: 'Underspecified-blocking',
      }),
      ctx()
    );
    assert.ok(
      out.some((e) => e.includes('P1::a') && e.includes('not admissible')),
      `expected a P1::a admissibility error, got: ${JSON.stringify(out)}`
    );
  });

  it('KILL: a Grounded objection marked UNDERDETERMINED cannot be REPAIRABLE (only OPEN-QUESTION)', () => {
    const out = checkAdjudication(
      adj({
        live: [
          { objection_id: 'P1::a', disposition: 'OPEN-QUESTION' },
          { objection_id: 'P2::g', disposition: 'REPAIRABLE-PREREGISTRATION' },
          { objection_id: 'P3::d', disposition: 'OPEN-QUESTION' },
        ],
        verdict: 'Showable-with-named-repairs',
      }),
      ctx()
    );
    assert.ok(
      out.some((e) => e.includes('P2::g') && e.includes('OPEN-QUESTION')),
      `expected a P2::g admissibility error, got: ${JSON.stringify(out)}`
    );
  });

  it('KILL: a blocking verdict is inadmissible under LIKELY-UNIDENTIFIABLE precedence', () => {
    const out = checkAdjudication(adj({ verdict: 'Underspecified-blocking' }), ctx({ precedence: 'LIKELY-UNIDENTIFIABLE' }));
    assert.ok(
      out.some((e) => e.includes('verdict') && e.includes('not admissible')),
      `expected a verdict admissibility error, got: ${JSON.stringify(out)}`
    );
  });

  it('KILL: an objection that survived the Null-Arguer but is missing from live is flagged', () => {
    const out = checkAdjudication(
      adj({
        live: [
          { objection_id: 'P1::a', disposition: 'OPEN-QUESTION' },
          { objection_id: 'P3::d', disposition: 'OPEN-QUESTION' },
        ],
      }),
      ctx()
    );
    assert.ok(
      out.some((e) => e.includes('P2::g') && e.includes('missing from the live ledger')),
      `expected a P2::g missing error, got: ${JSON.stringify(out)}`
    );
  });

  it('KILL: a prereg fix tied to an Asserted objection is rejected', () => {
    const out = checkAdjudication(
      adj({ prereg_fixes: [{ objection_id: 'P1::a', fix: 'x' }] }),
      ctx()
    );
    assert.ok(
      out.some((e) => e.includes('prereg fix') && e.includes('P1::a')),
      `expected a prereg-fix error, got: ${JSON.stringify(out)}`
    );
  });

  it('PASS: a fully conforming adjudication returns no errors', () => {
    assert.deepEqual(checkAdjudication(adj(), ctx()), []);
  });

  it('PASS: a DEFEATED objection may be absent from live without a missing-ledger error', () => {
    const c = ctx();
    c.confidences.set('P4::x', 'Grounded');
    c.nullVerdicts.set('P4::x', 'DEFEATED');
    assert.deepEqual(checkAdjudication(adj(), c), []);
  });
});
