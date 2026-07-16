/**
 * The seats' search tools.
 *
 * The frozen prompts tell P2, P3, P5 and the precedence probe to ground empirical
 * claims or mark needs-verify. Without tools they mark needs-verify for everything, the
 * confidence gate caps every claim at Asserted, and the precedence probe — which the
 * panel calls "the single most important anti-vacuity move in the whole apparatus" —
 * returns an opinion about whether the literature exists. That is the gap this closes.
 *
 * Four tools, mapped to references/sources.md. All free, all keyless, all verified
 * against the live endpoints.
 *
 * Two decisions worth defending.
 *
 * FAERS IS NOT EXPOSED, on purpose. openFDA's adverse-event API is free, keyless, and
 * returns a number for any query you give it — and that number cannot be a rate, because
 * spontaneous reporting has no denominator. P4's whole argument is a rate times an
 * exposure. Handing it a report count invites exactly the fabrication the ladder warns
 * about, with an API behind it to make it look sourced. `search_drug_label` returns
 * trial-derived incidence, which has a denominator, and that is the tool P4 actually
 * needs. If you want the disproportionality signal, add it deliberately and say what it
 * is for.
 *
 * THE LOG IS THE POINT, as much as the results are. Every call is recorded with what it
 * returned, and `fetch_article` records an id as directly-read while `search_literature`
 * records it as snippet-only. That turns two self-reported disciplines into mechanical
 * checks: a seat claiming access:"directly-read" for a paper it never fetched is now
 * caught by `verify_access.py`, and "no prior art found" can be checked against the
 * queries actually issued rather than the ones claimed.
 */

const EPMC = 'https://www.ebi.ac.uk/europepmc/webservices/rest';
const CTGOV = 'https://clinicaltrials.gov/api/v2';
const OPENFDA = 'https://api.fda.gov';

/** Full text runs to ~170k chars; a seat's context does not. */
const MAX_FULLTEXT_CHARS = 30000;
const MAX_ABSTRACT_CHARS = 4000;

export interface ToolLogEntry {
  name: string;
  args: unknown;
  ok: boolean;
  ms: number;
  /** One line for the human reading the ledger. */
  summary: string;
  /** Ids merely listed — abstract or metadata only. */
  snippet_ids?: string[];
  /** Ids whose full text was actually returned. The access-status claim checks against this. */
  directly_read_ids?: string[];
  error?: string;
}

export const TOOL_DEFS = [
  {
    type: 'function' as const,
    function: {
      name: 'search_literature',
      description:
        'Search Europe PMC (~33M biomedical records incl. preprints, MeSH-indexed). Returns ' +
        'titles, DOIs, years, open-access status and abstracts. This returns SNIPPETS: an ' +
        'abstract is not the paper. To read a paper, call fetch_article. Query syntax supports ' +
        'field tags and booleans, e.g. \'methylphenidate AND (PTSD OR "posttraumatic stress")\', ' +
        'AUTH:"Smith J", PUB_YEAR:2020, TITLE:"...". Note that free-text terms expand: "trauma" ' +
        'can match injury literature.',
      parameters: {
        type: 'object',
        properties: {
          query: { type: 'string', description: 'Europe PMC query' },
          limit: { type: 'integer', description: 'max results, 1-25 (default 10)' },
        },
        required: ['query'],
      },
    },
  },
  {
    type: 'function' as const,
    function: {
      name: 'fetch_article',
      description:
        'Read an article. Give a PMCID (e.g. PMC5805662) for full text when open access, or a ' +
        'PMID/DOI for the abstract. Only this counts as directly reading a source; results from ' +
        'search_literature are snippets and must be reported as such. Full text is available ' +
        'only for the open-access subset — if it is not, you get the abstract and should say so ' +
        'rather than implying you read the paper.',
      parameters: {
        type: 'object',
        properties: {
          id: { type: 'string', description: 'PMCID, PMID, or DOI' },
        },
        required: ['id'],
      },
    },
  },
  {
    type: 'function' as const,
    function: {
      name: 'search_trials',
      description:
        'Search ClinicalTrials.gov (registered design, eligibility, endpoints, status, posted ' +
        'results). The primary source for precedence: whether a trial already exists. Caveat ' +
        'worth stating in any conclusion drawn from it — this registry is US-centric and misses ' +
        'most non-US trials, so "not in ClinicalTrials.gov" is a weaker negative than it looks.',
      parameters: {
        type: 'object',
        properties: {
          condition: { type: 'string', description: 'e.g. "ADHD"' },
          intervention: { type: 'string', description: 'e.g. "methylphenidate"' },
          terms: { type: 'string', description: 'other free-text terms, e.g. "crossover moderator"' },
          limit: { type: 'integer', description: 'max results, 1-25 (default 10)' },
        },
      },
    },
  },
  {
    type: 'function' as const,
    function: {
      name: 'search_drug_label',
      description:
        'Fetch an FDA structured product label. Use this for adverse-event incidence DERIVED ' +
        'FROM REGISTRATION TRIALS — i.e. rates that have a denominator. This is the right source ' +
        'for a base rate. Spontaneous-reporting counts (FAERS) are deliberately not available ' +
        'here: they have no denominator and cannot yield a rate, only a signal.',
      parameters: {
        type: 'object',
        properties: {
          drug: { type: 'string', description: 'generic or brand name, e.g. "methylphenidate"' },
          section: {
            type: 'string',
            enum: ['adverse_reactions', 'warnings_and_cautions', 'clinical_studies', 'drug_abuse_and_dependence'],
            description: 'label section (default adverse_reactions)',
          },
        },
        required: ['drug'],
      },
    },
  },
];

