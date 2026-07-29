/**
 * OpenRouter client.
 *
 * Three things here are not incidental, and getting any of them wrong silently
 * corrupts the experiment rather than failing it.
 *
 * 1. PROVIDER PINNING. OpenRouter load-balances the same model slug across providers
 *    at different quantizations — int4 here, fp16 there — chosen by a price-weighted
 *    policy that can differ between two requests a second apart. A replicate served at
 *    int4 is not a replicate of the fp16 one, and nothing in the output says so. So
 *    `provider.order` is pinned and `allow_fallbacks` is false: the request either goes
 *    where you said or it fails. Failing is the correct behaviour — a cell that silently
 *    ran somewhere else is worse than a missing cell, because a missing cell is visible.
 *
 * 2. PROVENANCE COSTS AN EXTRA CALL. The chat completion response does not say which
 *    provider served it. Only `/generation?id=` does. So every cell makes a follow-up
 *    call. Without it, provider drift is indistinguishable from sampling variance —
 *    which is the one distinction this whole harness exists to make.
 *
 * 3. TOOLS ARE CAPABILITY, NOT PACKAGING. A seat that can search and a seat that cannot
 *    are running different protocols, so tool support must be uniform across every model
 *    in a run or the arms are not comparable. `assertToolSupport` preflights that against
 *    `supported_parameters` and fails at config time rather than mid-fan-out, and
 *    `require_parameters` stops OpenRouter routing to a provider that would silently drop
 *    the tools. Note this is the opposite call from (4), and for a reason: serialization
 *    should not change findings, capability does.
 *
 * 4. NO NATIVE STRUCTURED OUTPUTS. OpenRouter supports `response_format: json_schema`
 *    for some models and silently degrades to `json_object` for others unless
 *    `require_parameters` is set. Enforcing a schema natively on GPT and by prompt-repair
 *    on Llama confounds model with enforcement mechanism, and enforcement changes output
 *    distributions. Every arm gets the same prompt-and-repair loop. Uniformity beats
 *    per-model optimality when the model IS the independent variable.
 */

const DEFAULT_BASE = 'https://openrouter.ai/api/v1';

export interface ModelSpec {
  /** OpenRouter slug, e.g. "anthropic/claude-sonnet-4". */
  family: string;
  /** provider.order. Pin it, or replicates drift across serving stacks. */
  providers?: string[];
  /** e.g. ["fp16"]. Only meaningful for open-weight models with multiple hosts. */
  quantizations?: string[];
}

export interface ModelInfo {
  id: string;
  name?: string;
  context_length?: number;
  /** e.g. ["tools", "response_format", ...]. Public, and the basis of the tool preflight. */
  supported_parameters?: string[];
  /** USD per token, as decimal strings. */
  pricing?: { prompt?: string; completion?: string; request?: string };
  top_provider?: { context_length?: number; max_completion_tokens?: number };
}

export interface ChatUsage {
  prompt_tokens?: number;
  completion_tokens?: number;
  total_tokens?: number;
  /** Authoritative per-request USD. This is the number the capstone said was never counted. */
  cost?: number;
  cost_details?: unknown;
  /**
   * Prefix-cache hits. Providers that support automatic prefix caching bill these at a
   * steep discount (streamlake/fp8 for deepseek-v4-pro: $0.0558/M vs $0.67/M, a 12x cut;
   * measured 88% of a repeated document prefix served from cache, cutting that call's cost
   * 78%). Caching needs no cache_control markers and no code — but it is invisible unless
   * recorded, and a run that does not record it cannot tell a cheap run from a lucky one,
   * or measure whether cell ordering improved the hit rate.
   */
  prompt_tokens_details?: { cached_tokens?: number };
  completion_tokens_details?: { reasoning_tokens?: number };
}

export interface ToolCallRaw {
  id: string;
  type: 'function';
  function: { name: string; arguments: string };
}

export type ChatMessage =
  | { role: 'user'; content: string }
  | { role: 'assistant'; content: string | null; tool_calls?: ToolCallRaw[] }
  | { role: 'tool'; content: string; tool_call_id: string; name?: string };

