/**
 * Run with: npm test  (node --test, stdlib — no framework dependency)
 *
 * These stub `fetch` and assert what actually goes on the wire. The properties tested
 * here are the ones whose failure is silent: a request that forgets to pin a provider
 * still returns a perfectly good-looking completion, and the corruption only shows up
 * later as sampling variance that isn't.
 */

import { strict as assert } from 'node:assert';
import { after, describe, it } from 'node:test';
import {
  OpenRouter,
  OpenRouterError,
  contextLimit,
  estimateTokens,
  projectCostUsd,
} from './openrouter';

const realFetch = globalThis.fetch;
after(() => {
  globalThis.fetch = realFetch;
});

function stub(body: unknown, status = 200): { bodies: any[]; urls: string[] } {
  const captured: { bodies: any[]; urls: string[] } = { bodies: [], urls: [] };
  globalThis.fetch = (async (url: string, init?: RequestInit) => {
    captured.urls.push(String(url));
    if (init?.body) {
      captured.bodies.push(JSON.parse(String(init.body)));
    }
    return {
      ok: status >= 200 && status < 300,
      status,
      text: async () => JSON.stringify(body),
    } as unknown as Response;
  }) as unknown as typeof fetch;
  return captured;
}

const CHAT_OK = {
  id: 'gen-abc',
  model: 'anthropic/claude-sonnet-4',
  choices: [{ message: { content: '{"objections":[]}' }, finish_reason: 'stop' }],
  usage: { prompt_tokens: 100, completion_tokens: 50, cost: 0.0042 },
};

describe('provider pinning — the property whose failure is invisible', () => {
  it('always sends allow_fallbacks:false', async () => {
    const cap = stub(CHAT_OK);
    const or = new OpenRouter('k');
    await or.chat({ family: 'm' }, [{ role: 'user', content: 'x' }], { temperature: 1 });
    assert.equal(cap.bodies[0].provider.allow_fallbacks, false);
  });

  it('sends the provider order when pinned', async () => {
    const cap = stub(CHAT_OK);
    const or = new OpenRouter('k');
    await or.chat({ family: 'm', providers: ['anthropic'] }, [{ role: 'user', content: 'x' }], {
      temperature: 1,
    });
    assert.deepEqual(cap.bodies[0].provider.order, ['anthropic']);
  });

  it('sends quantization constraints when given', async () => {
    const cap = stub(CHAT_OK);
    const or = new OpenRouter('k');
    await or.chat(
      { family: 'meta-llama/llama-3.3-70b-instruct', quantizations: ['fp16'] },
      [{ role: 'user', content: 'x' }],
      { temperature: 1 }
    );
    assert.deepEqual(cap.bodies[0].provider.quantizations, ['fp16']);
  });

  it('omits order rather than sending an empty array', async () => {
    const cap = stub(CHAT_OK);
    const or = new OpenRouter('k');
    await or.chat({ family: 'm', providers: [] }, [{ role: 'user', content: 'x' }], {
      temperature: 1,
    });
    assert.equal('order' in cap.bodies[0].provider, false);
  });
});

describe('uniform serialization across arms', () => {
  it('never requests native structured outputs', async () => {
    // Enforcing json_schema on the models that support it and prompt-repair on the ones
    // that do not would confound model with enforcement mechanism — and enforcement
    // changes output distributions. When the model is the independent variable,
    // uniformity beats per-model optimality.
    const cap = stub(CHAT_OK);
    const or = new OpenRouter('k');
    await or.chat({ family: 'm' }, [{ role: 'user', content: 'x' }], { temperature: 1 });
    assert.equal('response_format' in cap.bodies[0], false);
  });

  it('asks for inline usage accounting', async () => {
    const cap = stub(CHAT_OK);
    const or = new OpenRouter('k');
    await or.chat({ family: 'm' }, [{ role: 'user', content: 'x' }], { temperature: 1 });
    assert.deepEqual(cap.bodies[0].usage, { include: true });
  });

  it('passes temperature through verbatim', async () => {
    const cap = stub(CHAT_OK);
    const or = new OpenRouter('k');
    await or.chat({ family: 'm' }, [{ role: 'user', content: 'x' }], { temperature: 0.3 });
    assert.equal(cap.bodies[0].temperature, 0.3);
  });
});

