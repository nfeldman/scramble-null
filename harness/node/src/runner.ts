import * as vscode from 'vscode';
import { CellRecord, Ledger } from './store';
import { promptSeatFor } from './prompts';
import { envelopeFor, seatKind, validate } from './schema';
import { extractJson, sha256, sleep } from './util';
import { pickModel } from './models';
import { Cell, RunConfig, assembleUpstream, assembleAdjudicationContext, lint } from './plan';
import { checkAdjudication, isAuthorityViolation, repairInstruction } from './gate';

export { Stage, Cell, RunConfig, planCells, projectForNullArguer } from './plan';

/**
 * The VS Code + Copilot caller. Kept because a Copilot subscription is flat-rate and
 * useful for interactive spot checks; the OpenRouter CLI in cli.ts is the primary path
 * for real fan-outs, since the LM API is rate-limited and explicitly not for batch use.
 */
// --- the single-cell request ------------------------------------------------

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
        // The authority gate: once the shape is valid, an adjudicator's dispositions and
        // verdict must be admissible given the upstream ledger. Enforced here, at the write
        // point, so an inadmissible adjudication is retried and then rejected — never
        // recorded and counted after the fact (the 146-violation failure the gate exists
        // to prevent). Same rule as analysis/panel_analysis/adjudicate.py; pinned by gate.test.ts.
        if (errs.length === 0 && seatKind(cell.seat) === 'adjudicator') {
          try {
            // Match assembleUpstream above (this path resolves precedence from the ledger).
            const ctx = assembleAdjudicationContext(cell, ledger);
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
      };
    }

    if (repairs >= cfg.maxRepairs) {
      const gate = isAuthorityViolation(errs);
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
      };
    }

    repairs++;
    messages.push(vscode.LanguageModelChatMessage.Assistant(raw));
    messages.push(vscode.LanguageModelChatMessage.User(repairInstruction(errs)));
  }
}
