#!/usr/bin/env node
/**
 * Standalone OpenRouter runner. No editor, no extension, no consent dialog.
 *
 *   export OPENROUTER_API_KEY=sk-or-...
 *   node out/cli.js --config panel.config.json --stage panelists --dry-run
 *   node out/cli.js --config panel.config.json --stage panelists
 *   node out/cli.js --models
 *
 * This is the primary path. The VS Code extension stays because a Copilot subscription
 * is flat-rate and handy for interactive spot checks, but its LM API is rate-limited and
 * documented as not-for-batch, and a 300-cell fan-out is batch by any reading.
 *
 * Everything that decides what the experiment IS — planning, blinding, order
 * permutation, the null-model scramble, the schema — lives in plan.ts/schema.ts and is
 * shared byte-for-byte with the Copilot path. Only the transport differs. That is the
 * point: a cross-provider comparison must not also be a cross-harness comparison.
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { parseSeatPrompts, promptSeatFor, ALL_SEATS } from './prompts';
import { Cell, RunConfig, Stage, assembleUpstream, assembleAdjudicationContext, lint, planCells } from './plan';
import { envelopeFor, seatKind, validate } from './schema';
import { checkAdjudication, isAuthorityViolation, repairAdjudication, repairInstruction } from './gate';
import { CellRecord, Ledger, writeManifest } from './store';
import {
  ChatMessage,
  ModelSpec,
  OpenRouter,
  OpenRouterError,
  contextLimit,
  estimateTokens,
  projectCostUsd,
} from './openrouter';
import { ToolBox, toolsForSeat } from './tools';
import { extractJson, pool, sha256, sleep } from './util';

interface Config {
  studyDocument: string;
  promptFile: string;
  outputDir: string;
  seats?: string[];
  replicates: number;
  temperature: number;
  concurrency: number;
  maxRepairs: number;
  /** Only used to project spend in --dry-run. */
  expectedOutputTokens?: number;
  /** Path (relative to this config) to a shared precedence conspectus JSON. When set,
   *  the precedence stage is skipped and every arm receives this one conspectus. */
  precedenceFixture?: string;
  /** Give the investigating seats search tools. Default true. */
  tools?: boolean;
  /** Cap on tool round-trips per cell. Default 12. */
  maxToolRounds?: number;
  /**
   * REQUIRED, no default. How much latency this run can tolerate.
   *
   * "batch"       — submit through the provider Batch API at ~50% of list price.
   *                 Correct for every offline research run; latency up to 24h.
   * "interactive" — synchronous chat/completions at full price. Requires
   *                 `interactiveReason` naming why this run cannot wait.
   *
   * There is deliberately no default. A run that never states its latency class is a
   * run whose author never priced it, and the default would silently be the expensive
   * one. Stating it costs one line; forgetting it doubled the cost of the 2026-07-29
   * confirmatory run ($198.52 at list; ~$99 on batch).
   */
  latencyClass: 'batch' | 'interactive';
  /** Why this run cannot wait for batch. Required when latencyClass is "interactive". */
  interactiveReason?: string;
  /**
   * Circuit breaker: stop dispatching after this many CONSECUTIVE cell failures.
   * Default 15. Consecutive rather than cumulative because transient provider errors are
   * real and recoverable; a streak means the endpoint has stopped serving.
   */
  maxConsecutiveFailures?: number;
  /** Circuit breaker: stop dispatching once recorded spend for this stage exceeds this. */
  maxSpendUsd?: number;
  models: ModelSpec[];
}

const STAGES: Stage[] = ['precedence', 'panelists', 'null-arguer', 'adjudicator', 'swiss-cheese-null'];

function arg(name: string): string | undefined {
  const i = process.argv.indexOf(`--${name}`);
  return i >= 0 ? process.argv[i + 1] : undefined;
}
function flag(name: string): boolean {
  return process.argv.includes(`--${name}`);
}

function usd(n: number | null | undefined): string {
  if (n === null || n === undefined || !Number.isFinite(n)) {
    return '     ?';
  }
  return n < 0.01 ? `$${n.toFixed(5)}` : `$${n.toFixed(2)}`;
}