describe('responses', () => {
  it('extracts text, generation id and cost', async () => {
    stub(CHAT_OK);
    const or = new OpenRouter('k');
    const r = await or.chat({ family: 'm' }, [{ role: 'user', content: 'x' }], { temperature: 1 });
    assert.equal(r.text, '{"objections":[]}');
    assert.equal(r.generationId, 'gen-abc');
    assert.equal(r.usage?.cost, 0.0042);
  });

  it('generation() returns provenance, and no error when it lands', async () => {
    stub({ data: { provider_name: 'Anthropic', total_cost: 0.0042 } });
    const or = new OpenRouter('k');
    const g = await or.generation('gen-abc', 1);
    assert.equal(g.info?.provider_name, 'Anthropic');
    assert.equal(g.error, null);
  });

  it('generation() degrades rather than throwing when provenance is unavailable', async () => {
    // Losing provenance should degrade the row, not lose a cell already paid for.
    stub({}, 500);
    const or = new OpenRouter('k');
    const g = await or.generation('gen-abc', 1);
    assert.equal(g.info, null);
  });

  // The control run lost provenance on 271/271 cells. A bare null made that systematic
  // outage look like ordinary flakiness, and diagnosing it would cost another paid run.
  // These pin that the reason survives to the caller.
  it('generation() reports WHY provenance was lost on a transport failure', async () => {
    stub({}, 500);
    const or = new OpenRouter('k');
    const g = await or.generation('gen-abc', 1);
    assert.ok(g.error, 'a failed lookup must carry a reason');
    assert.match(g.error, /500/);
  });

  it('generation() distinguishes a 200 that omits provider_name from an unreachable endpoint', async () => {
    // Different root cause, different fix: the lookup worked, the field was absent.
    stub({ data: { total_cost: 0.0042 } });
    const or = new OpenRouter('k');
    const g = await or.generation('gen-abc', 1);
    assert.equal(g.info?.provider_name, undefined);
    assert.match(g.error ?? '', /omitted provider_name/);
  });
});

describe('error classification', () => {
  it('402 out-of-credit is fatal, not retryable', async () => {
    stub({ error: 'insufficient credits' }, 402);
    const or = new OpenRouter('k');
    await assert.rejects(
      () => or.chat({ family: 'm' }, [{ role: 'user', content: 'x' }], { temperature: 1 }),
      (e: OpenRouterError) => e.fatal === true && e.status === 402
    );
  });

  it('429 rate limit is retryable', async () => {
    stub({ error: 'slow down' }, 429);
    const or = new OpenRouter('k');
    await assert.rejects(
      () => or.chat({ family: 'm' }, [{ role: 'user', content: 'x' }], { temperature: 1 }),
      (e: OpenRouterError) => e.fatal === false && e.status === 429
    );
  });

  it('400 is fatal — an impossible provider pin cannot be retried into working', async () => {
    stub({ error: 'no provider' }, 400);
    const or = new OpenRouter('k');
    await assert.rejects(
      () => or.chat({ family: 'm' }, [{ role: 'user', content: 'x' }], { temperature: 1 }),
      (e: OpenRouterError) => e.fatal === true
    );
  });

  it('refuses to construct without a key', () => {
    assert.throws(() => new OpenRouter(''), /OPENROUTER_API_KEY/);
  });
});

describe('cost projection', () => {
  const info = {
    id: 'm',
    context_length: 200000,
    pricing: { prompt: '0.000003', completion: '0.000015' },
  };

  it('computes projected spend', () => {
    // 1M in at $3/M + 1M out at $15/M = $18
    assert.equal(projectCostUsd(info, 1e6, 1e6), 18);
  });

  it('returns null on unknown pricing rather than guessing zero', () => {
    assert.equal(projectCostUsd({ id: 'm' }, 1e6, 1e6), null);
    assert.equal(projectCostUsd(undefined, 1e6, 1e6), null);
  });

  it('prefers top_provider context when present', () => {
    assert.equal(contextLimit({ id: 'm', context_length: 8000, top_provider: { context_length: 4096 } }), 4096);
    assert.equal(contextLimit({ id: 'm', context_length: 8000 }), 8000);
    assert.equal(contextLimit(undefined), null);
  });

  it('estimateTokens is a guard, not a measurement', () => {
    assert.equal(estimateTokens('abcd'), 1);
    assert.equal(estimateTokens(''), 0);
    assert.ok(estimateTokens('x'.repeat(400)) === 100);
  });
});

describe('model catalogue', () => {
  it('caches so a fan-out does not re-fetch per cell', async () => {
    const cap = stub({ data: [{ id: 'a/b', context_length: 100 }] });
    const or = new OpenRouter('k');
    await or.models();
    await or.models();
    await or.model('a/b');
    assert.equal(cap.urls.length, 1);
  });
});
