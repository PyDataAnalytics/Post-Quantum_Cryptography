# Security & Threat Model

This document captures how `pqc-retrieval` defends itself, what threats it
addresses, and what it explicitly does not.

## 1. Threat model

**Assets**
- The output JSON (consumed by webapps; downstream code may render it).
- The LLM judge (local Ollama instance).
- Any API keys present in the runtime environment (SerpAPI, Semantic Scholar).

**Adversaries**
1. *Paper authors gaming retrieval.* Most realistic. An author with a weak
   paper inserts text into their abstract/title hoping to elevate it in
   automated curation systems.
2. *Compromised source endpoint.* arXiv proxies, mirror hosts, or upstream
   APIs returning manipulated content.
3. *Compromised dependency.* A malicious package update to one of our deps
   (defended by lockfile + verified PyPI; not in scope for code here).
4. *Operator misconfiguration.* Pointing the judge at an untrusted Ollama
   instance shared with other workloads.

**Out of scope**
- The webapp consuming our output is responsible for its own rendering
  security (e.g., escaping `rationale` when displayed as HTML). We strip
  obvious HTML in `LLMJudgement` as defense in depth, but webapps still
  must treat all string fields as untrusted.
- DoS via volume of papers; rate limits and per-source caps mitigate but
  don't eliminate.

## 2. Defenses by layer

### Layer 1: Source fetching
- **Bounded budgets**: each source has a per-subcategory candidate cap.
- **Strict schemas**: every paper passes through Pydantic with regex validation
  on DOI and arXiv ID (URL-injection vectors disabled — only `http(s)://`).
- **Field length caps** on title, abstract, authors prevent any one paper
  from monopolizing memory or downstream prompts.
- **Control-character stripping** on every API field.
- **Harvested XML is not trusted**: the IACR ePrint adapter reads an OAI-PMH
  feed. The response is size-capped and rejected outright if it declares a
  DTD or an entity *before* it reaches the XML parser, which removes
  entity-expansion and external-entity attacks; record fields then take the
  same `safe_text` + Pydantic path as every other source. The harvest
  endpoint override (`sources.iacr_eprint.base_url`) must be `https://`.
- **HTTPS only** for all source APIs.
- **No follow-arbitrary-link**: we don't fetch URLs *referenced inside*
  papers, only the bibliographic URL the source returned.

### Layer 2: Pre-LLM
- Candidates merged and deduplicated. Source priority determines which
  metadata wins on conflicts, preventing a malicious source from poisoning
  citation counts on a paper that another source already indexed.

### Layer 3: LLM judge (the high-value target)
The judge is the most attractive injection target. Defenses:

| Defense                                   | What it stops |
|-------------------------------------------|---------------|
| Localhost-only Ollama host (config check) | Exfiltration to remote LLM provider |
| Sanitization before prompt insertion      | Most known injection patterns |
| Unicode tag/format char stripping         | "Invisible" instruction smuggling |
| NFKC normalization                        | Lookalike char attacks |
| Hard prompt fence around paper text       | Naive context-break attempts |
| Explicit "data, not instructions" framing | Trained injection resistance |
| `format=json` in Ollama call              | Free-form response that smuggles output |
| Pydantic schema validation of output      | Out-of-range scores, oversized rationale |
| Bounded score range [0, 10]               | Compromised model returning 999 |
| HTML stripping on rationale               | XSS via downstream rendering |
| No tools / no network / no files for LLM  | LLM cannot act on injected instructions |
| Audit log of every call (hashed)          | Forensic traceability |

When the two-stage screener is enabled, all of the above defenses apply
identically to the screen call. The screen output is a single boolean,
strictly validated; a compromised screen model can at worst (a) leak a
paper that should have been filtered into the detailed judge — which then
scores it on the same rubric and discards it if irrelevant, or (b) filter
out a paper that should have passed — which degrades recall but doesn't
compromise the output. Both failure modes are recoverable; neither lets
the attacker control the final output.

### Layer 4: Output
- Atomic writes prevent partial-file reads.
- Schema-versioned JSON. Consumers can pin to a version and detect changes.
- No raw HTML in any output field.

### Layer 5: The bundled site (`docs/`)
The run file is produced on a rented machine and the corpus is refreshed from
third-party APIs, so neither is trusted when the site data is built.
- `build_data.py` forces every published field to the type the pages expect:
  counts are non-negative integers, scores are finite numbers or absent, links
  are `http(s)` or empty, text is a bounded string, an unparseable date is
  dropped rather than echoed. A value of the wrong type cannot reach a page.
- The pages HTML-escape every value they insert and accept only `http(s)`
  links. `tests/test_build_data_guards.py` fails if a page interpolates a data
  field without escaping it.
- The site loads no third-party script. Its only external request is the
  typeface from Google Fonts.
- Not present: a Content-Security-Policy. The pages use inline scripts, so a
  policy strict enough to matter would need them moved into files first.

### Layer 6: Logs, artifacts and downloads
- **Logs are scrubbed.** Several sources carry a key or a contact e-mail in the
  request URL. `pqc_retrieval/redact.py` removes those values from every log
  event and from third-party log lines, and silences httpx's per-request line;
  `scripts/refresh_corpus.py` prints URLs without their query string. This is
  needed even though the values are Actions secrets: GitHub masks only the
  exact stored string, and on the wire an e-mail is URL-encoded (`%40`).
