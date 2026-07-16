import { strict as assert } from 'node:assert';
import { after, describe, it } from 'node:test';
import { TOOL_DEFS, ToolBox, toolsForSeat } from './tools';

const realFetch = globalThis.fetch;
after(() => {
  globalThis.fetch = realFetch;
});

function stubJson(map: Record<string, unknown>, text = '') {
  globalThis.fetch = (async (url: string) => {
    const u = String(url);
    const key = Object.keys(map).find((k) => u.includes(k));
    if (u.includes('fullTextXML')) {
      return { ok: !!text, status: text ? 200 : 404, text: async () => text } as unknown as Response;
    }
    return {
      ok: key !== undefined,
      status: key ? 200 : 404,
      json: async () => map[key!],
      text: async () => JSON.stringify(map[key!]),
    } as unknown as Response;
  }) as unknown as typeof fetch;
}

const EPMC_HIT = {
  hitCount: 1,
  resultList: {
    result: [
      {
        id: '41679734',
        pmid: '41679734',
        pmcid: 'PMC13230649',
        doi: '10.1177/10870547261416173',
        title: 'A paper',
        pubYear: '2026',
        isOpenAccess: 'Y',
        abstractText: 'An abstract.',
        journalInfo: { journal: { title: 'J' } },
      },
    ],
  },
};

const EPMC_CLOSED = {
  hitCount: 1,
  resultList: {
    result: [
      {
        pmid: '29489078',
        pmcid: 'PMC6558969',
        doi: '10.4088/JCP.17m11553',
        title: 'Closed paper',
        isOpenAccess: 'N',
        abstractText: 'Closed abstract.',
        journalInfo: { journal: { title: 'J' } },
      },
    ],
  },
};

