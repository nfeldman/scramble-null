# Source ladder

What to ground a claim in, organised by the question being asked rather than by the
tool doing the asking.

This file replaces the panel's references to Consensus. Naming a tool in a frozen
prompt was a category error: it hardcodes one vendor's coverage into a document meant
to outlive it, and it tells a seat *where to click* instead of *what would settle the
question*. A seat that cannot reach any of these still has a job — mark `needs-verify`
with the exact query, and the confidence gate does the rest. An ungrounded claim caps
at Asserted, and Asserted can never block.

The column that matters most is the last one. A source that cannot answer your question
is worse than no source, because it returns something.

---

## Free, no key, no account

| Source | Answers | Cannot tell you |
|---|---|---|
| **[Europe PMC](https://europepmc.org/RestfulWebService)** — REST, no key | Biomedical literature, ~33M records, **10.2M full texts**, preprints included, text-mined annotations | Paywalled full text (only the OA subset). Its annotations are machine-extracted — a starting point, not a finding |
| **[ClinicalTrials.gov API v2](https://clinicaltrials.gov/data-api/api)** — no key, public domain | Registered design, eligibility, endpoints, sponsors, posted results. Protocol/SAP PDFs at `cdn.clinicaltrials.gov/large-docs/` | Non-US trials. Registered ≠ conducted ≠ published. Registry silence ≠ protocol silence |
| **[WHO ICTRP](https://www.who.int/tools/clinical-trials-registry-platform/the-ictrp-search-portal/ictrp-search-portal-web-service)** — XML web service, free | The registries CT.gov misses: EU CTR, ISRCTN, ANZCTR, CTRI, jRCT, ChiCTR | Thinner records than CT.gov. Deduplication across registries is your problem |
| **[OpenAlex](https://developers.openalex.org/)** — no key (send `mailto=` for the polite pool) | 250M+ works, citation graph, OA status, topics. Best tool for "who cites this and what came after" | Whether a citation *supports* the claim it is attached to. It counts edges; it does not read them |
| **[openFDA](https://open.fda.gov/apis/)** — no key up to 240 req/min | FAERS adverse-event reports, drug labels (SPL), Drugs@FDA, recalls | **A rate.** FAERS is spontaneous reporting: no denominator, no causality requirement, reporting biased by publicity and time-on-market. See the warning below |
| **[DailyMed](https://dailymed.nlm.nih.gov/dailymed/app-support-mapping-files.cfm)** — free | Structured product labels. Methylphenidate labels carry **trial-derived** adverse-event incidence with denominators | Events too rare to appear in registration trials |
| **[PubMed / NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/)** — free, optional key raises to 10 req/s | Indexing, MeSH, abstracts. Best controlled vocabulary | Full text (mostly). Its MeSH expansion silently widens queries — "trauma" expands to *Wounds and Injuries* and will hand you orthopaedics |
| **[PMC Open Access Subset](https://www.ncbi.nlm.nih.gov/pmc/tools/openftlist/)** — bulk FTP | The only large biomedical corpus you may legally redistribute | Anything outside the OA subset |
| **[Unpaywall](https://unpaywall.org/products/api)** — free, `email=` param | Given a DOI, a legal free full-text location | Nothing where no OA copy exists |
| **[Crossref](https://api.crossref.org/)** — free, polite pool via `mailto` | DOI resolution, metadata, sometimes abstracts. Already wired into `verify_citation.py` | Whether the DOI's content says what cites it claim |
| **[NIH RePORTER](https://api.reporter.nih.gov/)** — free | Funded grants. Relevant to precedence: someone funded to run this trial is prior art the literature has not caught up to | Unfunded or non-NIH work |
| **[PTSD Trials Repository](https://www.ptsd.va.gov/ptsdrepository/index.asp)** — VA/AHRQ, free | **583 PTSD RCTs, extracted and standardised.** Purpose-built for exactly the precedence question | ADHD outcomes, unless a trial happened to measure them |
| **[National Center for PTSD](https://www.ptsd.va.gov/professional/assessment/adult-int/caps.asp)** — free | CAPS-5 manual and psychometrics; **the ITQ is public-domain and free**. Directly serves the stratum-adjudication question | Independent evidence on measurement invariance across comorbid groups — a gap, and gaps are findings |
| **[medRxiv / bioRxiv](https://api.biorxiv.org/)** — free | Preprints. Null results that never cleared a journal live here | Peer review. Degrade confidence accordingly |
| **[OSF / PsyArXiv](https://developer.osf.io/)** — free | Psychology preprints **and preregistrations**. A preregistration is precedence even when no paper exists | Completion. Many preregistrations go nowhere |
| **[PROSPERO](https://www.crd.york.ac.uk/prospero/)** — free | Registered systematic reviews. If someone has registered your review question, that is a precedence hit | Results |
| **[arXiv](https://info.arxiv.org/help/api/)** — free | The methodology side: `stat.ME` for measurement error, moderation, identification | Anything clinical |

## Free with a key

| Source | Answers | Cannot tell you |
|---|---|---|
| **[Semantic Scholar](https://www.semanticscholar.org/product/api)** — free key, ~100 req/5min | ~200M papers, TLDRs, citation contexts, influential-citation flags. Citation *contexts* are the closest free thing to "does this citation support the claim" | It is still a model's judgment, not yours |
| **[CORE](https://core.ac.uk/services/api)** — free key | Aggregated OA repository full text; good green-OA recall | Closed literature |

## Paid, with a free or affordable path

| Source | The path | Worth it here? |
|---|---|---|
| **[Scopus](https://dev.elsevier.com/sc_apis.html)** | **Free API for non-commercial use** to researchers at academic and public-sector institutions, charities and foundations. The best free-tier deal among the commercial indexes | Yes, if you qualify. Broader drug-trial coverage than PubMed |
| **Cochrane Library** | Abstracts and plain-language summaries always free; full reviews free nationally in many countries; reviews are indexed in PubMed with **full structured abstracts** | Often yes — the abstract usually carries the pooled estimate, which is what precedence needs |
| **[Dimensions](https://www.dimensions.ai/)** | Free research licences for non-profits/universities; free tier otherwise limited | Marginal over OpenAlex unless you get the licence |
| **[Web of Science Starter](https://developer.clarivate.com/apis/wos-starter)** | Requires an institutional subscription; no genuine free non-commercial tier | No |
| **[scite](https://scite.ai/)** | Paid, limited free tier | Interesting for one specific reason — see below |
| **PsycINFO (APA)** | Paid; realistically only via institution | The psychometrics gap lives here. Route around it via PsyArXiv + Unpaywall |
| **Embase** | Paid, expensive, no individual path | No |
| **PTSDpubs** (ex-PILOTS) | Now via ProQuest, paid | The free PTSD Repository covers the trial question |

---

## Three warnings worth more than the table

**FAERS cannot give a base rate, and the actuarial argument needs a rate.** This is the
trap most likely to be walked into. FAERS is spontaneous reporting with no denominator
and no causality requirement; FDA states plainly that reports "represent a small
percentage of total usage" and that there is "no certainty that the reported event was
actually due to the product." Counting manic-switch reports in FAERS and dividing by
anything is a fabrication with an API behind it. For an incidence with a denominator:
the **drug label** and **Drugs@FDA review packages** (trial-derived), or published
cohort studies with person-time. FAERS answers "is there a disproportionality signal",
which is a different question.

**A resolving citation is not a supporting citation.** Every free source above answers
"does this exist"; none answers "does it say what the claim says." That is the gap
`verify_citation.py` documents and cannot close — a figure lifted from the wrong column
of the right paper resolves, matches, and is still wrong. Semantic Scholar's citation
contexts and scite's supporting/contrasting classifications are the only tools that
even attempt it, and both are model judgments. The only reliable instrument is reading
the source.

**Absence of evidence has a provenance too.** "No prior art found" is admissible only
with the query recorded, and the query has to name the source. Not-in-PubMed and
not-in-ICTRP are different claims, and for a trial-precedence question the second is
the stronger one — most of the world's trials are not registered on ClinicalTrials.gov.

---

## Which source for which seat

Suggestive, not binding. A seat that finds a better route should take it and say so.

- **Biostatistics / estimand / power** — `arXiv stat.ME`, ICH E9(R1) itself, methods
  literature via Europe PMC. Most of this is arithmetic, not citation: see
  `harness/sim/crossover.py`, which settles the power and identification questions by
  computation rather than by search.
- **Trauma psychiatry / instruments** — National Center for PTSD (CAPS-5 docs, ITQ
  public-domain), PTSD Trials Repository, Europe PMC.
- **Psychometrics / measurement invariance** — the hardest to source freely. PsyArXiv,
  Unpaywall on paywalled DOIs, Semantic Scholar. Expect gaps; report them as gaps.
- **Ethics / safety base rates** — DailyMed labels and Drugs@FDA for **denominated**
  incidence; openFDA/FAERS *only* for signal. `harness/sim/tailrisk.py` turns a rate
  into an expected count once you have one.
- **Evidence synthesis / precedence** — ClinicalTrials.gov **plus ICTRP** (non-US
  trials), PROSPERO, NIH RePORTER, OSF preregistrations, OpenAlex for what cites what,
  Cochrane abstracts for pooled estimates.
- **Feasibility / attrition / reactivity** — Europe PMC, ICTRP for real enrolment
  versus target, CT.gov posted results for actual dropout.
