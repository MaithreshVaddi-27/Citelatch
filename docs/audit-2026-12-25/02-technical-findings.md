# 02 — Technical findings (backend + security + infra)

Severity: **P0** blocker · **P1** essential · **P2** important · **P3** improvement.
Labels: VERIFIED / PARTIAL / DEFECTIVE as defined in README.

## P0 — fix before any release claim

| # | Finding | Evidence | Label |
|---|---|---|---|
| T-01 | **HEAD CI red.** Run `51575505329` @ `68d3413` = failure (macOS leg cancelled, 8 jobs incl. tests/lint/e2e/docker passed; `cancel-in-progress:true` at `ci.yml:13-15` causes frequent cancels). Security workflow @ HEAD all-green. "CI 11/11" in `docs/final-audit/` was @ `507c114`. **FIXED 2026-12-25 (`e04feae`):** CI run `51742529192` **11/11 `success`** (incl. macOS + Windows smoke, Playwright/k6, Docker) and Security run `51742529248` **4/4 `success`**. | GitHub runs `51742529192`, `51742529248` | **FIXED** |
| T-02 | **Paper mislabels v1.33 results as v1.36** (`main.tex:235`, repeated in SoftwareX/IEEE drafts). True v1.36: MLX 21/27 cit null 10.22s; Llama 16/27 cit 0.5 15.09s. **FIXED 2026-12-25 (Option A relabel):** `main.tex:235` now "at configuration 1.33"; IEEE Table III caption "Dec 23, config 1.33"; both PDFs rebuilt + text-verified. Numbers intentionally unchanged (they are correct v1.33 values). Updating to true v1.36/v1.39 numbers deferred to P0-2 freeze. | `baseline-20261223/*` vs `baseline-20261224-v136/*`; eval-report:21-23 | DEFECTIVE → **FIXED** |

## P1 — essential