export interface ChatResult {
  text: string;
  generationId: string;
  model: string;
  usage?: ChatUsage;
  finishReason?: string;
  toolCalls?: ToolCallRaw[];
}

/**
 * Provenance lookup outcome. `error` is non-null whenever `provider_name` did not land,
 * and says WHY — unreachable endpoint, fatal HTTP, or a 200 that omitted the field.
 * Losing provenance still degrades the row rather than losing a paid cell, but a silent
 * null made a 100%-systematic failure look identical to occasional flakiness. It was
 * systematic: 271/271 cells of the control run had a valid generation_id and no provider.
 */
export interface GenerationResult {
  info: GenerationInfo | null;
  error: string | null;
}

export interface GenerationInfo {
  provider_name?: string;
  model?: string;
  total_cost?: number;
  native_tokens_prompt?: number;
  native_tokens_completion?: number;
  finish_reason?: string;
}

export class OpenRouterError extends Error {
  constructor(
    message: string,
    readonly status: number,
    /** True when retrying cannot help: bad key, no credit, impossible provider pin. */
    readonly fatal: boolean
  ) {
    super(message);
    this.name = 'OpenRouterError';
  }
}

/** 401 bad key, 402 out of credit, 403 blocked, 404 no such model. Backoff cannot fix these. */
const FATAL_STATUS = new Set([400, 401, 402, 403, 404]);

export class OpenRouter {
  private modelCache: ModelInfo[] | null = null;

  constructor(
    private readonly apiKey: string,
    private readonly baseUrl: string = DEFAULT_BASE,
    private readonly appTitle = 'panel-harness'
  ) {
    if (!apiKey) {
      throw new Error('OPENROUTER_API_KEY is not set');
    }
  }

  private headers(): Record<string, string> {
    return {
      Authorization: `Bearer ${this.apiKey}`,
      'Content-Type': 'application/json',
      'X-Title': this.appTitle,
    };
  }

  private async request<T>(path: string, init?: RequestInit): Promise<T> {
    let res: Response;
    try {
      res = await fetch(`${this.baseUrl}${path}`, { ...init, headers: this.headers() });
    } catch (e) {
      throw new OpenRouterError(`network failure: ${(e as Error).message}`, 0, false);
    }
    const body = await res.text();
    if (!res.ok) {
      throw new OpenRouterError(
        `HTTP ${res.status}: ${body.slice(0, 400)}`,
        res.status,
        FATAL_STATUS.has(res.status)
      );
    }
    try {
      return JSON.parse(body) as T;
    } catch {
      throw new OpenRouterError(`unparseable response: ${body.slice(0, 200)}`, res.status, false);
    }
  }

  /** Every model this key can reach, with context length and pricing. */
  async models(): Promise<ModelInfo[]> {
    if (!this.modelCache) {
      const r = await this.request<{ data: ModelInfo[] }>('/models');
      this.modelCache = r.data ?? [];
    }
    return this.modelCache;
  }

  async model(slug: string): Promise<ModelInfo | undefined> {
    return (await this.models()).find((m) => m.id === slug);
  }

  async chat(
    spec: ModelSpec,
    messages: ChatMessage[],
    opts: { temperature: number; tools?: unknown[] }
  ): Promise<ChatResult> {
    const provider: Record<string, unknown> = { allow_fallbacks: false };
    if (spec.providers?.length) {
      provider.order = spec.providers;
    }
    if (spec.quantizations?.length) {
      provider.quantizations = spec.quantizations;
    }
    // NOTE: we deliberately do NOT set provider.require_parameters. Combined with a hard
    // single-provider pin + allow_fallbacks:false, it filters to endpoints whose declared
    // supported_parameters enumerate EVERY sent field (tools, usage accounting) — and that
    // metadata lags reality, so it 404s ("No endpoints found that can handle the requested
    // parameters") even on providers that do support tools. The real guard against a
    // provider silently dropping tools is mechanical and downstream: verify_access.py flags
    // any seat that claims a directly-read source with an empty tool log.

    const body: Record<string, unknown> = {
      model: spec.family,
      messages,
      temperature: opts.temperature,
      // Ask for the authoritative cost inline rather than inferring it from a price list.
      usage: { include: true },
      provider,
    };
    if (opts.tools?.length) {
      body.tools = opts.tools;
    }

    const r = await this.request<{
      id: string;
      model: string;
      choices: {
        message?: { content?: string; tool_calls?: ToolCallRaw[] };
        finish_reason?: string;
      }[];
      usage?: ChatUsage;
    }>('/chat/completions', { method: 'POST', body: JSON.stringify(body) });

    const choice = r.choices?.[0];
    return {
      text: choice?.message?.content ?? '',
      generationId: r.id,
      model: r.model,
      usage: r.usage,
      finishReason: choice?.finish_reason,
      toolCalls: choice?.message?.tool_calls,
    };
  }

