import * as vscode from 'vscode';
import * as fs from 'fs/promises';
import * as path from 'path';
import { describeModel, discoverModels } from './models';
import { parseSeatPrompts, ALL_SEATS } from './prompts';
import { Cell, RunConfig, Stage, planCells, runCell } from './runner';
import { Ledger, writeManifest } from './store';
import { pool, sha256 } from './util';

let out: vscode.OutputChannel;

function cfg<T>(key: string): T {
  return vscode.workspace.getConfiguration().get<T>(`panel.${key}`) as T;
}

function root(): string {
  const ws = vscode.workspace.workspaceFolders?.[0];
  if (!ws) {
    throw new Error('Open the repo as a workspace folder first.');
  }
  return ws.uri.fsPath;
}

async function readWorkspaceFile(rel: string): Promise<string> {
  const p = path.isAbsolute(rel) ? rel : path.join(root(), rel);
  try {
    return await fs.readFile(p, 'utf8');
  } catch (e) {
    if ((e as NodeJS.ErrnoException).code === 'ENOENT') {
      throw new Error(`Not found: ${p}`);
    }
    throw e;
  }
}

// --- commands ---------------------------------------------------------------

async function cmdDiscoverModels(): Promise<void> {
  const models = await discoverModels();
  out.show(true);
  out.appendLine('');
  out.appendLine(`=== Copilot models available to this subscription (${new Date().toISOString()}) ===`);
  if (models.length === 0) {
    out.appendLine('(none) — is Copilot Chat installed and signed in? The consent dialog must be accepted once.');
  }
  for (const m of models) {
    out.appendLine('  ' + describeModel(m));
  }
  out.appendLine('');
  out.appendLine('Set "panel.models" to the FAMILY column values you want, e.g.:');
  out.appendLine(`  "panel.models": [${models.map((m) => `"${m.family}"`).join(', ')}]`);
  out.appendLine('Pick families from different vendors if you want the cross-model contrast to mean anything.');

  const dir = path.join(root(), cfg<string>('outputDir'));
  await fs.mkdir(dir, { recursive: true });
  await fs.writeFile(
    path.join(dir, 'models-discovered.json'),
    JSON.stringify(
      {
        discovered_at: new Date().toISOString(),
        models: models.map((m) => ({
          id: m.id,
          family: m.family,
          vendor: m.vendor,
          version: m.version,
          name: m.name,
          maxInputTokens: m.maxInputTokens,
        })),
      },
      null,
      2
    ),
    'utf8'
  );
  vscode.window.showInformationMessage(`Found ${models.length} Copilot model(s). See the "Panel Runner" output channel.`);
}