/** Seats that investigate get tools. The adjudicator invents no objections; the
 *  Null-Arguer argues from the document it was given. Neither searches. */
export function toolsForSeat(seat: string): typeof TOOL_DEFS | undefined {
  if (/^P[1-6]$/.test(seat) || seat === 'precedence') {
    return TOOL_DEFS;
  }
  return undefined;
}

const TAG = /<[^>]+>/g;
const WS = /\s+/g;

function stripXml(s: string): string {
  return s.replace(TAG, ' ').replace(WS, ' ').trim();
}

function clip(s: string, n: number): string {
  return s.length <= n ? s : `${s.slice(0, n)}\n\n[truncated at ${n} chars of ${s.length}]`;
}

async function getJson(url: string, timeoutMs = 20000): Promise<any> {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const r = await fetch(url, {
      signal: ctl.signal,
      headers: { 'User-Agent': 'panel-harness/0.1 (research)', Accept: 'application/json' },
    });
    if (!r.ok) {
      throw new Error(`HTTP ${r.status}`);
    }
    return await r.json();
  } finally {
    clearTimeout(t);
  }
}

async function getText(url: string, timeoutMs = 20000): Promise<string> {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const r = await fetch(url, {
      signal: ctl.signal,
      headers: { 'User-Agent': 'panel-harness/0.1 (research)' },
    });
    return r.ok ? await r.text() : '';
  } finally {
    clearTimeout(t);
  }
}

export class ToolBox {
  readonly log: ToolLogEntry[] = [];

  /** Every id whose full text this cell actually read. */
  get directlyRead(): Set<string> {
    const s = new Set<string>();
    for (const e of this.log) {
      for (const id of e.directly_read_ids ?? []) {
        s.add(id.toLowerCase());
      }
    }
    return s;
  }

  get queries(): string[] {
    return this.log
      .filter((e) => e.name === 'search_literature' || e.name === 'search_trials')
      .map((e) => JSON.stringify(e.args));
  }

  async execute(name: string, args: any): Promise<string> {
    const t0 = Date.now();
    const entry: ToolLogEntry = { name, args, ok: false, ms: 0, summary: '' };
    this.log.push(entry);
    try {
      const out = await this.dispatch(name, args, entry);
      entry.ok = true;
      entry.ms = Date.now() - t0;
      return out;
    } catch (e) {
      entry.ms = Date.now() - t0;
      entry.error = e instanceof Error ? e.message : String(e);
      entry.summary = `failed: ${entry.error}`;
      // Hand the failure to the model rather than killing the cell: an unreachable
      // source is a needs-verify, which the discipline already knows how to handle.
      return `TOOL ERROR (${name}): ${entry.error}. Treat this as an unreachable source: mark the claim needs-verify with the query that would settle it.`;
    }
  }