  /**
   * Fail at config time if any model cannot use tools.
   *
   * Loud beats silent, and this failure is otherwise very quiet: a model without tool
   * support does not error, it answers from memory. Its objections would look like
   * everyone else's and be ungrounded, and the cross-model contrast would be measuring
   * tool access while reporting it as model lineage.
   */
  async assertToolSupport(specs: ModelSpec[]): Promise<void> {
    const all = await this.models();
    const bad: string[] = [];
    for (const s of specs) {
      const info = all.find((m) => m.id === s.family);
      if (!info) {
        bad.push(`${s.family} (not found)`);
      } else if (info.supported_parameters && !info.supported_parameters.includes('tools')) {
        bad.push(`${s.family} (no tool support)`);
      }
    }
    if (bad.length) {
      throw new Error(
        `these models cannot use the search tools: ${bad.join(', ')}. ` +
          `A seat that can search and one that cannot are running different protocols, so a ` +
          `run mixing them measures tool access and calls it model lineage. Either drop them ` +
          `or set "tools": false for the whole run.`
      );
    }
  }

  /**
   * Which provider actually served a generation, and what it really cost.
   *
   * The record is written asynchronously upstream, so a request immediately after the
   * completion can 404. Retry briefly. Returns null rather than throwing: losing
   * provenance should degrade the row, not lose the cell we already paid for.
   */
  async generation(id: string, attempts = 4): Promise<GenerationResult> {
    let lastError = 'exhausted retries with no response body';
    for (let i = 0; i < attempts; i++) {
      try {
        const r = await this.request<{ data: GenerationInfo }>(
          `/generation?id=${encodeURIComponent(id)}`
        );
        if (r.data) {
          // A 200 that simply omits provider_name is a DIFFERENT failure from an
          // unreachable endpoint, and the two need different fixes. Say which.
          if (!r.data.provider_name) {
            return { info: r.data, error: 'lookup ok but response omitted provider_name' };
          }
          return { info: r.data, error: null };
        }
        lastError = 'response had no data field';
      } catch (e) {
        if (e instanceof OpenRouterError) {
          lastError = `HTTP ${e.status}: ${e.message}`.slice(0, 200);
          if (e.fatal && e.status !== 404) {
            return { info: null, error: lastError };
          }
        } else {
          lastError = `${(e as Error).message}`.slice(0, 200);
        }
      }
      await new Promise((r) => setTimeout(r, 400 * Math.pow(2, i)));
    }
    return { info: null, error: lastError };
  }
}

/**
 * Rough token estimate for pre-flight guards and cost projection.
 *
 * ~4 chars/token, which is wrong for every model and close enough for both jobs it has:
 * refusing a document that obviously will not fit, and printing a projected spend with
 * the right number of digits before the decimal point. Actual counts come back in
 * `usage` and are what the ledger records — this is never used as a measurement.
 */
export function estimateTokens(text: string): number {
  return Math.ceil(text.length / 4);
}

export function projectCostUsd(
  info: ModelInfo | undefined,
  inputTokens: number,
  outputTokens: number
): number | null {
  const p = Number(info?.pricing?.prompt);
  const c = Number(info?.pricing?.completion);
  if (!Number.isFinite(p) || !Number.isFinite(c)) {
    return null;
  }
  return inputTokens * p + outputTokens * c;
}

export function contextLimit(info: ModelInfo | undefined): number | null {
  return info?.top_provider?.context_length ?? info?.context_length ?? null;
}
