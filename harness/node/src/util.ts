import * as crypto from 'crypto';

export function sha256(s: string): string {
  return crypto.createHash('sha256').update(s, 'utf8').digest('hex');
}

/** Short hash for cell keys and manifests. Collision risk is irrelevant at this scale. */
export function shortSha(s: string): string {
  return sha256(s).slice(0, 12);
}

export function sleep(ms: number): Promise<void> {
  return new Promise((r) => setTimeout(r, ms));
}

/**
 * Extract a JSON object from model prose. Prefers the last fenced block that
 * starts with '{', otherwise scans for the first balanced brace span.
 * String-aware, so braces inside quoted text don't unbalance the scan.
 */
export function extractJson(text: string): string | null {
  const fence = /```(?:json)?\s*\n([\s\S]*?)```/g;
  let m: RegExpExecArray | null;
  let last: string | null = null;
  while ((m = fence.exec(text)) !== null) {
    const c = m[1].trim();
    if (c.startsWith('{')) {
      last = c;
    }
  }
  if (last) {
    return last;
  }

  const start = text.indexOf('{');
  if (start < 0) {
    return null;
  }
  let depth = 0;
  let inStr = false;
  let esc = false;
  for (let i = start; i < text.length; i++) {
    const ch = text[i];
    if (inStr) {
      if (esc) {
        esc = false;
      } else if (ch === '\\') {
        esc = true;
      } else if (ch === '"') {
        inStr = false;
      }
      continue;
    }
    if (ch === '"') {
      inStr = true;
    } else if (ch === '{') {
      depth++;
    } else if (ch === '}') {
      depth--;
      if (depth === 0) {
        return text.slice(start, i + 1);
      }
    }
  }
  return null;
}

/**
 * Bounded-concurrency map. Preserves input order in the result array.
 *
 * `shouldStop` is the circuit breaker. It is consulted before each new dispatch; returning
 * a non-null reason stops the pool from starting further work, lets in-flight items finish,
 * and leaves the remaining result slots empty. Policy lives with the caller, which already
 * counts failures and spend — this function only decides whether to dispatch.
 *
 * Why this exists: the 2026-07-29 confirmatory run kept paying for three downstream stages
 * after the panelists stage had already failed 269/624 cells to a provider rate limit. There
 * was no abort path anywhere, so a provider incident burned the entire plan. Over a run
 * measured in tens of hours a provider incident is close to a coin flip, and "the operator
 * will notice" is not a control.
 */
export async function pool<T, R>(
  items: T[],
  limit: number,
  fn: (item: T, index: number) => Promise<R>,
  shouldStop?: () => string | null
): Promise<R[]> {
  const results = new Array<R>(items.length);
  let cursor = 0;
  const width = Math.max(1, Math.min(limit, items.length));
  const workers = Array.from({ length: width }, async () => {
    for (;;) {
      // Checked before claiming an item, so a tripped breaker costs at most the cells
      // already in flight rather than the rest of the plan.
      if (shouldStop?.()) {
        return;
      }
      const i = cursor++;
      if (i >= items.length) {
        return;
      }
      results[i] = await fn(items[i], i);
    }
  });
  await Promise.all(workers);
  return results;
}
