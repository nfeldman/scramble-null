import { strict as assert } from 'node:assert';
import { describe, it } from 'node:test';
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { assembleUpstream, stripInternalFields, Cell, IncompletePanel } from './plan';
import { Ledger, CellRecord } from './store';
import { GENERATOR_SEATS, ADJUDICATOR_NULL } from './prompts';

// --- stripInternalFields: the primitive -------------------------------------

describe('stripInternalFields', () => {
  it('drops keys prefixed with _ and keeps the rest', () => {
    const [out] = stripInternalFields([
      { id: 'P1::a', locus: '§4', distortion: 'x', _scrambled_from: 'P2::b' },
    ]);
    assert.deepEqual(Object.keys(out).sort(), ['distortion', 'id', 'locus']);
    assert.equal('_scrambled_from' in out, false);
  });

  it('is a no-op when no internal fields are present', () => {
    const src = [{ id: 'P1::a', locus: '§4' }];
    assert.deepEqual(stripInternalFields(src), src);
  });
});

// --- assembleUpstream: the null must be surface-identical to the real arm ----

// Minimal ledger rows. slice() keys on ok/seat/model_family/replicate; the
// downstream assembly reads parsed.objections and parsed.dispositions.
function row(over: Partial<CellRecord>): CellRecord {
  return {
    ok: true,
    seat: 'P1',
    model_family: 'M',
    replicate: 1,
    doc_sha: 'DOC',
    content_key: 'ck',
    parsed: {},
    ...over,
  } as unknown as CellRecord;
}

function objection(seat: string, n: number): Record<string, unknown> {
  // Distinct distortion/consequence per objection so a graft is detectable.
  return {
    id: `${n}`,
    locus: `§${n} for ${seat}`,
    steelman: `steel-${seat}-${n}`,
    break: `break-${seat}-${n}`,
    primary: `primary-${seat}-${n}`,
    oblique: `oblique-${seat}-${n}`,
    distortion: `distortion-${seat}-${n}`,
    consequence: `consequence-${seat}-${n}`,
    territory: `terr-${n % 3}`,
    confidence: 'Grounded',
    needs_verify: [],
  };
}

// The Ledger constructor is private; build one the real way, from a cells.jsonl on
// disk, which also exercises the parsed-field JSON round-trip the assembly relies on.
async function ledgerWithPanel(): Promise<Ledger> {
  const rows: CellRecord[] = [];
  // Two objections per generator seat so the derangement (n>=2) actually grafts.
  for (const s of GENERATOR_SEATS) {
    rows.push(row({ seat: s, parsed: { objections: [objection(s, 1), objection(s, 2)] } }));
  }
  // A null-arguer row so the adjudicator branch does not throw.
  rows.push(row({ seat: 'null-arguer', parsed: { dispositions: [] } }));
  const dir = mkdtempSync(join(tmpdir(), 'plan-test-'));
  writeFileSync(join(dir, 'cells.jsonl'), rows.map((r) => JSON.stringify(r)).join('\n') + '\n');
  return Ledger.open(dir);
}

const cell = (seat: string): Cell => ({
  cellId: `${seat}::M::r1`,
  contentKey: 'ck',
  seat,
  family: 'M',
  replicate: 1,
});

// A panel that lost seats upstream must fail the cell, not quietly adjudicate a smaller
// instrument. The 2026-07-29 confirmatory run compared 13 deepseek pairs adjudicated over
// 3-4 of 6 seats against 104 gemini pairs adjudicated over 6, and nothing in the ledger,
// the manifest, or the frozen analysis could see the difference.
async function ledgerMissingSeats(drop: string[]): Promise<Ledger> {
  const rows: CellRecord[] = [];
  for (const s of GENERATOR_SEATS) {
    if (drop.includes(s)) continue;
    rows.push(row({ seat: s, parsed: { objections: [objection(s, 1), objection(s, 2)] } }));
  }
  rows.push(row({ seat: 'null-arguer', parsed: { dispositions: [] } }));
  const dir = mkdtempSync(join(tmpdir(), 'plan-test-partial-'));
  writeFileSync(join(dir, 'cells.jsonl'), rows.map((r) => JSON.stringify(r)).join('\n') + '\n');
  return Ledger.open(dir);
}