| # | Finding | Evidence | Label |
|---|---|---|---|
| F-02 | **Compose shadows `.env` Mongo URI.** `environment: MONGODB_URI: ${DOCKER_MONGODB_URI:-mongodb://host.docker.internal:27017}` overrides root `.env` (even Atlas `mongodb+srv://`) because compose `environment` beats `env_file`. **FIXED 2026-12-25:** compose now passes `DOCKER_MONGODB_URI` only, and `_resolve_mongodb_uri` preserves remote/Atlas URIs while rewriting single-host loopback `localhost`/`127.0.0.1` to `host.docker.internal` inside Docker (`test_hardening_2026_12_25.py`). | `docker-compose.yml:84-88`; `client.py` | **FIXED** |
| F-01 | **Docker Mongo write concern.** Original audit hypothesized `host.docker.internal` + `w=majority` breaks standalone host `mongod`. Empirical repro (2026-12-25) disproved CRUD failure on modern standalone MongoDB (`mongod v9.0.9` & Docker `mongo:7` both accepted `w='majority'` + `retryWrites=True`), and caught that substring `is_local` in `11f2826` weakened durability on replica sets / hosts containing `localhost`/`host.docker.internal`. **FIXED 2026-12-25:** `_is_local_mongo_host` now parses hostname strictly via `urlsplit` for **timeouts only** (3 s vs 10 s); `w='majority'` + `retryWrites=True` stay enabled by default unless explicitly overridden in the URI query string; `_host_hint` reports `effective_uri`. Verified via unit + live `mongod` tests (`test_hardening_2026_12_25.py`, 15/15) AND full Docker Option A (`docker compose build api` 84.8 s, `WriteConcern(w='majority')` + `retry_writes=True`, CRUD, restart persistence, `mongod` stop `503` → restart `200`, `web` HTTP `200`, `api` 371.6 MiB / `web` 322.2 MiB); CI `compose-smoke` extended with CRUD + restart + Qdrant `503→200`. | `client.py`; `test_hardening_2026_12_25.py`; `ci.yml` | **FIXED** |
| F-03 | **Internal ingest endpoint lies.** Returns `{"status":"queued"}` but never schedules indexing; doc stuck `pending` forever. Docstring tenant claim also stale. **FIXED 2026-12-25 (`cf8aa61`, `8900854`):** removed stub route and updated `test_redteam.py`. | `api/v1/internal.py`; `test_redteam.py` | **FIXED** |
| F-04 | **Cold-start 422 race.** Model validation reads discovery cache only, never triggers discovery; warmup is an unawaited task whose first step takes ~4 s. First query after boot ⇒ spurious "No models discovered". **FIXED 2026-12-25:** `lifespan` now runs bounded (4 s) `seed_local_model_discovery` before `yield` when the active local provider's cache is empty on cold start, skipping duplicate background discovery (`test_hardening_2026_12_25.py`). | `main.py`; `test_hardening_2026_12_25.py` | **FIXED** |
| F-05 | **`EMBEDDING_DIM` env trap.** Env can override declared dim; Qdrant collection created at wrong size; mismatch surfaces only as failed upserts. Nothing validates emitted vector length. **FIXED 2026-12-25:** `_encode_batch` now validates `embeddings.shape[1] == self.embedding_dim` (`test_hardening_2026_12_25.py`). | `model_config.py:257-261`; `qdrant/__init__.py:193`; `engine.py:248-252` | **FIXED** |
| I-01 | **No Mongo service in compose; no web prod image.** Compose assumes host Mongo (`:86`); web service = stock node running Vite dev server **as root** with writable bind mount (`:111-120`). README presents Compose as deployment path; docs correctly say dev-only. | `docker-compose.yml:86,111-120`; `docs/deployment/README.md:3` | VERIFIED |
| I-02 | **Images pinned by tag only, never digest** (`python:3.11-slim`, `qdrant:v1.10.1`, `node:22-alpine`, `mongo:7`); builder `pip install uv` unpinned (`Dockerfile:27`). Empty `QDRANT_API_KEY` ⇒ unauthenticated Qdrant (loopback-bound, local-only exposure). **PARTIAL 2026-12-25:** `Dockerfile:27` now pins `uv==0.14.0`; base image digest pinning remains open. | `docker-compose.yml:19,28,112,120`; `Dockerfile:15,27,45` | PARTIAL |
| I-03 | **CI tests a different graph than production.** Backend CI: `pip install -e ".[dev]"` from loose `>=` ranges; shipped image: `uv sync --locked`. Security workflow correctly uses `uv export --frozen`. | `ci.yml:77,241,310` vs `Dockerfile:42`; `pyproject.toml:9-104` | VERIFIED |
| I-04 | **Embedding export unpinned.** Reranker pins HF revision; embedding export resolves model with **no revision** — HF `main` can drift under a stranger. **FIXED 2026-12-25:** pinned `DEFAULT_MODEL_NAME` export to `HF_TOKENIZER_REVISION` (`5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`, matching `settings.py:147`). | `scripts/setup/export_bge_onnx.py:47-53` | **FIXED** |
| S-01 | **Staging credentialed CORS.** Non-prod adds regex allowing **any** `*.vercel.app/*.netlify.app/*.pages.dev` as credentialed origin. **FIXED 2026-12-25:** wildcard regex restricted to `settings.is_development()` (`test_hardening_2026_12_25.py`). | `main.py:591-594` | **FIXED** |

## P2 — important