async function cmdRun(): Promise<void> {
  const stage = await vscode.window.showQuickPick(
    [
      { label: 'precedence', detail: 'Run first, cold. Can kill or reframe the trial before the panel convenes.' },
      { label: 'panelists', detail: 'The six seats, in parallel, cold.' },
      { label: 'null-arguer', detail: 'Over the pooled objections. Consumes the panelists stage.' },
      { label: 'adjudicator', detail: 'The only authority. Consumes the null-arguer stage.' },
      {
        label: 'swiss-cheese-null',
        detail: 'Control: the same adjudicator over scrambled objections. Measures whether the composition pass finds fatal paths in noise.',
      },
    ],
    { title: 'Which stage? (the seams are load-bearing — read the ledger between them)', ignoreFocusOut: true }
  );
  if (!stage) {
    return;
  }

  const models = cfg<string[]>('models');
  if (!models || models.length === 0) {
    vscode.window.showErrorMessage(
      'panel.models is empty. Run "Panel: Discover Copilot Models" and set it explicitly — the harness will not pick a model for you.'
    );
    return;
  }

  const promptFile = cfg<string>('promptFile');
  const docFile = cfg<string>('studyDocument');
  const promptMd = await readWorkspaceFile(promptFile);
  const studyDoc = await readWorkspaceFile(docFile);
  const prompts = parseSeatPrompts(promptMd);

  const missing = ALL_SEATS.filter((s) => !prompts.has(s));
  if (missing.length) {
    out.appendLine(`WARNING: no frozen prompt parsed for: ${missing.join(', ')}`);
  }

  const runId = `${new Date().toISOString().replace(/[:.]/g, '-')}`;
  const config: RunConfig = {
    stage: stage.label as Stage,
    seats: cfg<string[]>('seats'),
    models,
    replicates: cfg<number>('replicates'),
    temperature: cfg<number>('temperature'),
    concurrency: cfg<number>('concurrency'),
    maxRepairs: cfg<number>('maxRepairs'),
    studyDoc,
    docSha: sha256(studyDoc),
    prompts,
    runId,
  };

  const dir = path.join(root(), cfg<string>('outputDir'));
  const ledger = await Ledger.open(dir);
  const planned = planCells(config);
  const todo = planned.filter((c) => !ledger.isDone(c.cellId, c.contentKey));
  const skipped = planned.length - todo.length;

  out.show(true);
  out.appendLine('');
  out.appendLine(`=== ${stage.label} | run ${runId} ===`);
  out.appendLine(`  study doc:  ${docFile} (sha ${config.docSha.slice(0, 12)})`);
  out.appendLine(`  prompts:    ${promptFile} (${prompts.size} seats parsed)`);
  out.appendLine(`  models:     ${models.join(', ')}`);
  out.appendLine(`  replicates: ${config.replicates}`);
  out.appendLine(`  cells:      ${planned.length} planned, ${skipped} already done, ${todo.length} to run`);
  out.appendLine(`  ledger:     ${ledger.path}`);

  if (todo.length === 0) {
    vscode.window.showInformationMessage('Nothing to run — every planned cell is already in the ledger.');
    return;
  }

  const discovered = await discoverModels();
  await writeManifest(dir, {
    run_id: runId,
    started_at: new Date().toISOString(),
    stage: stage.label,
    prompt_file: promptFile,
    prompt_file_sha: sha256(promptMd),
    study_document: docFile,
    doc_sha: config.docSha,
    seats: [...new Set(planned.map((c) => c.seat))],
    models,
    replicates: config.replicates,
    temperature: config.temperature,
    concurrency: config.concurrency,
    discovered_models: discovered.map((m) => `${m.family}@${m.version}`),
    extension_version: '0.1.0',
  });

  await vscode.window.withProgress(
    { location: vscode.ProgressLocation.Notification, title: `Panel: ${stage.label}`, cancellable: true },
    async (progress, token) => {
      let done = 0;
      let failed = 0;
      const tick = (c: Cell, ok: boolean) => {
        done++;
        if (!ok) {
          failed++;
        }
        progress.report({
          message: `${done}/${todo.length} cells${failed ? ` (${failed} failed)` : ''} — ${c.cellId}`,
          increment: 100 / todo.length,
        });
      };

      await pool(todo, config.concurrency, async (cell) => {
        if (token.isCancellationRequested) {
          return;
        }
        const rec = await runCell(cell, config, ledger, token);
        await ledger.append(rec);
        tick(cell, rec.ok);
        out.appendLine(
          `  ${rec.ok ? 'ok  ' : 'FAIL'} ${cell.cellId.padEnd(34)} ${String(rec.duration_ms).padStart(6)}ms  ` +
            `${rec.output_chars} chars${rec.repairs ? `  repairs=${rec.repairs}` : ''}` +
            `${rec.ok ? '' : `  ${rec.error_code ?? ''}: ${rec.error}`}`
        );
      });

      const msg = `${stage.label}: ${done - failed}/${todo.length} cells ok${failed ? `, ${failed} failed` : ''}.`;
      out.appendLine(msg);
      if (failed) {
        vscode.window.showWarningMessage(msg + ' Re-run the command to retry failures (successful cells are skipped).');
      } else {
        vscode.window.showInformationMessage(msg);
      }
    }
  );
}

async function cmdStatus(): Promise<void> {
  const dir = path.join(root(), cfg<string>('outputDir'));
  const ledger = await Ledger.open(dir);
  const rows = ledger.all();
  out.show(true);
  out.appendLine('');
  out.appendLine(`=== ledger: ${ledger.path} ===`);
  out.appendLine(`  ${rows.length} rows, ${rows.filter((r) => r.ok).length} ok`);

  const keys = new Set(rows.map((r) => r.content_key));
  if (keys.size > 1) {
    out.appendLine(
      `  WARNING: ${keys.size} distinct content keys present. Rows with different keys came from` +
        ` different prompt/document versions and must not be pooled as replicates.`
    );
  }

  const byCell = new Map<string, { ok: number; fail: number }>();
  for (const r of rows) {
    const k = `${r.seat}::${r.model_family}`;
    const e = byCell.get(k) ?? { ok: 0, fail: 0 };
    r.ok ? e.ok++ : e.fail++;
    byCell.set(k, e);
  }
  for (const [k, v] of [...byCell.entries()].sort()) {
    out.appendLine(`  ${k.padEnd(34)} ok=${v.ok} fail=${v.fail}`);
  }
}

// --- activation -------------------------------------------------------------

export function activate(context: vscode.ExtensionContext): void {
  out = vscode.window.createOutputChannel('Panel Runner');
  context.subscriptions.push(out);

  const wrap = (fn: () => Promise<void>) => async () => {
    try {
      await fn();
    } catch (e) {
      const msg = e instanceof Error ? e.message : String(e);
      out.appendLine(`ERROR: ${msg}`);
      vscode.window.showErrorMessage(`Panel: ${msg}`);
    }
  };

  context.subscriptions.push(
    vscode.commands.registerCommand('panel.discoverModels', wrap(cmdDiscoverModels)),
    vscode.commands.registerCommand('panel.run', wrap(cmdRun)),
    vscode.commands.registerCommand('panel.status', wrap(cmdStatus))
  );
}

export function deactivate(): void {
  // no-op
}