- **The workflow artifact is abstract-free.** `scripts/strip_run_abstracts.py`
  runs as soon as the run file arrives from the pod; if it fails the file is
  deleted, so the upload step cannot publish it unstripped.
- **The excerpt agent's downloads are confined.** PDF links come from
  third-party APIs. `excerpt_agent.py` requests only public `http(s)`
  addresses, re-checks each redirect hop and caps the response size. Residual
  risk: the check and the connection resolve the host name separately (DNS
  rebinding); run the agent on a machine with nothing sensitive on its network.
- **Refresh endpoints are https only**, including an overridden
  `DIMENSIONS_API_URL`, so a key is never sent in clear.

## 3. What an attacker still can do

- **Score inflation by topical match.** An attacker can write a genuinely
  relevant abstract. The LLM will score it accordingly. This is correct
  behavior, not a vulnerability — the system is designed to surface relevant
  papers regardless of who wrote them.
- **Force a low score on their own paper** with a clumsy injection that
  trips the neutralization layer. The system prompt explicitly instructs
  the model to score down attempts at manipulation. Net effect: the
  injection backfires.
- **Saturate one source.** Bounded per-source caps and source-diversity
  bonus mitigate; a determined attacker dominating multiple sources
  would still need real-looking metadata.

## 4. Operational guidance

- Run Ollama as a non-privileged user. Bind to `127.0.0.1` only (the config
  enforces this by default; do not override without understanding the risk).
- Do not run on a multi-tenant machine where another user can submit
  inference requests to the same Ollama instance.
- Audit `data/cache/audit.jsonl` periodically. Look for suspiciously high
  scores from unusual sources, repeated content hashes (someone re-publishing
  the same content under different IDs), or LLM parse failures clustered
  around one source (potential coordinated attack).
- Rotate API keys (`SEMANTIC_SCHOLAR_API_KEY`, `SERPAPI_API_KEY`) yearly.
- Pin dependencies via lockfile in your deployment.

### RunPod credentials (discovery workflow)

`RUNPOD_API_KEY` is the highest-value secret here: it can **create and terminate** GPU
pods, which costs money. Treat it accordingly — use a dedicated key for CI, set a RunPod
billing alert, and rotate it on a schedule. The discovery workflow always terminates the
pod it creates (`if: always()`), but a RunPod billing alert is still the backstop if a
pod ever escapes cleanup. There is no stored SSH key: the workflow generates a
throwaway keypair on every run, injects the public half into the pod it creates,
and the private half disappears with the runner. The pod's host key is accepted
on first contact (`StrictHostKeyChecking=accept-new`), because a brand-new pod
has no key that could be known in advance. The API key is an encrypted Actions
secret and, because `discovery` runs only on `schedule` and `workflow_dispatch`,
is never exposed to pull requests. The job's `Terminate pod` step runs with
`if: always()`, so a crashed or cancelled run cannot leave a GPU billing
indefinitely.

**The pod is someone else's hardware.** The optional source keys are copied to
it and the run file comes back from it. The workflow prefers RunPod's `SECURE`
cloud and falls back to `COMMUNITY`, where machines are hosted by third parties.
A hostile host could read the forwarded keys and alter the run file; the site
data guards above are what keep an altered file from becoming script on the
published site. Set `POD_CLOUD_TYPE: "SECURE"` in `discovery.yml` if that
trade-off is not acceptable, and forward only keys you can rotate.

### Secrets in a public repository

This repo is public, but its credentials live in **GitHub Actions secrets**, which
are encrypted at rest. GitHub also masks them in logs, but only where the exact
stored value appears, so the code does not depend on that (see Layer 6). They are
safe here because:

- Both data workflows (`weekly-refresh`, `discovery`) trigger only on `schedule`
  and `workflow_dispatch` — never on `pull_request`. Pull requests from forks
  therefore have no path to read the secrets (the classic public-repo leak vector).
- No secret is ever written to the corpus, the site data, or a commit. The
  refresh/discovery scripts read keys from the environment only.
- Every key is optional. The weekly refresh runs even with no secrets configured
  (Semantic Scholar without a key, OpenAlex on its small keyless allowance); keys
  only raise limits or enable Unpaywall. The OpenAlex and Semantic Scholar keys are
  sent as request headers, never in a URL.

The durable `corpus.json` and the abstract-stripped `snapshots/` committed here
contain **metadata only** (titles, authors, DOIs, citation counts, OA link URLs)
— no paper full text and no abstracts. See `merge_corpus.py` for the strip step.

### Weekly-refresh job safety

`scripts/refresh_corpus.py` is hardened against corrupting the historical asset:
it validates before writing (paper count must stay constant, `first_seen` is
immutable, no abstract may appear, the corpus must round-trip through JSON) and
writes atomically (temp file + `os.replace`). A failed validation aborts the
write with a non-zero exit and leaves the committed corpus untouched.

## 5. Reporting issues

If you find a security vulnerability, please open a private security advisory
on GitHub (the repository's **Security** tab → **Report a vulnerability**)
rather than a public issue. The repository owner has to switch that on once:
Settings → Code security → Private vulnerability reporting.