| # | Finding | Evidence | Label |
|---|---|---|---|
| F-06 | Empty-KB specific diagnosis (`RETRIEVAL_FAILURE`, "0 indexed chunks") overwritten by generic FAILED/"No claims extracted" in verdict recompute. **FIXED 2026-12-25:** preserved in `verdict_from_state` (`test_hardening_2026_12_25.py`). | `nodes/retrieval.py:390-394`; `verdict.py:536-552` | **FIXED** |
| F-07 | **Context compression = dead config.** `optimization.context_compression_*` has zero callers. Enabling changes nothing. | `models.yaml`; `model_config.py:876-905` (definitions+test only) | DEFECTIVE |
| F-08 | **Fused decompose+verify unreachable for all shipped local defaults.** Gate needs not-small ∧ not-reasoning; granite4.2:3b, gemma3:1b, LFM2.5-1.2B, Llama-3.2-3B, SmolLM3-3B all classify small (granite also reasoning). `fused_decompose_verify:true` in yaml misleads default installs. Executed classification probe. | `orchestrator.py:295-301` | VERIFIED |
| F-09 | Recovery strategy has no case for `VERIFICATION_UNAVAILABLE`/`GENERATION_DEGENERATE` ⇒ useless query-rewrite round on verifier outage. `RETRIEVAL_OUTAGE→query_rewrite` dead (node already exhausts attempts). | `recovery.py:156-171`; `nodes/verification.py:48` | VERIFIED |
| F-10 | Chunking-strategy singleton never reloads; yaml edits silently ignored until restart (config otherwise mtime-reloaded). | `chunking_strategies.py:396-402` | VERIFIED |
| F-11 | Re-ingest leaves stale Qdrant points (same doc_id reused, old points never deleted). Impact: wasted top-k, degraded recall; integrity audit drops them at serve time. | `kb_service.py:240-264`; `pipeline.py:158,298-300` | VERIFIED |
| F-12 | Retrieval self-heal indexes chunks from failed ingests (heals on Mongo count, ignores `ingestion_status`; Mongo written before Qdrant). | `nodes/retrieval.py:244-262`; `pipeline.py:218-219` | PARTIAL |
| F-13 | Tavily failure invisible in UI trace (returns `[]`; server log only; `web_search.started` with no completion). | `search_service.py:149-158`; `nodes/retrieval.py:478-479` | VERIFIED |
| F-14 | Tenant isolation at query time = collection-name only; Qdrant dense/sparse queries carry no `kb_id/user_id` payload filter; payload ids never verified on read. `list_analysis_claims(user_id_str)` ignores its param (guarded by callers today). | `retriever.py:156-164,232-240`; `claims_evidence.py:50-60` | PARTIAL |
| S-02 | **Rate limiting is per-process in-memory** (global 240/min + slowapi auth limits). Replicas multiply budget. Mitigated only by `--workers 1` everywhere; Mongo lockout is real backstop. Honestly documented. | `rate_limiting.py:131-143,190-233`; `security-controls.md:14` | VERIFIED |
| F-15 | JWT placeholder secret accepted in `development` **and `staging`** (length-only check; prefix rejection prod-only). **FIXED 2026-12-25:** placeholder rejected in both `staging` and `production` (`test_hardening_2026_12_25.py`). | `settings.py:282-294`; `.env.example:17` | **FIXED** |
| F-16 | Login lockout IP = direct peer, not proxy-aware (`auth.py:49`). Behind Render/Cloudflare: shared bucket; one account's failures lock it for all users behind proxy. Read-then-`$inc` race; bare-email check dead. | `auth.py:49`; `auth_service.py:105,116-143` | VERIFIED |
| F-17 | PyTorch reranker path rebuilds `CrossEncoder` every call (no cache; ONNX path caches). | `model_registry.py:473-495` vs `443-451` | VERIFIED |
| F-18 | Dense query embedding silently capped at 128 tokens while schema allows ~500-token queries. Sparse leg sees all; dense doesn't. | `engine.py:228` | VERIFIED |
| F-19 | Reranker "enabled" can silently mean plain RRF (missing ONNX ⇒ None ⇒ RRF order); status still reports enabled; no weights flag exposed to API. | `model_registry.py:436-471,521-522`; `reranker.py:89-91` | VERIFIED |
| F-20 | MCP token revocation skipped when Mongo disconnected; DB-free tools then accept revoked tokens. `local_llm_status` never permission-checked. **FIXED 2026-12-25:** fails closed when disconnected; `local_llm_status` enforces `llm:chat` (`test_hardening_2026_12_25.py`). | `mcp/server.py:198,251-263,395-400` | **FIXED** |
| F-21 | Mock-awareness in production paths (`hasattr(get_llm,"assert_called")` etc.). Plain monkeypatch silently ignored; tests pass only via `MagicMock`. Fragile test/prod coupling. | `runtime.py:126-131`; `nodes/verification.py:150-175`; `pipeline.py:812-819` | VERIFIED |
| I-05 | Hidden eval switches absent from `.env.example`: `VERIFICATION_ENABLED`, `TEMPORAL_FILTER_ENABLED`, `RECOVERY_MAX_ATTEMPTS`, `COOKIE_SECURE`, `JWT_ISSUER/AUDIENCE`, lockout knobs, etc. **FIXED 2026-12-25:** documented (commented, with `VERIFICATION_ENABLED=0` warning) in `.env.example`. | `settings.py:137-142`; `.env.example:213-223` | **FIXED** |
| F-30 | AV scan is EICAR self-test only in shipped deps (`pyclamd` absent from `pyproject.toml`). Real malware undetected; documented. | `parser.py:578-620` | VERIFIED |

## P3 — improvements / hygiene

