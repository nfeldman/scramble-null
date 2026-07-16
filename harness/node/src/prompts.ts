import { sha256 } from './util';

export interface SeatPrompt {
  seat: string;
  title: string;
  /** The frozen prompt text, verbatim from the markdown fence. */
  text: string;
  /** SHA of `text` alone, before any envelope is appended. */
  sha: string;
}

const SEAT_HEADING = /^###\s+(P[1-6])\s+[—-]\s+(.+?)\s*$/;
const SECTION_HEADING = /^##\s+(\d+)\.\s+(.+?)\s*$/;
const FENCE = /^```/;

/** Numbered sections whose first fenced block is a seat prompt. */
const SECTION_SEATS: Record<string, string> = {
  '5': 'precedence',
  '6': 'null-arguer',
  '7': 'adjudicator',
};

export const GENERATOR_SEATS = ['P1', 'P2', 'P3', 'P4', 'P5', 'P6'];
export const ALL_SEATS = [...GENERATOR_SEATS, 'precedence', 'null-arguer', 'adjudicator'];

/**
 * The Swiss-cheese null runs the adjudicator verbatim -- same frozen prompt, same
 * envelope -- over scrambled objections. Using a different prompt would confound the
 * null with a prompt change and measure nothing.
 */
export const ADJUDICATOR_NULL = 'adjudicator-null';

export function promptSeatFor(seat: string): string {
  return seat === ADJUDICATOR_NULL ? 'adjudicator' : seat;
}

/**
 * Parse the frozen seat prompts out of the panel markdown.
 *
 * The markdown is the single source of truth: editing a prompt changes its SHA,
 * which changes the cell's content key, which forces a re-run instead of silently
 * pooling replicates drawn from two different prompts.
 */
export function parseSeatPrompts(markdown: string): Map<string, SeatPrompt> {
  const out = new Map<string, SeatPrompt>();
  const lines = markdown.split(/\r?\n/);

  let pending: { seat: string; title: string } | null = null;
  let capturing = false;
  let buf: string[] = [];

  for (const line of lines) {
    if (capturing) {
      if (FENCE.test(line)) {
        if (pending && !out.has(pending.seat)) {
          const text = buf.join('\n').trim();
          out.set(pending.seat, {
            seat: pending.seat,
            title: pending.title,
            text,
            sha: sha256(text),
          });
        }
        capturing = false;
        buf = [];
        pending = null;
        continue;
      }
      buf.push(line);
      continue;
    }

    const seatMatch = SEAT_HEADING.exec(line);
    if (seatMatch) {
      pending = { seat: seatMatch[1], title: seatMatch[2] };
      continue;
    }

    const sectionMatch = SECTION_HEADING.exec(line);
    if (sectionMatch) {
      const seat = SECTION_SEATS[sectionMatch[1]];
      pending = seat ? { seat, title: sectionMatch[2] } : null;
      continue;
    }

    if (pending && FENCE.test(line)) {
      capturing = true;
      buf = [];
    }
  }

  return out;
}