// --- the single-cell request ------------------------------------------------

async function runCell(
  cell: Cell,
  cfg: RunConfig,
  specs: Map<string, ModelSpec>,
  or: OpenRouter,
  ledger: Ledger,
  opts: { tools: boolean; maxToolRounds: number }
): Promise<CellRecord> {
  const prompt = cfg.prompts.get(promptSeatFor(cell.seat))!;
  const envelope = envelopeFor(cell.seat);
  const spec = specs.get(cell.family)!;
  const started = new Date();
  const t0 = Date.now();

  const base: Record<string, unknown> = {
    schema_version: 1,
    run_id: cfg.runId,
    cell_id: cell.cellId,
    content_key: cell.contentKey,
    seat: cell.seat,
    seat_kind: seatKind(cell.seat),
    replicate: cell.replicate,
    model_family: cell.family,
    model_id: cell.family,
    model_version: '',
    max_input_tokens: 0,
    input_tokens: 0,
    temperature: cfg.temperature,
    prompt_sha: prompt.sha,
    doc_sha: cfg.docSha,
    envelope_sha: sha256(envelope),
    started_at: started.toISOString(),
    runner: 'openrouter',
    provider_pin: spec.providers ?? null,
    quantization_pin: spec.quantizations ?? null,
  };

  // Only the investigating seats get tools: the adjudicator invents no objections and
  // the Null-Arguer argues from the document it was handed. Recorded either way, so the
  // analysis never has to infer whether a seat could search.
  const tools = opts.tools ? toolsForSeat(cell.seat) : undefined;
  const toolbox = new ToolBox();
  base.tools_offered = tools ? tools.map((t) => t.function.name) : [];

  const fail = (err: unknown, code?: string): CellRecord =>
    ({
      ...base,
      ok: false,
      error: err instanceof Error ? err.message : String(err),
      error_code: code,
      ended_at: new Date().toISOString(),
      duration_ms: Date.now() - t0,
      raw_text: '',
      output_chars: 0,
      repairs: 0,
    }) as unknown as CellRecord;

  let upstream: { text: string; order: string[] };
  try {
    upstream = assembleUpstream(cell, ledger, cfg.precedenceFixture);
  } catch (e) {
    return fail(e);
  }
  if (upstream.order.length) {
    base.input_order = upstream.order;
  }

  const userText = `STUDY DOCUMENT\n\n${cfg.studyDoc}${upstream.text}\n\n---\n\n${prompt.text}\n\n${envelope}`;

  const info = await or.model(cell.family);
  const limit = contextLimit(info);
  const est = estimateTokens(userText);
  base.max_input_tokens = limit ?? 0;
  base.input_tokens = est;
  if (limit && est > limit) {
    // Loud beats silent: a seat that never saw the document cannot be pooled with one
    // that did, and the objection counts would quietly diverge.
    return fail(
      new Error(`input ~${est} tokens exceeds ${cell.family} context ${limit}`),
      'ContextOverflow'
    );
  }

  const messages: ChatMessage[] = [{ role: 'user', content: userText }];
  let repairs = 0;
  let cost = 0;
  // `sawCost` distinguishes "billed zero" (BYOK) from "no usage data arrived". Truthiness
  // cannot: both are 0. See the cost_usd assignment below.
  let sawCost = false;
  let cachedTokens = 0;
  let reasoningTokens = 0;

  for (;;) {
    let raw = '';
    let generationId = '';
    let usage: Record<string, unknown> | undefined;

    // Tool loop. Each round is a real request, so cost accrues here and is summed
    // rather than taken from the final call alone.
    let toolRounds = 0;
    for (;;) {
      let attempt = 0;
      let r;
      for (;;) {
        try {
          r = await or.chat(spec, messages, { temperature: cfg.temperature, tools });
          break;
        } catch (e) {
          const fatal = e instanceof OpenRouterError && e.fatal;
          if (fatal || attempt >= 4) {
            return fail(e, e instanceof OpenRouterError ? `HTTP${e.status}` : 'RequestFailed');
          }
          await sleep(2000 * Math.pow(2, attempt) + Math.floor(Math.random() * 500));
          attempt++;
        }
      }
      base.model_id = r.model || cell.family;
      if (typeof r.usage?.cost === 'number') {
        cost += r.usage.cost;
        sawCost = true;
      }
      cachedTokens += r.usage?.prompt_tokens_details?.cached_tokens ?? 0;
      reasoningTokens += r.usage?.completion_tokens_details?.reasoning_tokens ?? 0;

      if (r.toolCalls?.length && toolRounds < opts.maxToolRounds) {
        toolRounds++;
        messages.push({ role: 'assistant', content: r.text || null, tool_calls: r.toolCalls });
        for (const tc of r.toolCalls) {
          let args: unknown = {};
          try {
            args = JSON.parse(tc.function.arguments || '{}');
          } catch {
            /* hand the malformed call back as a tool error rather than dying */
          }
          const content = await toolbox.execute(tc.function.name, args);
          messages.push({ role: 'tool', tool_call_id: tc.id, name: tc.function.name, content });
        }
        continue;
      }

      if (r.toolCalls?.length) {
        // Out of rounds. Tell the seat plainly, then force ONE final tools-free turn and
        // break unconditionally. The previous version set maxToolRounds:-1 and `continue`d
        // with `tools` still offered — if the model called a tool again on its wrap-up
        // turn (common; "finish now" is a soft instruction), neither branch's guard could
        // fire and the cell looped forever, one paid completion per iteration. Termination
        // must not depend on the model choosing not to call a tool.
        messages.push({ role: 'assistant', content: r.text || null, tool_calls: r.toolCalls });
        for (const tc of r.toolCalls) {
          messages.push({
            role: 'tool',
            tool_call_id: tc.id,
            name: tc.function.name,
            content: `TOOL BUDGET EXHAUSTED (${opts.maxToolRounds} rounds). No further searches are possible. Answer now from what you have; mark anything you could not ground as needs-verify with the query that would settle it.`,
          });
        }
        let finalRes;
        try {
          finalRes = await or.chat(spec, messages, { temperature: cfg.temperature });
        } catch (e) {
          return fail(e, e instanceof OpenRouterError ? `HTTP${e.status}` : 'RequestFailed');
        }
        if (typeof finalRes.usage?.cost === 'number') {
          cost += finalRes.usage.cost;
          sawCost = true;
        }
        cachedTokens += finalRes.usage?.prompt_tokens_details?.cached_tokens ?? 0;
        reasoningTokens += finalRes.usage?.completion_tokens_details?.reasoning_tokens ?? 0;
        base.model_id = finalRes.model || cell.family;
        raw = finalRes.text;
        generationId = finalRes.generationId;
        usage = finalRes.usage as unknown as Record<string, unknown>;
        break;
      }

      raw = r.text;
      generationId = r.generationId;
      usage = r.usage as unknown as Record<string, unknown>;
      break;
    }
    base.tool_rounds = toolRounds;
    base.tool_log = toolbox.log;

    // Provenance. Costs a call; without it a provider swap looks like sampling noise.
    const genResult = generationId
      ? await or.generation(generationId)
      : { info: null, error: 'completion returned no generation id' };
    const gen = genResult.info;
    base.generation_id = generationId;
    base.provider_name = gen?.provider_name ?? null;
    // Why provenance is missing, recorded on the row. Without it a systematic outage and
    // ordinary flakiness are the same null, and diagnosing costs another paid run.
    base.provenance_error = genResult.error;
    // Sum across the tool loop, not just the last call.
    //
    // Keyed on `sawCost`, NOT on truthiness. A genuine zero is a real observation, not a
    // missing value: BYOK routes bill the user's own provider account and report cost 0
    // through OpenRouter, and the previous `cost || ... || null` coalesced that to null —
    // whereupon export_ledger.py, which skips non-float cost_usd, would drop an entire arm
    // out of the released MANIFEST's total_spend_usd. A run whose largest arm silently
    // reports nothing is worse than one that reports $0.00 and says why.
    base.cost_usd = sawCost ? cost : gen?.total_cost ?? null;
    base.billing_mode = sawCost && cost === 0 ? 'byok_or_free' : sawCost ? 'metered' : 'unknown';
    base.native_prompt_tokens = gen?.native_tokens_prompt ?? usage?.['prompt_tokens'] ?? null;
    base.native_completion_tokens =
      gen?.native_tokens_completion ?? usage?.['completion_tokens'] ?? null;
    // Prefix-cache hits and reasoning tokens, both otherwise invisible. native_* is known to
    // undercount real billing (2.48x on the 2026-07-29 deepseek cells, even at
    // tool_rounds==0), so cost_usd stays the authoritative figure and these two are for
    // diagnosis: without cached_prompt_tokens a run cannot tell a cheap run from a lucky
    // one, or measure whether cell ordering improved the prefix-cache hit rate.
    base.cached_prompt_tokens = cachedTokens;
    base.reasoning_tokens = reasoningTokens;

    const jsonText = extractJson(raw);
    let parsed: unknown = null;
    let errs: string[];
    if (jsonText === null) {
      errs = ['root: no JSON object found in the response'];
    } else {
      try {
        parsed = JSON.parse(jsonText);
        errs = validate(cell.seat, parsed);
        // The authority gate: once the shape is valid, an adjudicator's dispositions and
        // verdict must be admissible given the upstream ledger. Enforced here, at the write
        // point, so an inadmissible adjudication is retried and then rejected — never
        // recorded and counted after the fact. Same rule as adjudicate.py; pinned by gate.test.ts.
        if (errs.length === 0 && seatKind(cell.seat) === 'adjudicator') {
          try {
            const ctx = assembleAdjudicationContext(cell, ledger, cfg.precedenceFixture);
            errs = checkAdjudication(parsed, ctx);
          } catch (e) {
            errs = [`authority-gate: could not assemble ledger context — ${(e as Error).message}`];
          }
        }
      } catch (e) {
        errs = [`root: JSON.parse failed — ${(e as Error).message}`];
      }
    }

    if (errs.length === 0) {
      return {
        ...base,
        ok: true,
        ended_at: new Date().toISOString(),
        duration_ms: Date.now() - t0,
        raw_text: raw,
        output_chars: raw.length,
        repairs,
        parsed,
        lint_flags: lint(cell.seat, parsed),
      } as unknown as CellRecord;
    }

    if (repairs >= cfg.maxRepairs) {
      const gate = isAuthorityViolation(errs);
      // Last resort for a stubbornly non-compliant adjudicator: rather than lose the paid
      // cell, mechanically cap the over-claim to what the ledger admits. Only for authority
      // violations (a schema-invalid shape cannot be coerced), and only if the coercion
      // yields a fully admissible result — any residual (unknown id, missing objection) still
      // fails. The coercions are recorded on the row; raw_text keeps the model's original.
      if (gate && parsed !== null && seatKind(cell.seat) === 'adjudicator') {
        try {
          const ctx = assembleAdjudicationContext(cell, ledger, cfg.precedenceFixture);
          const { repaired, repairs: gateRepairs } = repairAdjudication(parsed, ctx);
          if (gateRepairs.length > 0 && checkAdjudication(repaired, ctx).length === 0) {
            return {
              ...base,
              ok: true,
              ended_at: new Date().toISOString(),
              duration_ms: Date.now() - t0,
              raw_text: raw,
              output_chars: raw.length,
              repairs,
              parsed: repaired,
              gate_repairs: gateRepairs,
              lint_flags: lint(cell.seat, repaired),
            } as unknown as CellRecord;
          }
        } catch {
          /* fall through to failure below */
        }
      }
      return {
        ...base,
        ok: false,
        error: `${gate ? 'authority gate' : 'schema validation'} failed after ${repairs} repair(s)`,
        error_code: gate ? 'AuthorityViolation' : 'SchemaInvalid',
        ended_at: new Date().toISOString(),
        duration_ms: Date.now() - t0,
        raw_text: raw,
        output_chars: raw.length,
        repairs,
        validation_errors: errs,
      } as unknown as CellRecord;
    }

    repairs++;
    messages.push({ role: 'assistant', content: raw });
    messages.push({ role: 'user', content: repairInstruction(errs) });
  }
}