  private async dispatch(name: string, args: any, entry: ToolLogEntry): Promise<string> {
    switch (name) {
      case 'search_literature':
        return this.searchLiterature(args, entry);
      case 'fetch_article':
        return this.fetchArticle(args, entry);
      case 'search_trials':
        return this.searchTrials(args, entry);
      case 'search_drug_label':
        return this.searchDrugLabel(args, entry);
      default:
        throw new Error(`unknown tool "${name}"`);
    }
  }

  private async searchLiterature(args: any, entry: ToolLogEntry): Promise<string> {
    const limit = Math.min(Math.max(Number(args.limit) || 10, 1), 25);
    const url =
      `${EPMC}/search?query=${encodeURIComponent(String(args.query))}` +
      `&format=json&pageSize=${limit}&resultType=core`;
    const d = await getJson(url);
    const hits = d?.resultList?.result ?? [];
    entry.snippet_ids = hits.map((r: any) => String(r.doi ?? r.pmcid ?? r.id ?? '')).filter(Boolean);
    entry.summary = `${d?.hitCount ?? 0} hits, ${hits.length} returned`;

    if (!hits.length) {
      return `0 results for: ${args.query}\n\nA null result is a finding, but only with the query recorded — this one is. Note that Europe PMC is not exhaustive: for trial precedence also use search_trials, and remember most non-US trials are in neither.`;
    }
    const lines = hits.map((r: any) => {
      const readable = r.isOpenAccess === 'Y' && r.pmcid;
      return [
        `- ${r.title ?? '(no title)'}`,
        `  ids: pmid=${r.pmid ?? '—'} pmcid=${r.pmcid ?? '—'} doi=${r.doi ?? '—'}`,
        `  ${r.journalInfo?.journal?.title ?? r.bookOrReportDetails?.publisher ?? '—'} ${r.pubYear ?? ''} | cited-by ${r.citedByCount ?? 0}`,
        `  full text: ${readable ? `YES — fetch_article("${r.pmcid}")` : 'NO (abstract only; open-access subset does not include this)'}`,
        r.abstractText ? `  abstract: ${clip(stripXml(r.abstractText), MAX_ABSTRACT_CHARS)}` : '  abstract: —',
      ].join('\n');
    });
    return (
      `${d.hitCount} hits for: ${args.query}\nShowing ${hits.length}.\n\n${lines.join('\n\n')}\n\n` +
      `These are SNIPPETS. Citing any of them as read requires fetch_article first; otherwise report access as "snippet".`
    );
  }

  private async fetchArticle(args: any, entry: ToolLogEntry): Promise<string> {
    const id = String(args.id).trim();

    // Resolve metadata first, always. Two reasons: it says whether full text exists
    // before we ask for it, and it yields ALL of the article's identifiers. That second
    // one is what makes the access check sound — a seat that fetches PMC13230649 and
    // then cites its DOI must still count as having read it, and it can only do that if
    // the log records every id the article answers to.
    const q = /^10\./.test(id) ? `DOI:"${id}"` : /^PMC/i.test(id) ? `PMCID:${id}` : `EXT_ID:${id}`;
    const d = await getJson(`${EPMC}/search?query=${encodeURIComponent(q)}&format=json&resultType=core`);
    const r = d?.resultList?.result?.[0];
    if (!r) {
      entry.summary = 'not found';
      return `No record for "${id}". Mark needs-verify rather than citing it.`;
    }

    const ids = [r.pmcid, r.pmid, r.doi, id].filter(Boolean).map(String);
    const header = `${r.title ?? ''}\n${r.journalInfo?.journal?.title ?? ''} ${r.pubYear ?? ''}\npmcid=${r.pmcid ?? '—'} pmid=${r.pmid ?? '—'} doi=${r.doi ?? '—'}`;

    if (r.isOpenAccess === 'Y' && r.pmcid) {
      const xml = await getText(`${EPMC}/${String(r.pmcid).toUpperCase()}/fullTextXML`);
      if (xml) {
        entry.directly_read_ids = ids;
        entry.summary = `full text ${xml.length} chars`;
        return `FULL TEXT — directly read.\n\n${header}\n\n${clip(stripXml(xml), MAX_FULLTEXT_CHARS)}`;
      }
    }

    entry.snippet_ids = ids;
    entry.summary = 'abstract only (full text unavailable)';
    return (
      `ABSTRACT ONLY for ${id} — full text is not in the open-access subset, so this is NOT a direct read.\n` +
      `Report access as "snippet" and degrade confidence accordingly.\n\n${header}\n\n` +
      `${clip(stripXml(r.abstractText ?? '(no abstract)'), MAX_ABSTRACT_CHARS)}`
    );
  }