- **Dead code (grep-verified):** `edges.should_verify` (`edges.py:24-26`), `recovery._terminal_llm_failure` (`recovery.py:174-179`), `chunker.chunk_by_strategy` (`chunker.py:127-138`), `page_images.extract_page_images` alias (`page_images.py:147-149`), test-only `execute_web_search` (`search_service.py`). (F-22)
- **Duplicated infra:** `orchestrator.py:111-192` redefines `pipeline/infra.py:31-112` helpers; dead `_structured_verifier` copy. Drift risk between two timeout impls. (F-23)
- **Vacuous budgets at shipped defaults:** recovery token budget admitted vacuous (`llm_ledger.py:4-15`); with `max_recovery_attempts=1` neither token nor latency budget can fire; reranker tier depth `min(20,max(20,…))≡20` (`reranker.py:84`). (F-24)
- **Inconsistent RRF tie-break:** retriever id-descending (`retriever.py:322`) vs fan-out id-ascending (`router.py:173-179`). (F-25)
- **Refusal/responsiveness heuristics:** refusal regex matches mid-answer ("cannot provide X, but…" ⇒ refusal); responsiveness passes on ONE shared token. (F-26, PARTIAL)
- **Silent drops/caps:** SSE queue-full drops (`sse.py:50-53`); claim/evidence lists ≤1000 analyses; dossier 200/200 caps; conflict scan ≤500 docs — no truncation flags. (F-27/F-28)
- **Config drift (minor):** `TRUSTED_PROXIES` has no Settings field (works via environ export); `SEARCH_PROVIDER` ignored (always Tavily); Docker `get_ports()` returns `{}` (ports.yaml not in image). (F-29)
- **Races (minor):** KB collection check-then-create (`qdrant/__init__.py:142-172`); lock-free graph singleton (`graph/__init__.py:97-102`, benign). (F-31, PARTIAL)
- **Version/doc drift:** app `0.1.0` vs config `1.39` (separate axes, OK); README 1.36 prompt claim stale for llama_cpp (reverted to XML in 1.37, `prompt.py:191-194`); `gemini-4-hydrogen` allowlisted but unverifiable vs live API; `CITATION.cff` v1.0.0 vs app 0.1.0; 5 personal Gmails published in CITATION.cff. (F-32)
- **Withheld raw answers persisted at rest** (`answer_withheld`, `pipeline.py:1056`) — audit value vs retention risk; product decision. (F-33)
- **SSRF surface is tiny** (Tavily only, no user URL-fetch endpoint) but `sanitize_url` does no DNS resolution — public name → `169.254.169.254` passes; impact limited since URLs are cited, not fetched. (`search_service.py:38-80`, VERIFIED)
- **Legacy >72-byte passwords truncated on verify** (explicit, documented). (`security.py:55-66`, VERIFIED)
- **Two divergent setup flows:** `setup.sh` (pip+uvicorn --reload) vs README (`uv sync --frozen` + `serve.py`). (`setup.sh:58,69,140`, VERIFIED)
- **`experiments/scripts/` Ruff debt:** 99 errors outside CI lint scope (per `remaining-issues.md:23`).

## What is genuinely strong (VERIFIED — keep)

- Auth: bcrypt cost 12 + 72-byte reject, HS256-only with iss/aud/exp/jti, Mongo TTL denylist, token-type separation, 60-min access, **no refresh token** (re-login; security-positive), dummy-hash timing defence.
- CSRF double-submit with constant-time compare; Bearer-exempt correctly (no ambient credential).
- Headers/CORS (prod): explicit origins, DENY framing, nosniff, strict CSP, HSTS, `/docs` off outside dev.
- Uploads: traversal-safe names, 20 MB streaming abort, extension allowlist doc-revalidated, magic bytes, DOCX zip-bomb caps, `defusedxml`, page-image containment.
- CI (when green): SHA-pinned actions, `contents:read`, ruff+format, mypy ratchet ceiling **0**, pytest cov floor 78%, Vitest/Playwright, k6 checksum-verified, Trivy SARIF, gitleaks full-history, pip-audit on locked graph, `npm audit` gate.
- Repo hygiene: `.env` untracked (mode 0600 locally), 430 MB ALCE tar gitignored (largest tracked file 4.5 MB), `.gitleaksignore` narrowly scoped.

## Test-suite reality check

68 files in `apps/api/tests/`; 57 use Mock/patch/monkeypatch; stores faked with hand-rolled cursors;
LLMs are MagicMock/AsyncMock/fake sessions. Executed during audit: `test_router.py` 21 passed;
slowapi login-limit live probe behaved (401×5 → 429). **No live Mongo/Qdrant/ONNX integration test exists** —
Docker write-concern path (F-01) and MLX payload tolerance (`llama_cpp.py:121-130` sends llama.cpp fields
to `mlx_lm.server`) remain **UNVERIFIED** against running infrastructure. Passing unit tests ≠ product correctness.
