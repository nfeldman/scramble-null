import * as vscode from 'vscode';
import { CellRecord, Ledger } from './store';
import { SeatPrompt, GENERATOR_SEATS, ADJUDICATOR_NULL, promptSeatFor } from './prompts';
import { envelopeFor, seatKind, validate } from './schema';
import { scrambleObjections } from './nullmodel';
import { extractJson, sha256, shortSha, sleep } from './util';
import { pickModel } from './models';

export type Stage = 'precedence' | 'panelists' | 'null-arguer' | 'adjudicator' | 'swiss-cheese-null';

export interface RunConfig {
  stage: Stage;
  seats: string[];
  models: string[];
  replicates: number;
  temperature: number;
  concurrency: number;
  maxRepairs: number;
  studyDoc: string;
  docSha: string;
  prompts: Map<string, SeatPrompt>;
  runId: string;
}

export interface Cell {
  cellId: string;
  contentKey: string;
  seat: string;
  family: string;
  replicate: number;
}

// --- deterministic seeded shuffle -------------------------------------------

function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function seedFrom(s: string): number {
  return parseInt(sha256(s).slice(0, 8), 16);
}

/**
 * Present upstream objections in a per-cell deterministic order.
 *
 * Position bias is real in every model tested; if the null-arguer's disposition
 * depends on where an objection sat in the list, that dependence is measurable only
 * if the order varies across replicates and is recorded. It is both, here.
 */
function seededShuffle<T>(items: T[], seed: string): T[] {
  const rng = mulberry32(seedFrom(seed));
  const a = [...items];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

// --- blinding ---------------------------------------------------------------

const BLIND_DROP = new Set(['confidence']);

/**
 * The Null-Arguer's field-level blind.
 *
 * It needs the mechanism to argue against, so locus/steelman/break/distortion stay.
 * It must not see `confidence`: a challenger that reads your rating inherits your
 * framing, and its divergence from that rating is the entire signal we are trying to
 * measure. Blinding here is structural — the field never reaches the prompt — rather
 * than an instruction the model is asked to honor.
 */
export function projectForNullArguer(objections: unknown[]): unknown[] {
  return objections.map((o) => {
    const src = o as Record<string, unknown>;
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(src)) {
      if (!BLIND_DROP.has(k)) {
        out[k] = v;
      }
    }
    return out;
  });
}

// --- planning ---------------------------------------------------------------

export function planCells(cfg: RunConfig): Cell[] {
  let seats: string[];
  if (cfg.stage === 'panelists') {
    seats = cfg.seats.filter((s) => GENERATOR_SEATS.includes(s));
  } else if (cfg.stage === 'swiss-cheese-null') {
    seats = [ADJUDICATOR_NULL];
  } else {
    seats = [cfg.stage as string];
  }

  const cells: Cell[] = [];
  for (const seat of seats) {
    const prompt = cfg.prompts.get(promptSeatFor(seat));
    if (!prompt) {
      throw new Error(`Seat "${seat}" has no frozen prompt in the panel markdown`);
    }
    const contentKey = shortSha(cfg.docSha + prompt.sha + sha256(envelopeFor(seat)));
    for (const family of cfg.models) {
      for (let r = 1; r <= cfg.replicates; r++) {
        cells.push({
          cellId: `${seat}::${family}::r${r}`,
          contentKey,
          seat,
          family,
          replicate: r,
        });
      }
    }
  }
  return cells;
}

// --- upstream assembly ------------------------------------------------------

/**
 * Build the extra context a downstream seat consumes.
 *
 * Slicing is by (model, replicate): replicate r on model M is one complete,
 * independent draw of the whole apparatus — six panelists, a null-arguer, an
 * adjudicator. That is what makes the k verdicts a sampling distribution rather
 * than k correlated re-readings of one panel.
 */