  private async searchTrials(args: any, entry: ToolLogEntry): Promise<string> {
    const limit = Math.min(Math.max(Number(args.limit) || 10, 1), 25);
    const p = new URLSearchParams();
    if (args.condition) {
      p.set('query.cond', String(args.condition));
    }
    if (args.intervention) {
      p.set('query.intr', String(args.intervention));
    }
    if (args.terms) {
      p.set('query.term', String(args.terms));
    }
    p.set('pageSize', String(limit));
    p.set('countTotal', 'true');
    p.set(
      'fields',
      'NCTId,BriefTitle,OverallStatus,Phase,EnrollmentCount,StartDate,DesignInterventionModel,PrimaryOutcomeMeasure,LeadSponsorName'
    );
    const d = await getJson(`${CTGOV}/studies?${p}`);
    const studies = d?.studies ?? [];
    entry.snippet_ids = studies.map(
      (s: any) => s?.protocolSection?.identificationModule?.nctId ?? ''
    ).filter(Boolean);
    entry.summary = `${d?.totalCount ?? studies.length} total, ${studies.length} returned`;

    if (!studies.length) {
      return `0 registered trials for ${JSON.stringify(args)}.\n\nRecord the query. Remember this registry is US-centric: "not registered here" does not mean "never done".`;
    }
    const lines = studies.map((s: any) => {
      const ps = s.protocolSection ?? {};
      const id = ps.identificationModule ?? {};
      const design = ps.designModule ?? {};
      const outcomes = ps.outcomesModule?.primaryOutcomes ?? [];
      return [
        `- ${id.nctId}: ${id.briefTitle ?? ''}`,
        `  status=${ps.statusModule?.overallStatus ?? '—'} phase=${(design.phases ?? []).join('/') || '—'} n=${design.enrollmentInfo?.count ?? '—'} model=${design.designInfo?.interventionModel ?? '—'}`,
        `  sponsor=${ps.sponsorCollaboratorsModule?.leadSponsor?.name ?? '—'}`,
        outcomes.length ? `  primary: ${outcomes.map((o: any) => o.measure).join('; ').slice(0, 220)}` : '',
      ]
        .filter(Boolean)
        .join('\n');
    });
    return `${d.totalCount ?? studies.length} registered trials. Showing ${studies.length}.\n\n${lines.join('\n\n')}`;
  }

  private async searchDrugLabel(args: any, entry: ToolLogEntry): Promise<string> {
    const section = String(args.section || 'adverse_reactions');
    const drug = String(args.drug);
    const url =
      `${OPENFDA}/drug/label.json?search=` +
      encodeURIComponent(`openfda.generic_name:"${drug}" OR openfda.brand_name:"${drug}"`) +
      `&limit=1`;
    const d = await getJson(url);
    const r = d?.results?.[0];
    if (!r) {
      entry.summary = 'no label found';
      return `No FDA label for "${drug}".`;
    }
    const text = Array.isArray(r[section]) ? r[section].join('\n\n') : undefined;
    const brand = r.openfda?.brand_name?.[0] ?? drug;
    entry.snippet_ids = [`fda-label:${brand}`];
    entry.summary = `${section} ${text ? `${text.length} chars` : 'absent'}`;
    if (!text) {
      return `Label for ${brand} has no "${section}" section. Available: ${Object.keys(r).filter((k) => typeof r[k] !== 'object').join(', ')}`;
    }
    return (
      `FDA LABEL — ${brand} — ${section}\n\n${clip(stripXml(text), MAX_FULLTEXT_CHARS)}\n\n` +
      `Incidences here are trial-derived and have a denominator, which is what a base-rate ` +
      `argument needs. Registration trials are underpowered for rare events: absence from this ` +
      `section is not evidence the event does not occur.`
    );
  }
}