// --- commands ---------------------------------------------------------------

async function listModels(or: OpenRouter): Promise<void> {
  const models = await or.models();
  models.sort((a, b) => a.id.localeCompare(b.id));
  console.log(`${models.length} models reachable with this key\n`);
  console.log(`  ${'slug'.padEnd(48)} ${'ctx'.padStart(8)} ${'$/Mtok in'.padStart(11)} ${'$/Mtok out'.padStart(11)}`);
  for (const m of models) {
    const p = Number(m.pricing?.prompt);
    const c = Number(m.pricing?.completion);
    console.log(
      `  ${m.id.padEnd(48)} ${String(contextLimit(m) ?? '?').padStart(8)} ` +
        `${(Number.isFinite(p) ? (p * 1e6).toFixed(2) : '?').padStart(11)} ` +
        `${(Number.isFinite(c) ? (c * 1e6).toFixed(2) : '?').padStart(11)}`
    );
  }
  console.log(
    `\nPick families from DIFFERENT vendors, or the cross-model contrast measures nothing.\n` +
      `Lineage is not vendor: distilled models correlate with what they distilled from, so\n` +
      `treat the monoculture diagnostic as the measurement and the vendor label as a guess.`
  );
}

async function main(): Promise<number> {
  const or = new OpenRouter(process.env.OPENROUTER_API_KEY ?? '');

  if (flag('models')) {
    await listModels(or);
    return 0;
  }

  const configPath = arg('config');
  const stage = arg('stage') as Stage | undefined;
  if (!configPath || !stage) {
    console.error('usage: cli.js --config <file> --stage <stage> [--dry-run]');
    console.error(`       cli.js --models`);
    console.error(`stages: ${STAGES.join(' | ')}`);
    return 2;
  }
  if (!STAGES.includes(stage)) {
    console.error(`unknown stage "${stage}"; expected ${STAGES.join(' | ')}`);
    return 2;
  }

  const root = path.dirname(path.resolve(configPath));
  const cfgRaw = JSON.parse(await fs.readFile(configPath, 'utf8')) as Config;
  const resolve = (p: string) => (path.isAbsolute(p) ? p : path.resolve(root, p));

  const promptMd = await fs.readFile(resolve(cfgRaw.promptFile), 'utf8');
  const studyDoc = await fs.readFile(resolve(cfgRaw.studyDocument), 'utf8');
  const prompts = parseSeatPrompts(promptMd);
  const missing = ALL_SEATS.filter((s) => !prompts.has(s));
  if (missing.length) {
    console.error(`WARNING: no frozen prompt parsed for: ${missing.join(', ')}`);
  }

  // --- Config gates. These THROW. A printed warning is not a guard: the 2026-07-29 run
  // printed the unpinned-provider warning below, proceeded, routed deepseek to the cheapest
  // fp8 endpoint (Baidu, a shared pool), and lost 372 cells to tpm_rate_limit_exceeded.
  // The rule was already written down in prose in three places. Prose did not stop it.
  const configErrors: string[] = [];

  const specs = new Map(cfgRaw.models.map((m) => [m.family, m]));
  const unpinned = cfgRaw.models.filter((m) => !m.providers?.length);
  if (unpinned.length) {
    configErrors.push(
      `${unpinned.map((m) => m.family).join(', ')} have no "providers" pin. OpenRouter routes ` +
        `by price, so replicates land on different providers at different quantizations and ` +
        `nothing in the output says so. Worse, the cheapest endpoint is usually a shared pool: ` +
        `this is exactly how the confirmatory run lost its discriminator arm. Run --models, ` +
        `then pin an explicit provider (e.g. "providers": ["streamlake/fp8"]).`
    );
  }

  if (cfgRaw.latencyClass === undefined) {
    configErrors.push(
      `"latencyClass" is required and has no default. Set "batch" for any offline run ` +
        `(~50% of list price, latency up to 24h), or "interactive" plus an "interactiveReason" ` +
        `if this run genuinely cannot wait. Omitting it is how a run gets priced at list ` +
        `without anyone deciding to pay list.`
    );
  } else if (!['batch', 'interactive'].includes(cfgRaw.latencyClass)) {
    configErrors.push(`"latencyClass" must be "batch" or "interactive", got ${JSON.stringify(cfgRaw.latencyClass)}.`);
  } else if (cfgRaw.latencyClass === 'interactive' && !cfgRaw.interactiveReason?.trim()) {
    configErrors.push(
      `"latencyClass":"interactive" requires "interactiveReason" — one line naming why this ` +
        `run cannot wait for batch. Paying double is a decision; it should be written down ` +
        `next to the run that made it.`
    );
  }

  if (configErrors.length) {
    console.error(`\nREFUSING TO RUN — ${configErrors.length} config problem(s):\n`);
    configErrors.forEach((e, i) => console.error(`  ${i + 1}. ${e}\n`));
    return 2;
  }
  if (cfgRaw.latencyClass === 'interactive') {
    console.error(`  latency:    interactive at list price — ${cfgRaw.interactiveReason}`);
  }

  // A shared precedence conspectus, if configured: one conspectus for every arm instead
  // of a per-(model,replicate) precedence cell. Removes precedence drift as a confound
  // and takes the precedence stage out of the paid run entirely.
  let precedenceFixture: unknown;
  if (cfgRaw.precedenceFixture) {
    const fp = resolve(cfgRaw.precedenceFixture);
    try {
      precedenceFixture = JSON.parse(await fs.readFile(fp, 'utf8'));
    } catch (e) {
      console.error(`precedenceFixture unreadable at ${fp}: ${(e as Error).message}`);
      return 1;
    }
    console.log(`  precedence: SHARED conspectus from ${cfgRaw.precedenceFixture} (stage skipped)`);
  }

  const runId = new Date().toISOString().replace(/[:.]/g, '-');
  const cfg: RunConfig = {
    stage,
    seats: cfgRaw.seats ?? ['P1', 'P2', 'P3', 'P4', 'P5', 'P6'],
    models: cfgRaw.models.map((m) => m.family),
    replicates: cfgRaw.replicates,
    temperature: cfgRaw.temperature,
    concurrency: cfgRaw.concurrency,
    maxRepairs: cfgRaw.maxRepairs,
    studyDoc,
    docSha: sha256(studyDoc),
    prompts,
    runId,
    precedenceFixture,
  };

  const outDir = resolve(cfgRaw.outputDir);
  const ledger = await Ledger.open(outDir);
  const planned = planCells(cfg);
  const todo = planned.filter((c) => !ledger.isDone(c.cellId, c.contentKey));

  console.log(`\n=== ${stage} | run ${runId} ===`);
  console.log(`  study doc:  ${cfgRaw.studyDocument} (sha ${cfg.docSha.slice(0, 12)})`);
  console.log(`  prompts:    ${cfgRaw.promptFile} (${prompts.size} seats)`);
  console.log(`  models:     ${cfg.models.join(', ')}`);
  console.log(`  cells:      ${planned.length} planned, ${planned.length - todo.length} done, ${todo.length} to run`);
  console.log(`  ledger:     ${ledger.path}`);

  if (flag('dry-run')) {
    const expectedOut = cfgRaw.expectedOutputTokens ?? 8000;
    let total = 0;
    let unknown = 0;
    console.log(`\n  projection at ~${expectedOut} output tokens/cell (input is the real assembled prompt\n` +
      `  where upstream exists, estimated at ~4 chars/token):\n`);
    console.log(`  ${'model'.padEnd(44)} ${'cells'.padStart(6)} ${'in~'.padStart(9)} ${'proj.'.padStart(9)}`);
    for (const family of cfg.models) {
      const info = await or.model(family);
      const cells = todo.filter((c) => c.family === family);
      let inTok = 0;
      for (const c of cells) {
        let up = '';
        try {
          up = assembleUpstream(c, ledger).text;
        } catch {
          /* upstream not run yet; input is understated for this stage */
        }
        const p = cfg.prompts.get(promptSeatFor(c.seat));
        inTok += estimateTokens(
          `${cfg.studyDoc}${up}${p?.text ?? ''}${envelopeFor(c.seat)}`
        );
      }
      const proj = projectCostUsd(info, inTok, expectedOut * cells.length);
      if (proj === null) {
        unknown++;
      } else {
        total += proj;
      }
      console.log(
        `  ${family.padEnd(44)} ${String(cells.length).padStart(6)} ${String(inTok).padStart(9)} ${usd(proj).padStart(9)}`
      );
    }
    console.log(`\n  projected total: ${usd(total)}${unknown ? ` (+${unknown} model(s) with unknown pricing)` : ''}`);
    console.log(`  A projection is not a budget: output length is the term you do not control.`);
    return 0;
  }

  if (todo.length === 0) {
    console.log('\nNothing to run — every planned cell is already in the ledger.');
    return 0;
  }

  await writeManifest(outDir, {
    run_id: runId,
    started_at: new Date().toISOString(),
    stage,
    prompt_file: cfgRaw.promptFile,
    prompt_file_sha: sha256(promptMd),
    study_document: cfgRaw.studyDocument,
    doc_sha: cfg.docSha,
    seats: [...new Set(planned.map((c) => c.seat))],
    models: cfg.models,
    replicates: cfg.replicates,
    temperature: cfg.temperature,
    concurrency: cfg.concurrency,
    discovered_models: cfgRaw.models.map(
      (m) => `${m.family}@${(m.providers ?? ['*']).join('|')}`
    ),
    extension_version: 'cli-0.1.0',
  });

  const runOpts = {
    tools: cfgRaw.tools !== false,
    maxToolRounds: cfgRaw.maxToolRounds ?? 12,
  };
  if (runOpts.tools) {
    // Fail here rather than 40 cells in. A model without tool support does not error,
    // it answers from memory, and its ungrounded objections look exactly like everyone
    // else's grounded ones.
    await or.assertToolSupport(cfgRaw.models);
    console.log(`  tools:      on (max ${runOpts.maxToolRounds} rounds; panelists + precedence only)`);
  } else {
    console.log(`  tools:      OFF — every empirical claim will be needs-verify, and the`);
    console.log(`              precedence probe cannot answer the question it is chartered with.`);
  }

  let done = 0;
  let failed = 0;
  let spend = 0;
  // --- circuit breaker state ---
  // CONSECUTIVE, not cumulative. Transient provider errors are real and recoverable — a
  // measured 1-in-2 xhigh call returned finish_reason=error and its retry succeeded — so a
  // breaker that trips on total failures would abort healthy runs. A *streak* is the signal
  // that the endpoint has stopped serving rather than hiccupped.
  const maxConsecutive = cfgRaw.maxConsecutiveFailures ?? 15;
  const maxSpend = cfgRaw.maxSpendUsd;
  let consecutiveFailures = 0;
  let tripped: string | null = null;
  const shouldStop = (): string | null => tripped;

  console.log('');
  await pool(
    todo,
    cfg.concurrency,
    async (cell) => {
      const rec = await runCell(cell, cfg, specs, or, ledger, runOpts);
      await ledger.append(rec);
      done++;
      if (!rec.ok) {
        failed++;
        consecutiveFailures++;
        if (consecutiveFailures >= maxConsecutive && !tripped) {
          tripped = `${consecutiveFailures} consecutive cell failures (limit ${maxConsecutive})`;
        }
      } else {
        consecutiveFailures = 0;
      }
      const cost = (rec as unknown as Record<string, unknown>)['cost_usd'] as number | null;
      if (typeof cost === 'number') {
        spend += cost;
      }
      if (maxSpend !== undefined && spend > maxSpend && !tripped) {
        tripped = `recorded spend ${usd(spend)} exceeded maxSpendUsd ${usd(maxSpend)}`;
      }
      const provider = ((rec as unknown as Record<string, unknown>)['provider_name'] as string) ?? '?';
      console.log(
        `  ${rec.ok ? 'ok  ' : 'FAIL'} [${String(done).padStart(3)}/${todo.length}] ${cell.cellId.padEnd(40)} ` +
          `${String(rec.duration_ms).padStart(6)}ms ${usd(cost).padStart(9)} via ${provider}` +
          `${rec.repairs ? ` repairs=${rec.repairs}` : ''}${rec.ok ? '' : `  ${rec.error_code}: ${rec.error}`}`
      );
    },
    shouldStop
  );

  console.log(`\n${done - failed}/${todo.length} cells ok${failed ? `, ${failed} failed` : ''}. Spend: ${usd(spend)}`);

  if (tripped) {
    const undispatched = todo.length - done;
    console.error(
      `\n!! CIRCUIT BREAKER TRIPPED — ${tripped}.\n` +
        `!! Stopped before dispatching ${undispatched} of ${todo.length} cells. Nothing was spent on them.\n` +
        `!! Cells are resumable: fix the cause, then re-run this stage and only the missing\n` +
        `!! cells are paid for. If the cause is provider throttling, re-pin "providers" to a\n` +
        `!! different endpoint before retrying — retrying the same route will fail the same way.\n`
    );
    return 1;
  }

  // Only rows with real provenance. A cell whose /generation lookup degraded has
  // provider_name null, which would stringify to "null" and raise a FALSE drift alarm
  // (M served by {Anthropic, null}) — or, with two degraded rows, mask a real split.
  const degradedProvenance = ledger.all().filter((r) => r.ok && !(r as unknown as Record<string, unknown>)['provider_name']).length;
  const providers = new Set(
    ledger
      .all()
      .filter((r) => r.ok && (r as unknown as Record<string, unknown>)['provider_name'])
      .map((r) => `${r.model_family}@${(r as unknown as Record<string, unknown>)['provider_name']}`)
  );
  if (degradedProvenance) {
    const okRows = ledger.all().filter((r) => r.ok);
    const reasons = new Map<string, number>();
    for (const r of okRows) {
      const rec = r as unknown as Record<string, unknown>;
      if (rec['provider_name']) continue;
      const why = (rec['provenance_error'] as string) ?? 'unknown (row predates provenance_error)';
      reasons.set(why, (reasons.get(why) ?? 0) + 1);
    }
    // 100% is an outage, not degradation, and the wording should not let it read as noise.
    const systematic = degradedProvenance === okRows.length && okRows.length > 0;
    console.log(
      `\n  note: ${degradedProvenance}/${okRows.length} ok cell(s) have no provider provenance; excluded from the drift check.`
    );
    if (systematic) {
      console.log(
        `  !! EVERY ok cell lost provenance — that is a systematic lookup failure, not flakiness.\n` +
          `     Provider drift is unmeasurable for this run: a silent provider/quantization swap\n` +
          `     would be indistinguishable from sampling variance.`
      );
    }
    for (const [why, n] of [...reasons].sort((a, b) => b[1] - a[1]).slice(0, 3)) {
      console.log(`     ${String(n).padStart(4)} x ${why}`);
    }
  }
  const byModel = new Map<string, Set<string>>();
  for (const p of providers) {
    const [m, prov] = p.split('@');
    if (!byModel.has(m)) {
      byModel.set(m, new Set());
    }
    byModel.get(m)!.add(prov);
  }
  for (const [m, provs] of byModel) {
    if (provs.size > 1) {
      console.log(
        `\n  WARNING: ${m} was served by ${provs.size} providers (${[...provs].join(', ')}).\n` +
          `  Those cells are not replicates of each other. Pin "providers" and re-run them.`
      );
    }
  }
  if (failed) {
    console.log('  Re-run the same command to retry failures; successful cells are skipped.');
  }
  return failed ? 1 : 0;
}

main().then(
  (c) => process.exit(c),
  (e) => {
    console.error(`ERROR: ${e instanceof Error ? e.message : e}`);
    process.exit(1);
  }
);