describe('panel completeness is enforced in the substrate', () => {
  const fixture = { verdict: 'OPEN-AND-IDENTIFIABLE' };

  it('throws IncompletePanel when a generator seat has no ok row', async () => {
    const led = await ledgerMissingSeats(['P5']);
    assert.throws(
      () => assembleUpstream(cell('adjudicator'), led, fixture),
      (e: unknown) => e instanceof IncompletePanel && /missing P5/.test((e as Error).message)
    );
  });

  it('reproduces the exact shape that contaminated the confirmatory run (3 of 6 seats)', async () => {
    const led = await ledgerMissingSeats(['P4', 'P5', 'P6']);
    assert.throws(
      () => assembleUpstream(cell('adjudicator'), led, fixture),
      (e: unknown) => e instanceof IncompletePanel && /3 of 6 seats/.test((e as Error).message)
    );
  });

  it('applies to the null arm too, so real and scramble fail together', async () => {
    const led = await ledgerMissingSeats(['P2']);
    assert.throws(() => assembleUpstream(cell(ADJUDICATOR_NULL), led, fixture), IncompletePanel);
  });

  it('a complete panel still assembles', async () => {
    const led = await ledgerMissingSeats([]);
    assert.ok(assembleUpstream(cell('adjudicator'), led, fixture).text.length > 0);
  });
});

describe('assembleUpstream — the swiss-cheese null is a blind, verified structurally', () => {
  const fixture = { verdict: 'OPEN-AND-IDENTIFIABLE' };

  it('never leaks _scrambled_from into the adjudicator prompt', async () => {
    const nul = assembleUpstream(cell(ADJUDICATOR_NULL), await ledgerWithPanel(), fixture);
    assert.equal(
      nul.text.includes('_scrambled_from'),
      false,
      'the null arm must not carry a machine-obvious tamper marker into the prompt'
    );
  });

  it('presents the null arm with the same field set as the real arm', async () => {
    const grab = (t: string): string[] => {
      const m = t.match(/OBJECTION BLOCKS[^\n]*\n\n```json\n([\s\S]*?)\n```/);
      assert.ok(m, 'objection block present');
      const objs = JSON.parse(m![1]) as Record<string, unknown>[];
      return [...new Set(objs.flatMap((o) => Object.keys(o)))].sort();
    };
    const real = grab(assembleUpstream(cell('adjudicator'), await ledgerWithPanel(), fixture).text);
    const nul = grab(assembleUpstream(cell(ADJUDICATOR_NULL), await ledgerWithPanel(), fixture).text);
    assert.deepEqual(nul, real, 'null and real inputs must be distinguishable only by content, not by fields');
  });

  it('still grafts mechanisms so the null is genuinely destructive, not merely reordered', async () => {
    const grab = (t: string): Map<string, string> => {
      const m = t.match(/OBJECTION BLOCKS[^\n]*\n\n```json\n([\s\S]*?)\n```/);
      const objs = JSON.parse(m![1]) as Record<string, unknown>[];
      return new Map(objs.map((o) => [String(o.id), String(o.distortion)]));
    };
    const real = grab(assembleUpstream(cell('adjudicator'), await ledgerWithPanel(), fixture).text);
    const nul = grab(assembleUpstream(cell(ADJUDICATOR_NULL), await ledgerWithPanel(), fixture).text);
    let moved = 0;
    for (const [id, d] of nul) {
      if (real.get(id) !== d) moved++;
    }
    assert.ok(moved > 0, 'at least one objection must have its mechanism grafted from a donor');
  });
});
