import * as fs from 'fs/promises';
import * as path from 'path';

/**
 * One row per (seat x model x replicate) cell. Append-only: a row is never
 * rewritten, so the ledger is the audit trail as well as the data.
 */
export interface CellRecord {
  schema_version: 1;
  run_id: string;
  /** seat::family::rN — stable across runs. */
  cell_id: string;
  /**
   * SHA over (study doc + seat prompt + envelope). Cells whose content_key differs
   * came from different inputs and must never be pooled as replicates of each other.
   */
  content_key: string;
  seat: string;
  seat_kind: string;
  replicate: number;
  model_family: string;
  model_id: string;
  model_version: string;
  max_input_tokens: number;
  input_tokens: number;
  temperature: number;
  prompt_sha: string;
  doc_sha: string;
  envelope_sha: string;
  /** Order the upstream objections were presented in, when this seat consumes them. */
  input_order?: string[];
  started_at: string;
  ended_at: string;
  duration_ms: number;
  ok: boolean;
  error?: string;
  error_code?: string;
  repairs: number;
  raw_text: string;
  output_chars: number;
  parsed?: unknown;
  validation_errors?: string[];
  lint_flags?: string[];
}

export class Ledger {
  private constructor(
    private readonly file: string,
    private readonly rows: CellRecord[]
  ) {}

  static async open(dir: string, name = 'cells.jsonl'): Promise<Ledger> {
    await fs.mkdir(dir, { recursive: true });
    const file = path.join(dir, name);
    let rows: CellRecord[] = [];
    try {
      const text = await fs.readFile(file, 'utf8');
      rows = text
        .split('\n')
        .filter((l) => l.trim() !== '')
        .map((l, i) => {
          try {
            return JSON.parse(l) as CellRecord;
          } catch {
            throw new Error(`${file}:${i + 1} is not valid JSON — refusing to append to a corrupt ledger`);
          }
        });
    } catch (e) {
      if ((e as NodeJS.ErrnoException).code !== 'ENOENT') {
        throw e;
      }
    }
    return new Ledger(file, rows);
  }

  get path(): string {
    return this.file;
  }

  all(): readonly CellRecord[] {
    return this.rows;
  }

  /** Successful cells only — a failed cell is retried on resume. */
  isDone(cellId: string, contentKey: string): boolean {
    return this.rows.some((r) => r.cell_id === cellId && r.content_key === contentKey && r.ok);
  }

  /** Successful rows for a given seat/model/replicate slice. */
  slice(opts: { seat?: string; family?: string; replicate?: number; contentKey?: string }): CellRecord[] {
    return this.rows.filter(
      (r) =>
        r.ok &&
        (opts.seat === undefined || r.seat === opts.seat) &&
        (opts.family === undefined || r.model_family === opts.family) &&
        (opts.replicate === undefined || r.replicate === opts.replicate) &&
        (opts.contentKey === undefined || r.content_key === opts.contentKey)
    );
  }

  async append(rec: CellRecord): Promise<void> {
    await fs.appendFile(this.file, JSON.stringify(rec) + '\n', 'utf8');
    this.rows.push(rec);
  }
}

/**
 * The run manifest. Written once per invocation next to the ledger so an analysis
 * six months later can tell exactly what produced these rows.
 */
export interface Manifest {
  run_id: string;
  started_at: string;
  stage: string;
  prompt_file: string;
  prompt_file_sha: string;
  study_document: string;
  doc_sha: string;
  seats: string[];
  models: string[];
  replicates: number;
  temperature: number;
  concurrency: number;
  discovered_models: string[];
  extension_version: string;
}

export async function writeManifest(dir: string, m: Manifest): Promise<void> {
  await fs.mkdir(dir, { recursive: true });
  await fs.appendFile(path.join(dir, 'manifests.jsonl'), JSON.stringify(m) + '\n', 'utf8');
}