describe('which seats may search', () => {
  it('investigating seats get tools', () => {
    for (const s of ['P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'precedence']) {
      assert.ok(toolsForSeat(s), `${s} should have tools`);
    }
  });

  it('the adjudicator does not — it invents no objections', () => {
    assert.equal(toolsForSeat('adjudicator'), undefined);
    assert.equal(toolsForSeat('adjudicator-null'), undefined);
  });

  it('the Null-Arguer does not — it argues from the document it was handed', () => {
    assert.equal(toolsForSeat('null-arguer'), undefined);
  });
});

describe('the tool surface', () => {
  it('exposes exactly the four ladder tools', () => {
    assert.deepEqual(
      TOOL_DEFS.map((t) => t.function.name).sort(),
      ['fetch_article', 'search_drug_label', 'search_literature', 'search_trials']
    );
  });

  it('exposes no spontaneous-reporting tool, deliberately', async () => {
    // Spontaneous reporting has no denominator, so it cannot yield the rate P4's
    // actuarial argument needs — but it will happily return a count for any query.
    // Exposing it invites a fabrication with an API behind it.
    //
    // The tool NAMES must have no such endpoint; the descriptions may mention FAERS,
    // and should, because telling the seat why it is absent is better than leaving it
    // to wonder.
    const names = TOOL_DEFS.map((t) => t.function.name);
    for (const banned of ['faers', 'adverse_event', 'adverse_events', 'reports']) {
      assert.equal(names.some((n) => n.includes(banned)), false, `${banned} must not be a tool`);
    }
    const tb = new ToolBox();
    assert.match(await tb.execute('search_faers', { q: 'mania' }), /unknown tool/);
  });

  it('every tool declares its parameters', () => {
    for (const t of TOOL_DEFS) {
      assert.equal(t.type, 'function');
      assert.ok(t.function.description.length > 60, `${t.function.name} needs a real description`);
      assert.equal(t.function.parameters.type, 'object');
    }
  });
});

describe('access accounting — the reason the log exists', () => {
  it('fetch_article on an open-access paper records every id as directly read', async () => {
    stubJson({ '/search': EPMC_HIT }, '<article><p>Full body text.</p></article>');
    const tb = new ToolBox();
    const out = await tb.execute('fetch_article', { id: 'PMC13230649' });
    assert.match(out, /FULL TEXT — directly read/);
    const read = tb.directlyRead;
    // A seat that fetches by PMCID and then cites the DOI must still count as having
    // read it; that only works if every identifier is recorded.
    assert.ok(read.has('pmc13230649'));
    assert.ok(read.has('10.1177/10870547261416173'));
    assert.ok(read.has('41679734'));
  });

  it('a closed-access paper is snippet-only and says so', async () => {
    stubJson({ '/search': EPMC_CLOSED });
    const tb = new ToolBox();
    const out = await tb.execute('fetch_article', { id: '10.4088/JCP.17m11553' });
    assert.match(out, /ABSTRACT ONLY/);
    assert.match(out, /NOT a direct read/);
    assert.equal(tb.directlyRead.size, 0);
    assert.ok(tb.log[0].snippet_ids?.includes('PMC6558969'));
  });

  it('search results are snippets, never direct reads', async () => {
    stubJson({ '/search': EPMC_HIT });
    const tb = new ToolBox();
    await tb.execute('search_literature', { query: 'x' });
    assert.equal(tb.directlyRead.size, 0);
    assert.ok(tb.log[0].snippet_ids?.length);
  });

  it('records the queries a no-prior-art claim would have to cite', async () => {
    stubJson({ '/search': EPMC_HIT, '/studies': { studies: [], totalCount: 0 } });
    const tb = new ToolBox();
    await tb.execute('search_literature', { query: 'methylphenidate PTSD' });
    await tb.execute('search_trials', { condition: 'ADHD' });
    assert.equal(tb.queries.length, 2);
  });
});

describe('failure handling', () => {
  it('an unknown tool becomes a needs-verify, not a dead cell', async () => {
    const tb = new ToolBox();
    const out = await tb.execute('search_faers', {});
    assert.match(out, /TOOL ERROR/);
    assert.match(out, /needs-verify/);
    assert.equal(tb.log[0].ok, false);
  });

  it('an unreachable source becomes a needs-verify too', async () => {
    globalThis.fetch = (async () => {
      throw new Error('ENOTFOUND');
    }) as unknown as typeof fetch;
    const tb = new ToolBox();
    const out = await tb.execute('search_literature', { query: 'x' });
    assert.match(out, /needs-verify/);
    assert.equal(tb.log[0].ok, false);
  });

  it('a zero-hit search says so without implying nothing exists', async () => {
    stubJson({ '/search': { hitCount: 0, resultList: { result: [] } } });
    const tb = new ToolBox();
    const out = await tb.execute('search_literature', { query: 'zzz' });
    assert.match(out, /0 results/);
    assert.match(out, /not exhaustive/);
  });

  it('a missing article is not citable', async () => {
    stubJson({ '/search': { resultList: { result: [] } } });
    const tb = new ToolBox();
    const out = await tb.execute('fetch_article', { id: '10.1/nope' });
    assert.match(out, /Mark needs-verify/);
  });
});

describe('result framing', () => {
  it('trial search states the registry gap rather than leaving it to be assumed', async () => {
    stubJson({ '/studies': { studies: [], totalCount: 0 } });
    const tb = new ToolBox();
    const out = await tb.execute('search_trials', { condition: 'ADHD' });
    assert.match(out, /US-centric|not registered here/);
  });

  it('the drug label states that absence is not evidence of absence', async () => {
    stubJson({
      '/drug/label.json': {
        results: [{ adverse_reactions: ['Some reactions.'], openfda: { brand_name: ['Foo'] } }],
      },
    });
    const tb = new ToolBox();
    const out = await tb.execute('search_drug_label', { drug: 'methylphenidate' });
    assert.match(out, /denominator/);
    assert.match(out, /absence from this section is not evidence/i);
  });
});
