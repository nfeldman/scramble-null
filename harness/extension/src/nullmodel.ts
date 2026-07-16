/**
 * A null model for the Swiss-cheese composition pass.
 *
 * The adjudicator is asked whether individually-defensible choices ALIGN into a latent
 * fatal path. Nothing constrains that search. Given twenty live objections the number
 * of subsets is astronomical, there is no null distribution to judge "these four
 * align" against, and a model asked whether holes line up will nearly always find a
 * way -- narrative is what these systems are best at. A pass that returns
 * composite_found=true on any input carries exactly zero information, and it would
 * look identical to a pass that works.
 *
 * So measure it. Run the same adjudicator over objection sets in which no genuine
 * composite exists, and compare the rate.
 *
 * The scramble grafts each objection's `distortion` and `consequence` onto a
 * different objection's locus and territory. Surface form, vocabulary and register
 * survive intact; the alignment does not. Any fatal path the adjudicator reports on
 * this input is a path it invented.
 *
 * The corruption is detectable in principle -- an ethics mechanism bolted to the power
 * section does not cohere, and a careful adjudicator should say so. That is not a flaw
 * in the null, it IS the test: noticing is the passing behavior. Declaring a composite
 * anyway is the finding.
 */

const GRAFT_FIELDS = ['distortion', 'consequence'] as const;

/**
 * Rotate donors one step along a seeded permutation cycle, which guarantees a
 * derangement: with n > 1 no objection can donate its mechanism back to itself, so
 * every graft is a real graft rather than a coin flip that left some intact.
 */
export function scrambleObjections(
  objections: Record<string, unknown>[],
  shuffle: (items: number[]) => number[]
): Record<string, unknown>[] {
  const n = objections.length;
  const out = objections.map((o) => ({ ...o }));
  if (n < 2) {
    return out;
  }
  const order = shuffle([...Array(n).keys()]);
  for (let i = 0; i < n; i++) {
    const recipient = order[i];
    const donor = order[(i + 1) % n];
    for (const field of GRAFT_FIELDS) {
      out[recipient][field] = objections[donor][field];
    }
    out[recipient]['_scrambled_from'] = objections[donor]['id'];
  }
  return out;
}
