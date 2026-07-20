/**
 * Provider-agnostic orchestration: what to run, in what order, with what withheld.
 *
 * Nothing here knows whether the model is reached through VS Code's Copilot API or
 * OpenRouter's HTTP endpoint, and that is deliberate. The planning, the blinding
 * projection, the seeded order permutation and the null-model scramble are the parts
 * that decide what the experiment *is*; they must be byte-identical across providers or
 * a cross-provider comparison measures the harness instead of the models.
 */

import { CellRecord, Ledger } from './store';
import { SeatPrompt, GENERATOR_SEATS, ADJUDICATOR_NULL, promptSeatFor } from './prompts';
import { envelopeFor, seatKind } from './schema';
import { scrambleObjections } from './nullmodel';
import { sha256, shortSha } from './util';

export type Stage = 'precedence' | 'panelists' | 'null-arguer' | 'adjudicator' | 'swiss-cheese-null';

export interface RunConfig {
  /** A shared precedence conspectus handed to every arm; skips the precedence stage. */
  precedenceFixture?: unknown;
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
  if (cfg.stage === 'precedence' && cfg.precedenceFixture !== undefined) {
    throw new Error(
      'A shared precedence conspectus is configured, so the precedence stage must not run — ' +
        'running it would produce cells nothing reads and pay for them. Remove ' +
        '"precedenceFixture" from the config to run the stage instead.'
    );
  }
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
/**
 * Assemble the upstream context a downstream seat consumes.
 *
 * `precedenceFixture`, when supplied, replaces the per-(model,replicate) precedence cell
 * with ONE shared conspectus given to every arm. That is a deliberate design choice, not
 * just a saving: it removes precedence variability as a confound, so downstream
 * differences are attributable to the seats rather than to 40 independently-drifting
 * conspectuses. The cost is that "does precedence vary by model" stops being measured.
 */
export function assembleUpstream(
  cell: Cell,
  ledger: Ledger,
  precedenceFixture?: unknown
): { text: string; order: string[] } {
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
    // Guard against pooling panelists that reviewed DIFFERENT study documents — the real
    // hazard when a fixed-path ledger is reused across a doc edit. Key on doc_sha, NOT
    // content_key: content_key bundles each seat's own prompt, so the six panelist seats
    // legitimately have six different content_keys, and pooling them is exactly the
    // intended behaviour. (An earlier version keyed this on content_key and wrongly
    // rejected every multi-seat assembly.)
    const docs = new Set(panelRows.map((r) => r.doc_sha));
    if (docs.size > 1) {
      throw new Error(
        `Panelist rows for ${cell.family} replicate ${cell.replicate} span ${docs.size} study-document ` +
          `versions (doc_sha ${[...docs].join(', ')}). These reviewed different documents and must not be ` +
          `pooled. Use a fresh outputDir per document version.`
      );
    }
    // Qualify every objection id with its source seat. Models routinely copy the
    // envelope's literal example ("P1-1") instead of substituting their own seat, so a
    // pooled set can contain 40 objections wearing 9 names — and then the Null-Arguer
    // cannot address them one-to-one, and the adjudicator's live[].objection_id (and the
    // authority gate that maps id -> confidence) silently resolve to the WRONG objection.
    // Enforce uniqueness structurally here rather than asking the model to be careful.
    let objections: Record<string, unknown>[] = panelRows.flatMap((r) =>
      objectionsOf(r).map((o) => {
        const rec = o as Record<string, unknown>;
        return { ...rec, id: `${r.seat}::${rec['id'] ?? '?'}` };
      })
    );
    objections = seededShuffle(objections, cell.cellId);

    if (cell.seat === ADJUDICATOR_NULL) {
      // Graft mechanisms across loci. Ids are untouched, so the null-arguer's
      // dispositions still key correctly onto them -- only the alignment is destroyed.
      objections = scrambleObjections(
        objections,
        (idx) => seededShuffle(idx, cell.cellId + '::scramble')
      );
    }

    const order = objections.map((o) => String((o as Record<string, unknown>)['id'] ?? '?'));

    let precedence: unknown;
    if (precedenceFixture !== undefined) {
      precedence = precedenceFixture;
    } else {
      const precedenceRows = ledger.slice({
        seat: 'precedence',
        family: cell.family,
        replicate: cell.replicate,
      });
      precedence = precedenceRows[0]?.parsed;
    }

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

// --- lint -------------------------------------------------------------------

const LINT_WORDS = /\b(fatal|blocking|disqualifying)\b/i;

export function lint(seat: string, parsed: unknown): string[] {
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