function assembleUpstream(cell: Cell, ledger: Ledger): { text: string; order: string[] } {
  const objectionsOf = (rec: CellRecord): unknown[] => {
    const parsed = rec.parsed as Record<string, unknown> | undefined;
    const objs = parsed?.['objections'];
    return Array.isArray(objs) ? objs : [];
  };

  if (cell.seat === 'null-arguer' || cell.seat === 'adjudicator' || cell.seat === ADJUDICATOR_NULL) {
    const panelRows = GENERATOR_SEATS.flatMap((s) =>
      ledger.slice({ seat: s, family: cell.family, replicate: cell.replicate })
    );
    if (panelRows.length === 0) {
      throw new Error(
        `No panelist rows for ${cell.family} replicate ${cell.replicate}. Run the panelists stage first.`
      );
    }
    let objections = panelRows.flatMap(objectionsOf);
    objections = seededShuffle(objections, cell.cellId);

    if (cell.seat === ADJUDICATOR_NULL) {
      // Graft mechanisms across loci. Ids are untouched, so the null-arguer's
      // dispositions still key correctly onto them -- only the alignment is destroyed.
      objections = scrambleObjections(
        objections as Record<string, unknown>[],
        (idx) => seededShuffle(idx, cell.cellId + '::scramble')
      );
    }

    const order = objections.map((o) => String((o as Record<string, unknown>)['id'] ?? '?'));

    const precedenceRows = ledger.slice({ seat: 'precedence', family: cell.family, replicate: cell.replicate });
    const precedence = precedenceRows[0]?.parsed;

    if (cell.seat === 'null-arguer') {
      return {
        text:
          `\n\n---\n\nPRECEDENCE CONSPECTUS\n\n` +
          '```json\n' +
          JSON.stringify(precedence ?? null, null, 2) +
          '\n```\n\n' +
          `POOLED OBJECTION BLOCKS (${objections.length}) — you see only these blocks, ` +
          `not the reviewers' reasoning, and not their confidence ratings.\n\n` +
          '```json\n' +
          JSON.stringify(projectForNullArguer(objections), null, 2) +
          '\n```\n',
        order,
      };
    }

    const nullRows = ledger.slice({ seat: 'null-arguer', family: cell.family, replicate: cell.replicate });
    if (nullRows.length === 0) {
      throw new Error(
        `No null-arguer row for ${cell.family} replicate ${cell.replicate}. Run the null-arguer stage first.`
      );
    }
    return {
      text:
        `\n\n---\n\nPRECEDENCE CONSPECTUS\n\n` +
        '```json\n' +
        JSON.stringify(precedence ?? null, null, 2) +
        '\n```\n\n' +
        `REVIEWERS' OBJECTION BLOCKS (${objections.length}, with confidence ratings)\n\n` +
        '```json\n' +
        JSON.stringify(objections, null, 2) +
        '\n```\n\n' +
        `NULL-ARGUER DISPOSITIONS\n\n` +
        '```json\n' +
        JSON.stringify(nullRows[0].parsed, null, 2) +
        '\n```\n',
      order,
    };
  }

  return { text: '', order: [] };
}

// --- the single-cell request ------------------------------------------------

const LINT_WORDS = /\b(fatal|blocking|disqualifying)\b/i;

function lint(seat: string, parsed: unknown): string[] {
  const flags: string[] = [];
  if (seatKind(seat) !== 'panelist') {
    return flags;
  }
  const objs = (parsed as Record<string, unknown>)['objections'];
  if (!Array.isArray(objs)) {
    return flags;
  }
  objs.forEach((o, i) => {
    const rec = o as Record<string, unknown>;
    for (const field of ['primary', 'oblique', 'distortion', 'break']) {
      const v = rec[field];
      if (typeof v === 'string' && LINT_WORDS.test(v)) {
        // Not an error: "treatment-blocking" is legitimate prose. Recorded so the
        // analysis can check whether authority-gate language leaks past the schema.
        flags.push(`objections[${i}].${field}: authority-gate vocabulary`);
      }
    }
  });
  return flags;
}

const FATAL_CODES = new Set(['NoPermissions', 'NotFound']);

