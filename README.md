# pqc-retrieval — Post-Quantum Cryptography

Intelligent retrieval of post-quantum cryptography (PQC) research papers across a structured taxonomy, with a static site to read the result. Schedule it, and it keeps a ranked, deduplicated, explained reading list for every PQC topic you track.

This project is a fork of `ai-risk-retrieval` ("Navigating AI Risk"). The mechanics are the same — taxonomy in, LLM-judged and ranked papers out, a durable corpus, a static site, two scheduled workflows. The taxonomy, prompts, sources and all authored content are new. [What changed from the base](#what-changed-from-the-base) lists every difference.

> **State of the data.** `corpus.json` ships **empty**: it carries the taxonomy (10 categories, 74 subcategories) and no papers, so the site renders its structure and says it is waiting for the first run. Papers arrive when you run discovery (below). Nothing in this repository is sample or placeholder data.

## What it does

1. **Expands queries** with an LLM (one cached call per subcategory) so sparse subcategories like "Downgrade attack prevention" get 4–6 strong query variants instead of one literal string.
2. **Fetches** candidate papers from the enabled sources (arXiv, IACR ePrint, Semantic Scholar, OpenAlex, SSRN, Google Scholar via SerpAPI) for each leaf subcategory in the taxonomy.
3. **De-duplicates** across sources using DOI / arXiv ID / normalized title.
4. **Shortlists** the most plausible candidates using citation *velocity* (per-year, not absolute) plus recency and abstract richness.
5. **Screens** an extended shortlist with a cheap LLM (e.g. `llama3.2:3b`) — a binary yes/no relevance gate that lets us sample more papers without raising compute on the expensive judge. *Optional; toggle via `llm_screen.enabled`.*
6. **Judges** survivors with the detailed LLM (e.g. `llama3.1:8b`), which scores relevance 0–10 against the topic *in its PQC sense* and writes a one-line rationale. Subcategory `excludes` are passed in to disambiguate names (e.g. "ML-KEM" → the FIPS 203 standard, NOT machine learning).
7. **Composes** the final score from LLM relevance, citation velocity, recency, and a source-diversity bonus.
8. **Diversifies** the top-N selection with MMR so three near-duplicate follow-up papers don't sweep the slots. λ exposed as `scoring.diversity_lambda`.
9. **Outputs** structured JSON, merged into a durable corpus and rendered by the static site in `docs/`.

## The taxonomy

`config/taxonomy.yaml` — ten topic areas, 74 research topics, 290 paper slots per full run.

| # | Category (`id`) | Topics | Papers kept per topic |
|---|---|---|---|
| 1 | Quantum Computing Fundamentals (`quantum_fundamentals`) | 7 | 5 |
| 2 | Mathematical Foundations (`mathematical_foundations`) | 7 | 5 |
| 3 | Post-Quantum Cryptographic Primitives (`pqc_primitives`) | 6 | 5 for lattice-based, 3 otherwise |
| 4 | Standardized Post-Quantum Algorithms (`standardized_algorithms`) | 7 | 5 for ML-KEM, ML-DSA, SLH-DSA; 3 otherwise |
| 5 | Cryptanalysis and Security Analysis (`cryptanalysis`) | 8 | 4 |
| 6 | Cryptographic Protocols and Applications (`protocols_applications`) | 9 | 4 |
| 7 | Hybrid Cryptography (`hybrid_cryptography`) | 7 | 4 |
| 8 | Implementation and Performance (`implementation_performance`) | 8 | 4 |
| 9 | PQC Migration and Crypto-Agility (`migration_agility`) | 8 | 3 |
| 10 | Research and Emerging Directions (`research_directions`) | 7 | 3 |

`target_papers` follows the learning-roadmap priorities the topic list came with: Essential topics keep 5 papers, High-priority topics 4, Medium and Advanced topics the default 3. Change any of it in the YAML.

Each subcategory has a `name`, optional `keywords`, optional `excludes`, optional `target_papers`, and one field the base app did not have:

- **`search_name`** — a search seed that *replaces* `name` in source queries. Many PQC topic names are too generic to search on verbatim: `"Secure messaging"`, `"Key and signature sizes"`, `"Regulatory compliance and standards"` would each pull in an unrelated literature and crowd the shortlist with highly cited off-topic papers. With `search_name: "post-quantum secure messaging"` the sources get a domain-anchored phrase, while the judge, the output and the site keep the canonical `name`. 58 of the 74 topics set one.

## Why this design

The taxonomy has 74 leaf subcategories. Manual curation doesn't scale; pure keyword search returns noise. An LLM judge in the loop gets you targeted, defensible selections — provided the judge is treated as an untrusted component.

### Sourcing details
- **IACR ePrint** is the primary preprint venue for cryptography and has no search API. The adapter harvests recent records **once per run** over the archive's OAI-PMH interface (`harvest_days`, default 365) and matches them to each subcategory locally: whole-phrase hits in title / author keywords / abstract, plus a weak all-words fallback. It only has to nominate candidates; the screener and judge decide relevance as for every other source. ePrint metadata is CC0 and the archive asks harvesters to poll at most daily — one harvest per weekly run is well inside that.
- **OpenAlex** (~250M works, no API key needed) gives broad coverage of journals, conferences and preprints.
- **arXiv** is filtered to the categories where PQC work appears: `cs.CR`, `quant-ph`, `cs.IT`, `math.NT`, `math.AG`, `cs.CC`, `cs.DS`, `cs.AR`, `cs.NI`, `cs.LO`.
- **Papers with Code** was retired in July 2025. Its adapter is kept so older configs validate, and is disabled in both shipped configs.
- **LLM query expansion** runs once per `(taxonomy_version, model, subcategory)` and is cached on disk — re-runs against the same taxonomy make zero expansion calls. Expansion is best-effort: failures fall back to the operator's manual keywords.
- **Citation velocity, not absolute citations.** A 2024 paper with 30 cites/year beats a 2015 paper with the same accumulated total.
- **Two-stage judging.** A cheap screen model filters an extended shortlist down to the budget for the detailed judge. Disable with `llm_screen.enabled: false`.
- **Negative anchors.** `excludes: [...]` — phrases that shouldn't match — are threaded into both screen and judge prompts. Used here for acronym collisions ("HQC", "ML-KEM", "Falcon") and to keep classical-only work out of generically named topics.
- **Age window.** `retrieval.max_age_years: 10` reaches back to the start of the NIST PQC process (2016–17).
- **MMR diversification.** λ=1.0 reproduces pure-score order; λ=0.6 (default) avoids near-duplicate selections while still respecting score.

## Security posture

Paper abstracts come from the open web. They can contain prompt-injection payloads aimed at the LLM judge. The architecture assumes this and defends against it:

- **LLM is sandboxed**: no tool use, no network access, no file access, no decision power over what gets fetched or stored. It reads sanitized text and emits a score + short rationale.
- **Input sanitization**: control characters stripped, length capped, common injection patterns neutralized (see `evaluator/sanitizer.py`).
- **Strict output parsing**: forced JSON, Pydantic-validated, bounded score range. Malformed output → paper is dropped, never trusted.
- **Untrusted XML**: the ePrint OAI-PMH response is size-capped and refused outright if it declares a DTD or entity, before it reaches the parser.
- **Provenance**: every paper retains source URL, fetch timestamp, content hash.
- **No secrets in prompts**: API keys never enter the LLM context.
- **Self-hosted LLM only**: every LLM step runs on a local Ollama; the config validator refuses non-local hosts.
- **Nothing sensitive in logs**: API keys and contact e-mails travel in request URLs (SerpAPI `api_key=`, Unpaywall `email=`); the OpenAlex and Semantic Scholar keys go in headers. The pipeline's log is streamed into the Actions log, which is public on a public repository, so those values are removed before anything is written (`pqc_retrieval/redact.py`; `scripts/refresh_corpus.py` prints URLs without their query string). GitHub's own secret masking is not relied on: it only matches the exact stored value, and a URL-encoded e-mail (`%40`) is not that.
- **No abstracts published**: the corpus, the committed snapshots and the workflow artifact are all abstract-free. The run file is stripped as soon as it arrives from the pod (`scripts/strip_run_abstracts.py`).
- **Site data is type-checked, pages escape**: `build_data.py` forces every published field to the type the pages expect (numbers, `http(s)` links, plain strings) and the pages HTML-escape every value they insert.
- **Downloads are confined**: `excerpt_agent.py` fetches PDFs only from public `http(s)` addresses, re-checks every redirect and caps the size, so a crafted link cannot point it at a local or internal service.

See `SECURITY.md` for the full threat model.

## Quickstart

```bash
# Install
pip install -e .

# Pull the judge and screen models (one-time)
ollama pull llama3.1:8b
ollama pull llama3.2:3b

# Configure (copy and edit)
cp config/example.yaml config/local.yaml

# Check config + taxonomy, then see what a run would do
pqc-retrieval validate-config
pqc-retrieval run --all --dry-run

# Run for one subcategory (smoke test)
pqc-retrieval run --subcategory "Side-channel attacks"

# Run the full taxonomy
pqc-retrieval run --all
```

Output lands in `data/output/results-<timestamp>.json` and `data/output/latest.json`. Fold it into the corpus and rebuild the site:

```bash
python merge_corpus.py --run data/output/latest.json --corpus corpus.json --snapshot-dir snapshots
python build_data.py -i corpus.json -o docs/pqc_data.js -e excerpts.json
```

Then open `docs/index.html` (or serve `docs/` with GitHub Pages).

### The site (`docs/`)

Seven static pages, no build step, one data file (`pqc_data.js`):

| View | What it shows |
|---|---|
| Home | Counts, the most-studied and thinnest areas, links to every view |
| Explorer | Category → subcategory → ranked papers, with search, sort, Markdown and BibTeX export |
| Coverage | A density map of which subcategories have papers and which are gaps |
| Evidence | Cited digests of findings per topic area (needs the excerpt + synthesis steps below) |
| 3D Graph | The taxonomy as a rotatable cluster |
| Landscape | Every selected title on one page |
| Mind Map | A drill-down radial of the taxonomy |

With an empty corpus every view shows the taxonomy and an explicit "awaiting first discovery run" state instead of a blank page.

### Optional: paper summaries and evidence digests

```bash
# own-words summaries of open-access PDFs (self-hosted LLM), cached per paper
python excerpt_agent.py --corpus corpus.json --out excerpts.json --model llama3.1:8b
# one cited digest per topic area, built only from those summaries
python synthesize_findings.py --model qwen2.5:32b
make build-site
```

### Starting over

`make init-corpus` writes an empty `corpus.json` that carries the taxonomy (plus empty `excerpts.json` / `syntheses.json`). It refuses to touch a corpus that holds papers. Use it after changing the taxonomy on a deployment that has not run discovery yet.

## What changed from the base

Everything not listed here works as it did in `ai-risk-retrieval`.

| Area | Change |
|---|---|
| Names | Package `ai_risk_retrieval` → `pqc_retrieval`; CLI `ai-risk-retrieval` → `pqc-retrieval`; site data `docs/risk_data.js` (`window.RISK`) → `docs/pqc_data.js` (`window.PQC`); excerpt field `risk_relevance` → `topic_relevance` |
| Taxonomy | New `config/taxonomy.yaml`: 10 categories, 74 subcategories, with keywords, excludes and roadmap-based `target_papers` |
| Search seed | New optional `search_name` per subcategory (see above); sources build queries from `Subcategory.search_terms()` |
| Prompts | Judge, screener, query expander, excerpt agent and digest builder are rewritten for PQC; the judge rubric reads generic topic names in their PQC sense and rules out QKD-only work |
| Sources | New `iacr_eprint` source (OAI-PMH harvest + local matching); arXiv categories changed; Papers with Code disabled (service retired); `max_age_years` 7 → 10 |
| Definitions | `config/subcategory_definitions.yaml`, `config/subcategory_signatures.yaml`, the disambiguation lines and the golden set are newly authored for PQC. `nature` values are now `foundational / construction / cryptanalytic / protocol / engineering / governance / frontier` |
| Pass A | Definitions are authored in `scripts/taxonomy_content/` (one module per category); `make pass-a` generates both YAML files from it. The base's Pass A re-typed an existing YAML using AI-risk-specific pair lists |
| Site data | `build_data.py` and `synthesize_findings.py` no longer split one category into "Technology" and "Reliability" |
| Empty start | New `scripts/init_corpus.py` / `make init-corpus`; every site view handles a corpus with no papers |
| Discovery workflow | The pod clones `${{ github.repository }}` instead of a hard-coded repository URL |
| Site fix | Mind Map two-line labels no longer scramble word order (a short word could jump back to the first line) |
| Removed | The AI-risk corpus, excerpts, syntheses and `snapshots/`; `config/subcategory_definitions.v1.yaml` |
| Corpus identity | `merge_corpus.py` recognises a paper by any identifier it carries (DOI, arXiv id without its version suffix, Semantic Scholar id, ePrint report number), so a revised preprint or a paper reached through a different source is updated instead of added a second time. Existing keys never change. A source with no citation data no longer resets a known count to 0 |
| Logs | Keys and contact e-mails are scrubbed from the pipeline log and from the refresh script's error output; httpx's per-request log line is off |
| Run artifact | The discovery workflow removes abstracts from the run file before merging and uploading it |
| Site hardening | Type guards in `build_data.py`; remaining unescaped values in the pages escaped; a bad `?s=` deep link no longer breaks the Explorer |
| Discovery preflight | Scheduled runs skip with a notice until `RUNPOD_API_KEY` exists; a run with the key but without both Ollama variables stops before a pod is created |
| Dependencies | `requirements.lock` moved off three releases with published advisories (anyio, certifi, pygments); nothing else in the lock changed |
| Lint | `ruff.toml` now enforces the security (`S`) and `ASYNC` rule sets that `pyproject.toml` listed but a `ruff.toml` silently overrode; `lint.yml` pins the ruff version |
| Python | The top-level scripts and the tests used a Python 3.11-only alias; they now run on 3.10 as `requires-python` states |

### Not yet exercised against live services

This fork was built and tested offline (mocked HTTP, no GPU):

- **The ePrint adapter** follows the OAI-PMH protocol and is covered by 23 fixture-based tests, but has not been run against `https://eprint.iacr.org/oai`. If the endpoint differs, set `sources.iacr_eprint.base_url`; on any failure the source logs a warning and returns nothing, and the other sources carry the run.
- **Search keywords and prompts** have not been tuned against real result lists or a real judge model. Expect to adjust `keywords` / `excludes` for some topics after reading the first run.
- **The OpenAlex adapter** is the base project's and predates OpenAlex's February 2026 move to metered API keys. Key handling was updated here (`OPENALEX_API_KEY`, sent as a header), but its search query has not been re-checked against the live API. If OpenAlex rejects it, the source logs a warning and the other sources carry the run.
- **The discovery workflow** (RunPod pod, SSH, Ollama install) is the base project's, with the changes listed above. Its shell steps were linted and its configuration checks were executed locally, but no pod has been started from this fork.

### Known limitations

- **ePrint-only papers have no citation count.** The archive does not publish one, and such a record carries no DOI, arXiv id or Semantic Scholar id for the weekly refresh to look up. When another source also returns the paper in the same run the records are merged and the count comes from that source; otherwise it stays at 0 and the paper is ranked on relevance and recency alone.
- **The same paper under two unrelated identifiers** (for example a journal DOI from one source and an arXiv id from another, never seen together in one run) is still stored twice. Within a run the pipeline's title matching prevents this; across runs only shared identifiers are matched, on purpose, because matching on titles alone would merge different papers.
- **The pages load their typeface from Google Fonts**, so a visitor's browser contacts Google. If that matters for your audience (it is a known GDPR discussion point in the EU), host the font files in `docs/` and drop the three `<link>` tags at the top of each page.

## Development workflow

All taxonomy and adjacency invariants are enforced automatically. Three gates, in order:

```bash
# One-time setup — installs pre-commit hooks
make install-dev

# Before every commit (auto-runs via pre-commit, can also run manually):
make validate    # taxonomy drift guard + adjacency integrity + generated-file sync (<1s)
make audit       # Layer 1 quality audits (<1s)

# Before pushing — runs exactly what CI runs:
make ci          # validate + audit + full tests + lint
```

### Test architecture — five layers

**Layer 0 — structural integrity (`tests/test_adjacencies.py`, 29 checks)**

Drift guard + adjacency integrity. Catches: canonical-name drift, ordering, duplicates, broken refs, self-loops, missing fields, invalid enums, disambiguation/similar shape match — and generated YAML that is out of sync with the authored content modules.

**Layer 1 — content quality (`tests/test_quality_audits.py`, 6 checks)**

| Audit | What it catches |
|---|---|
| A2 | Disambiguation median word count drifting below floor in any category (signal of formulaic authoring) |
| A3 | Same line appearing in both `applies_when` and `does_not_apply_when` (copy-paste bug) |
| A5 | Entries with fewer than 3 user_signals (sparse retrieval coverage) |
| A6 | Near-identical one_lines within a similar-cluster (taxonomy itself is the bug) |
| A7 | Disambiguation text not referencing the sibling by name (generic / placeholder-like text) |
| A8 | Asymmetric similar edges (A→B in similar but B→A missing) |

**Layer 2 — behavioral evaluation (`tests/test_benchmark.py` + `tests/golden_set/`)**

Golden-set benchmark with a deterministic keyword-overlap baseline matcher. The golden set has 41 queries; grow it to ~200 for real statistical confidence.

| Slice | R@1 (baseline) | R@5 | MRR |
|---|---|---|---|
| easy | 1.00 | 1.00 | 1.00 |
| medium | 0.69 | 0.92 | 0.79 |
| hard | 0.64 | 1.00 | 0.77 |
| overall | 0.78 | 0.98 | 0.85 |

This is the floor any real (LLM-based) matcher must beat. Reproduce with `make benchmark`.

**Layer 3 — pipeline behavior (`test_runner.py`, `test_judge.py`, `test_screener.py`, `test_writer.py`, `test_source_http.py`, `test_iacr_eprint.py`, `test_search_seed.py`, `test_site_data_e2e.py`, `test_merge_identity.py` and the unit tests for dedup, rank, diversify, config, models, query expansion, OpenAlex and corpus refresh)**

End-to-end orchestration with mocked sources and judge: filtering, dedup, shortlisting, threshold-based dropping, `target_papers` honoring, source failure isolation, judge output parsing, atomic writes, HTTP resilience. New in this fork: the search seed reaching the sources and surviving query expansion, the ePrint harvest lifecycle, and the full `run → merge_corpus.py → build_data.py` chain run as subprocesses the way the workflow runs it.

**Layer 4 — security (`tests/test_security_e2e.py`, `test_sanitizer.py`, `test_redact.py`, `test_build_data_guards.py`, `test_excerpt_agent_fetch.py`, `test_strip_run_abstracts.py`)**

End-to-end injection chain: representative payloads (instruction-override, role-marker, fence-breakout, fake-output, invisible-unicode, base64, markdown-link) verified to be neutralized at sanitize → fence → parse stages. Also: keys and e-mails never reach the log; the site data builder publishes only well-typed values and `http(s)` links, and the pages keep escaping what they insert; the excerpt agent refuses non-public addresses, redirects to them and oversized downloads; the run file is abstract-free before the workflow merges or uploads it.

**Layer 5 — operational (`tests/test_operational.py`)**

Determinism guarantees and schema-stability tests: output shapes are pinned and any field-name drift fails CI.

### Enforcement matrix

| Gate | When it runs | Layers enforced |
|---|---|---|
| `pre-commit` hook | every `git commit` | L0 + L1 (fast checks only) |
| GitHub Actions `ci.yml` | every push and PR to `main` | L0 + L1 + L2 + L3 + L4 + L5 + lint |
| GitHub Actions `ci.yml`, job `locked` | every push and PR to `main` | the full suite again on Python 3.10 with `requirements.lock` installed hash-checked, the way the discovery pod installs it |
| `make ci` | manually before pushing | same as CI |

**Total: 356 tests** across 28 files, all green on Python 3.10 and 3.11. Lint (`ruff check .`) includes the security rule set.

### Editing the taxonomy

The taxonomy and its definitions are separate files with one interface contract: names match exactly.

1. Edit `config/taxonomy.yaml` (add, rename or remove a subcategory; tune `keywords`, `excludes`, `search_name`).
2. Edit the matching entry in `scripts/taxonomy_content/<category>.py` — one `topic(...)` call per subcategory: one-line definition, when it applies and does not, user signals, `similar` / `related` neighbours, and six element notes.
3. For every new `similar` pair, add one line to `scripts/disambiguation_content.py` ("A for X; B for Y." — the reverse direction is derived).
4. Regenerate and check:

```bash
make pass-a    # build definitions + signatures from the content modules; enforce similar-edge symmetry
make pass-b    # fill the disambiguation field; auto-derive reverses
make audit
```

Both passes are **idempotent** (re-running rewrites byte-identical files) and each ends with `make validate`, so a broken pass cannot leave the files half-migrated. The content modules are the *sole source of truth* — the YAML files are derived artifacts and hand edits to them are overwritten.

## Scheduled runs

The pipeline has two halves with very different compute needs, so they run as two separate workflows:

**1. Weekly refresh — automatic, GPU-free** (`.github/workflows/weekly-refresh.yml`)

Runs every Monday on a free `ubuntu-latest` runner. It does *not* discover new papers; it keeps the existing corpus alive:

- re-pulls **citation counts** (Dimensions when a key is configured, then the Semantic Scholar batch endpoint, then OpenAlex),
- backfills **open-access PDF links** (Semantic Scholar, then Unpaywall),
- stamps a `last_refreshed` clock on each paper (the immutable `first_seen` is never touched) and appends a record to the corpus's `refreshes` history,
- rebuilds `docs/pqc_data.js` and commits `corpus.json` + the site data.

`scripts/refresh_corpus.py` is **standard-library only** — there is deliberately no `pip install` in this workflow. It is best-effort, validates before writing, and writes atomically. With an empty corpus it is a no-op. Run it locally with `make refresh`.

**2. Discovery — weekly, on your RunPod GPU** (`.github/workflows/discovery.yml`)

Finding *new* papers runs the LLM judge/screener on Ollama, which needs a GPU. This job creates a fresh RunPod pod on a schedule, runs the real pipeline on it, folds the result into `corpus.json`, commits, and terminates the pod — so the GPU only bills while a run is in flight. The judge runs on your own Ollama on the pod; nothing about paper content leaves your infrastructure.

Flow: `runpod_pod.py create` → wait for SSH → run `pod_discovery.sh` on the pod over SSH (it installs the pinned Ollama, pulls the models, clones this repository, then runs `--all`) → `scp` `latest.json` back → `merge_corpus.py` + `build_data.py` on the runner → commit → **`runpod_pod.py terminate` (runs even on failure/cancel)**.

The first successful discovery run is what populates the site.

### Weekly discovery on RunPod — one-time setup

1. **Publish the repository** on GitHub with Pages serving `docs/`. The pod clones it over HTTPS, so it must be publicly cloneable (as the base project was), or you must adapt `pod_discovery.sh` to authenticate.
2. **Secrets and variables** (Settings → Secrets and variables → Actions):

   | Name | Kind | Purpose |
   |---|---|---|
   | `RUNPOD_API_KEY` | secret, required | create / wait / terminate the pod via the RunPod REST API |
   | `OLLAMA_VERSION`, `OLLAMA_INSTALL_SHA256` | variables, required | pin the Ollama release the pod installs and its published checksum; the pod refuses to install without both |
   | `SEMANTIC_SCHOLAR_API_KEY` | secret, optional | lifts the S2 rate limit |
   | `OPENALEX_API_KEY` | secret, recommended | free key from openalex.org/settings/api. Since February 2026 OpenAlex meters usage per key; without one it still answers, on a much smaller daily allowance. Sent as a header, never in a URL |
   | `UNPAYWALL_EMAIL` | secret, optional | enables the Unpaywall OA backfill |
   | `SERPAPI_API_KEY` | secret, optional | enables the Google Scholar source |

   The SSH keypair is generated fresh on every run; there is no long-lived SSH secret.

   Until `RUNPOD_API_KEY` exists, the three scheduled attempts each Sunday finish green with a "Discovery is not configured" notice, so the repository can be published before the secrets are in place. With the key set but either Ollama variable missing, the run fails at its first step, before a pod is created.
3. **First run**: trigger it manually (Actions → discovery → Run workflow). You can override `gpu_types`, `template_id`, `image` or `config` per run.

Public-repository notes: the Actions log and the uploaded `discovery-results` artifact of a public repository are readable by other people, which is why the log is scrubbed and the artifact carries no abstracts. The pod is rented hardware: the API keys you forward and the run file it returns pass through it. The workflow tries RunPod's `SECURE` cloud first and falls back to `COMMUNITY` (machines hosted by third parties); to stay on `SECURE` only, change `POD_CLOUD_TYPE` in `discovery.yml`, at the cost of more "no capacity" skips.

Cost & safety notes: pods are created on demand and terminated at the end of every run (`if: always()`), so there is no idle GPU. If `create` finds no capacity for any listed GPU type the run skips cleanly. A full run is 74 subcategories; with the shipped `config/ci.yaml` that is at most 40 screen calls and 15 judge calls per subcategory.

### Manual discovery run (on any machine with Ollama)

```bash
pqc-retrieval run --all -c config/ci.yaml -t config/taxonomy.yaml
python merge_corpus.py --run data/output/latest.json --corpus corpus.json --snapshot-dir snapshots
python build_data.py -i corpus.json -o docs/pqc_data.js -e excerpts.json
```

GitHub Actions secrets are encrypted and are **not** exposed to pull requests from forks; both data workflows are `schedule`/`workflow_dispatch` only. Never commit a key to the repo.

## Integrating into a webapp

The run output JSON is stable and versioned (`schema_version`); its shape is defined by `RetrievalRun` in `src/pqc_retrieval/models.py` and pinned by `tests/test_operational.py`. The durable corpus (`corpus.json`) is paper-centric: one entry per unique paper with a list of `placements`, and no abstracts.

## License

MIT
