import { strict as assert } from 'node:assert';
import { describe, it } from 'node:test';
import { pool } from './util';

describe('pool — bounded concurrency', () => {
  it('processes every item and preserves input order', async () => {
    const out = await pool([1, 2, 3, 4, 5], 2, async (n) => n * 10);
    assert.deepEqual(out, [10, 20, 30, 40, 50]);
  });

  it('never exceeds the concurrency limit', async () => {
    let inFlight = 0;
    let peak = 0;
    await pool(Array.from({ length: 20 }, (_, i) => i), 3, async (n) => {
      inFlight++;
      peak = Math.max(peak, inFlight);
      await new Promise((r) => setTimeout(r, 1));
      inFlight--;
      return n;
    });
    assert.equal(peak, 3);
  });
});

// The breaker is the control that was missing when the 2026-07-29 run kept paying for three
// downstream stages after the panelists stage had already failed 269/624 cells.
describe('pool — circuit breaker', () => {
  it('stops dispatching once shouldStop returns a reason', async () => {
    let started = 0;
    let tripped: string | null = null;
    const out = await pool(
      Array.from({ length: 100 }, (_, i) => i),
      2,
      async (n) => {
        started++;
        if (started >= 10) tripped = 'tripped for the test';
        return n;
      },
      () => tripped
    );
    // Far fewer than 100 dispatched, and the untouched slots stay empty.
    assert.ok(started < 20, `expected dispatch to stop early, started=${started}`);
    assert.ok(out.filter((x) => x !== undefined).length === started);
  });

  it('never abandons a dispatched item — a tripped breaker must not lose paid work', async () => {
    // The invariant is dispatched === finished, NOT "at least `width` items run". Workers
    // check the breaker before claiming, and `fn` sets `tripped` synchronously before its
    // first await, so a trip on the very first cell can stop the other workers before they
    // claim anything. That responsiveness is desirable: an aborted cell is a cell not paid
    // for. What must never happen is a cell dispatched and then discarded.
    let dispatched = 0;
    let finished = 0;
    let tripped: string | null = null;
    const out = await pool(
      Array.from({ length: 50 }, (_, i) => i),
      4,
      async (n) => {
        dispatched++;
        if (n >= 6) tripped = 'endpoint stopped serving';
        await new Promise((r) => setTimeout(r, 2));
        finished++;
        return n;
      },
      () => tripped
    );
    assert.equal(finished, dispatched, 'every dispatched item must complete');
    assert.ok(dispatched < 50, `must stop early, dispatched=${dispatched}`);
    assert.equal(out.filter((x) => x !== undefined).length, finished);
  });

  it('does not trip on a scattered failure rate — only on a streak', async () => {
    // Mirrors the cli policy: consecutive failures, reset on success. A measured 1-in-2
    // transient error rate must not abort a run whose retries are succeeding.
    const MAX = 15;
    let consecutive = 0;
    let tripped: string | null = null;
    let dispatched = 0;
    await pool(
      Array.from({ length: 200 }, (_, i) => i),
      1,
      async (n) => {
        dispatched++;
        const ok = n % 2 === 0; // every other cell fails — 50% failure rate, never 15 in a row
        if (ok) consecutive = 0;
        else if (++consecutive >= MAX) tripped = `${consecutive} consecutive`;
        return ok;
      },
      () => tripped
    );
    assert.equal(tripped, null, 'a 50% scattered failure rate must not trip the breaker');
    assert.equal(dispatched, 200);
  });

  it('trips on a genuine streak', async () => {
    const MAX = 15;
    let consecutive = 0;
    let tripped: string | null = null;
    let dispatched = 0;
    await pool(
      Array.from({ length: 200 }, (_, i) => i),
      1,
      async (n) => {
        dispatched++;
        const ok = n < 5; // healthy, then the endpoint stops serving entirely
        if (ok) consecutive = 0;
        else if (++consecutive >= MAX) tripped = `${consecutive} consecutive`;
        return ok;
      },
      () => tripped
    );
    assert.ok(tripped, 'a sustained failure streak must trip the breaker');
    assert.ok(dispatched < 40, `should abort early, dispatched=${dispatched} of 200`);
  });
});