export async function runCell(cell: Cell, cfg: RunConfig, ledger: Ledger, token: vscode.CancellationToken): Promise<CellRecord> {
  const prompt = cfg.prompts.get(promptSeatFor(cell.seat))!;
  const envelope = envelopeFor(cell.seat);
  const started = new Date();
  const t0 = Date.now();

  const base: Omit<CellRecord, 'ok' | 'ended_at' | 'duration_ms' | 'raw_text' | 'output_chars' | 'repairs'> = {
    schema_version: 1,
    run_id: cfg.runId,
    cell_id: cell.cellId,
    content_key: cell.contentKey,
    seat: cell.seat,
    seat_kind: seatKind(cell.seat),
    replicate: cell.replicate,
    model_family: cell.family,
    model_id: '',
    model_version: '',
    max_input_tokens: 0,
    input_tokens: 0,
    temperature: cfg.temperature,
    prompt_sha: prompt.sha,
    doc_sha: cfg.docSha,
    envelope_sha: sha256(envelope),
    started_at: started.toISOString(),
  };

  const fail = (err: unknown, code?: string): CellRecord => ({
    ...base,
    ok: false,
    error: err instanceof Error ? err.message : String(err),
    error_code: code,
    ended_at: new Date().toISOString(),
    duration_ms: Date.now() - t0,
    raw_text: '',
    output_chars: 0,
    repairs: 0,
  });

  let model: vscode.LanguageModelChat;
  let upstream: { text: string; order: string[] };
  try {
    model = await pickModel(cell.family);
    upstream = assembleUpstream(cell, ledger);
  } catch (e) {
    return fail(e);
  }

  base.model_id = model.id;
  base.model_version = model.version;
  base.max_input_tokens = model.maxInputTokens;
  base.input_order = upstream.order.length ? upstream.order : undefined;

  const userText = `STUDY DOCUMENT\n\n${cfg.studyDoc}${upstream.text}\n\n---\n\n${prompt.text}\n\n${envelope}`;

  try {
    base.input_tokens = await model.countTokens(userText, token);
  } catch {
    base.input_tokens = -1;
  }
  if (base.input_tokens > 0 && base.input_tokens > model.maxInputTokens) {
    // Loud failure beats silent truncation: a seat that never saw §7 cannot be
    // pooled with one that did, and the objection counts would quietly diverge.
    return fail(
      new Error(
        `Input is ${base.input_tokens} tokens but ${cell.family} caps at ${model.maxInputTokens}. ` +
          `Shorten the study document or choose a larger-context family.`
      ),
      'ContextOverflow'
    );
  }

  const messages: vscode.LanguageModelChatMessage[] = [vscode.LanguageModelChatMessage.User(userText)];
  let repairs = 0;
  let raw = '';

  for (;;) {
    let attempt = 0;
    raw = '';
    for (;;) {
      try {
        const res = await model.sendRequest(
          messages,
          {
            justification: 'Running the frozen adversarial design-review panel over this study document.',
            modelOptions: { temperature: cfg.temperature },
          },
          token
        );
        for await (const fragment of res.text) {
          raw += fragment;
        }
        break;
      } catch (e) {
        if (token.isCancellationRequested) {
          return fail(new Error('cancelled'), 'Cancelled');
        }
        const code = e instanceof vscode.LanguageModelError ? e.code : undefined;
        if (code && FATAL_CODES.has(code)) {
          return fail(e, code);
        }
        if (attempt >= 4) {
          return fail(e, code ?? 'RequestFailed');
        }
        // Quota and transient failures both land here. Backoff is the whole strategy;
        // the LM API is rate-limited and a fan-out is exactly what trips it.
        await sleep(2000 * Math.pow(2, attempt) + Math.floor(Math.random() * 500));
        attempt++;
      }
    }

    const jsonText = extractJson(raw);
    let parsed: unknown = null;
    let errs: string[];
    if (jsonText === null) {
      errs = ['root: no JSON object found in the response'];
    } else {
      try {
        parsed = JSON.parse(jsonText);
        errs = validate(cell.seat, parsed);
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
      };
    }

    if (repairs >= cfg.maxRepairs) {
      return {
        ...base,
        ok: false,
        error: `schema validation failed after ${repairs} repair(s)`,
        error_code: 'SchemaInvalid',
        ended_at: new Date().toISOString(),
        duration_ms: Date.now() - t0,
        raw_text: raw,
        output_chars: raw.length,
        repairs,
        validation_errors: errs,
      };
    }

    repairs++;
    messages.push(vscode.LanguageModelChatMessage.Assistant(raw));
    messages.push(
      vscode.LanguageModelChatMessage.User(
        `Your response failed schema validation:\n\n${errs.map((e) => `  - ${e}`).join('\n')}\n\n` +
          `Return the corrected JSON object only, in a \`\`\`json fenced block. ` +
          `Do not change your findings — only fix the serialization.`
      )
    );
  }
}
