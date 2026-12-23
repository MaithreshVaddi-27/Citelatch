# TrustRAG — Deep Technical Audit (2026-12-12, second investigation)

> **Branch:** `feature/trustrag-refined` · **HEAD:** `22c0211` · **Host:** Apple M2, 8 GB RAM, arm64 (verified `sysctl`)
> **Mode:** read-only investigation + live test re-runs. No application code changed.
> **Supersedes:** stale status text in older audits; preserves their artifact-backed numbers.
> **Evidence rule:** every number below traces to a file or a command run in this pass.

---

## 1. End-to-end trace (verified in code, not just docs)

```
Upload → parse (+OCR fallback) → normalize/zone → chunk → embed (ONNX BGE)
  → Qdrant per-KB (dense 384-d + sparse-text/IDF)
Query → deterministic router → hybrid retrieve (dense+sparse, RRF, temporal filter)
  → [optional rerank, OFF by default] → integrity audit (SHA-256) → serve ≤8 chunks
  → generate grounded answer ([Segment N] markers) → decompose → NLI verify
  → verdict (coverage/contradiction thresholds) → diagnose → bounded recovery (≤2)
  → re-verify loop → ANSWER / ABSTAIN + reliability score + SSE trace + Mongo records
```

LangGraph wiring verified: `apps/api/app/rag/agent/graph/build.py:116-135`
(nodes: retrieval → generation → verification → conditional recovery → retrieval;
`should_recover`/`should_end` in `edges.py`). State is a single mutable
`AgentState` TypedDict (`state.py:27-75`) — no checkpointing, no secrets in state.
Recovery budget: ≤2 attempts, ≤2000 tokens, ≤180 s in-node, ≤600 s whole-analysis
(`apps/api/config/models.yaml:264-302`, config v1.30).

| Stage | Key files | Verified behaviour |
|---|---|---|
| Ingestion | `rag/ingestion/{pipeline,parser,chunker,ocr}.py` | 8 formats; OCR only when native <50 chars/page, <0.5 conf dropped; 4 chunking strategies, default sliding-window 512/64 |
| Embedding | `llm/onnx_embeddings.py`, `rag/embedding/` | `BAAI/bge-small-en-v1.5` ONNX CPU-only, torch-free; query/document prefix asymmetry handled via `embed_query` (see §3) |
| Retrieval | `rag/retrieval/retriever.py` (477L), `rag/agent/router.py` | Dense k=20 + sparse k=20 in parallel, 45 s branch / 60 s hybrid timeouts; **either branch timing out = hard outage** (`RetrievalOutageError`), never silent partial evidence; RRF k=60, width 20; temporal filter drops out-of-window + orphan chunks, **fails open when `document_id` is null** (`retriever.py:384-387`) |
| Router | `rag/agent/router.py:121-152` | Regex-only SIMPLE/TEMPORAL/COMPARISON/COMPLEX, fan-out ≤3, deterministic tie-breaks; unsplittable falls back to SIMPLE (can only equal/widen) |
| Reranker | `rag/retrieval/{reranker,onnx_reranker}.py` | `ms-marco-MiniLM-L-6-v2` ONNX int8, `enabled:false` default; fails closed to RRF order when artifact missing; depth floored at fusion width |
| Generation | `rag/generation/{runtime,prompt,context}.py` via shims | `[Segment N]` pinning, unserved markers stripped, reader answer marker-free, `answer_cited` retained; evidence fenced as untrusted; injection stripping in prompt path |
| Verification | `rag/verification/{verifier,verdict,integrity}.py` + `pipeline/{orchestrator,nli,decomposition,retrieval}.py` | Fused decompose+verify (skipped for small/reasoning models) → two-step fallback → batch NLI (retry once) → per-claim fallback (≤8, ledger-capped) → `UNCHECKED` never auto-NEUTRAL; NEUTRAL targeted retrieval ≤3/analysis, CONTRADICTED never re-searched; SUPPORTED/CONTRADICTED without verifier citation downgraded to `UNCHECKED` (`orchestrator.py:564-567`) |
| Verdict | `rag/verification/verdict.py:323-468` | PASS iff coverage ≥0.80 and contradiction ≤0.20; score = coverage×(1−contradiction) — heuristic, explicitly **not** a calibrated probability (`models.yaml:253-255`); refusal regex gate; non-responsive-answer gate (token-overlap heuristic); `VERIFICATION_UNAVAILABLE` vs `LOW_COVERAGE` split is correct and well-tested |
| Integrity | `rag/verification/integrity.py` (99L) | SHA-256 served-chunk vs Mongo `document_chunks.text_hash`; web chunks → `EXTERNAL_UNAUDITED`; missing ref → `CORRUPTED`. **Self-referential:** proves served text matches ingest-time text, not that ingest-time text was true (see §4) |
| Recovery | `graph/nodes/recovery.py` (545L) | Diagnosis→strategy map (retrieval→rewrite, low-coverage/conflict→re-retrieve, verification/generation→regenerate); budget-checked before each round; prior verdict snapshotted/restored so a failed recovery does not erase earned PASS; token accounting is a char/4 estimate (`recovery.py:444-446`) — labelled as estimate in `llm_ledger` |
| Persistence | Mongo (`persistence/mongodb/`) + Qdrant per-KB `kb_{id}` | Ownership enforced server-side; snapshots/rollback; trace events persisted (SSE recovery source) |
| API/MCP/SSE | `api/v1/*`, `mcp/server.py`, `services/sse.py` | REST + JSON-RPC MCP + SSE subscribe-then-replay; JWT HS256 (`iss`/`aud`, JTI denylist), bcrypt, login lockout, per-route rate limits, cookie+CSRF (Bearer retained) |
| Frontend | `apps/web/src/` (15.6k LOC) | React 18 workbench: claim inspector, evidence viewer, SHA viewer, trace timeline; `claimState.js` single-source predicates |

## 2. Test & runtime evidence (this pass)

| Check | Result | Command |
|---|---|---|
| Backend | **1010 passed**, 9 warnings, 22.3 s | `cd apps/api && .venv/bin/python -m pytest -q --no-cov` |
| Frontend | **112 passed** (24 files) | `cd apps/web && npm test -- --run` |
| Doctor | PASS×9 (ports, env, venv, npm, deps, proxy, ONNX, mongod bin, ollama bin); live services DOWN (expected: stack off) | `python3 scripts/serve.py doctor` |
| Coverage | Prior measured 82.56% (`--cov-fail-under=78` gate exists); **not re-measured this pass** (no `--cov` run — macOS teardown SIGABRT history, see below) | — |
| Live E2E (Playwright/k6/Docker) | **Not re-run this pass** (stack down; Docker daemon unavailable in prior audit env too). Prior-session claims rest on CI + prior session, not fresh evidence here. | — |

No TODO/FIXME in `apps/` (grep clean). Scale: backend 24,245 LOC Python, frontend 15,648 LOC.

## 3. Claim-vs-code verification

| Documented claim | Verdict | Evidence |
|---|---|---|
| 8-stage LangGraph pipeline with bounded recovery + abstention | **Verified** | `build.py`, `edges.py`, `recovery.py`; pilot traces in `experiments/results/gate3-lite/` |
| Hybrid dense+BM25/RRF, deterministic router | **Verified** | `retriever.py`, `router.py`; fixture served-recall 1.0 (saturated, § eval report) |
| Claim-level NLI verification, decoupled verifier | **Partially misleading** | Verifier is a separate *call* with its own config knob, but defaults resolve to the **same provider+model as the generator** per provider (`models.yaml:60-73` vs `111-117`; `model_registry.py:210-284`). On an 8 GB single-server host a truly independent verifier (second server) is infeasible; paper wording "decoupled" must be narrowed to "separately prompted/invoked" unless a different-model leg is run. **P0 claim correction.** |
| SHA-256 evidence-integrity audit | **Verified mechanically, overstated semantically** | `integrity.py` compares Qdrant-served text to Mongo hash of the *same ingest*. Detects post-ingest drift/tamper of the store; certifies nothing about source truth or poisoned ingest. Paper already states this limit — keep it prominent. |
| Temporal validity + conflict exposure | **Verified for dated docs; narrow** | `apply_temporal_filtering` drops out-of-window/orphans; conflict exposure needs `effective_from/until` metadata that most real corpora lack. No experiment yet shows wrong-version detection improves (H2 untested). |
| Reranker improves quality | **Refuted at pilot scale** | RGB refine: rerank significantly *harms* MRR (−0.073 [−0.104,−0.040]); fixture pilot: identical keyword-hit (0 discordant pairs, p=1.0) at +54% median latency. Default-off is correct; do not claim benefit. |
| Local-first, zero keys default | **Verified** | MLX/llama.cpp/Ollama defaults; ONNX torch-free; Gemini/Tavily opt-in extras |
| Reliability score | **Verified as heuristic; must never be sold as probability** | `models.yaml:253-255`, `verdict.py:436`. AUARC pilot uses system-internal confidence (self-referential caveat stands). |

## 4. Defects vs enhancements (separated)

**Functional defects / fragile spots (fix before research claims):**

1. **Verifier≠generator in name only (P0, research validity).** Same-model self-judging risk: generator and verifier share weights/prompt biases. Any "decoupled verification improves precision" claim is invalid until a different-model (or frontier-API) verifier leg runs under identical budgets. Files: `models.yaml`, `model_registry.py`, paper §System.
2. **Temporal fail-open for null `document_id`** (`retriever.py:384-387`): legacy/web points bypass temporal+provenance checks silently. Acceptable for web citations if labelled `EXTERNAL_UNAUDITED`, but KB points with null doc_id should fail closed or be explicitly counted in traces.
3. **Recovery token budget is an estimate** (`recovery.py:444-446`, chars/4 + 100). Fine locally; cloud spend guard must use provider-reported usage (`llm_ledger.py` cloud cap 24 calls exists — keep both, label which bound fired).
4. **Responsiveness gate is lexical** (`verdict.py:208-257`): 1-token overlap passes. Catches the observed gemma-1B failure mode, but is gameable and unvalidated as a metric. Treat as safety heuristic, not evaluation signal.
5. **God files** (deferral agreed in prior audits, still true): `services/pipeline.py` 1206L, `config/model_config.py` 972L, `kb_service.py` 788L, `main.py` 627L. Patch-target churn in tests is the stated reason; split only with test-shim migration, not opportunistically.
6. **Freeze manifest staleness risk:** manifest on disk is clean-tree at `91b09a4`, but HEAD is `22c0211` (paper-only commits). Any submission must re-freeze at the submission commit (`scripts/... freeze_manifest`), else "dirty" claims are false.
7. **Spec drift:** `docs/architecture/specifications.md` still carries Gemini-era §7/§35 language (noted in prior independent audit M-1). Low effort, high confusion cost — align or annotate as historical.

**Enhancements (not defects):** larger verifier model leg; calibrated reliability (isotonic/Platt on human labels); ALCE official scorer; chunking-strategy ablation; cross-embedding study. See `product-improvement-roadmap.md`.

## 5. Security spot-checks (not a pentest)

Sound: server-side KB ownership, JWT `iss`/`aud`+JTI revocation, bcrypt, rate limits with trusted-proxy handling, loopback binds, SSRF DNS/IP pinning for web search, prompt fences + injection stripping, scoped MCP service tokens, SHA-pinned CI actions. Watch items: compose Qdrant dev-key fallback (loopback-mitigated; fail-closed recommended), `enforce_admins=false` branch protection (owner bypass by design). No hardcoded secrets found in code (secrets in root `.env` only, per CONTRIBUTING rule — verified doctor PASS).

## 5b. Addendum — parallel code audit (same HEAD, independent trace)

A second independent trace (`POST /api/v1/analyses` → `services/pipeline.py:828`
→ LangGraph → Mongo/SSE) confirmed §1 and added:

- **[HIGH honesty] Documented features that do not exist:** "semantic response cache"
  (`docs/architecture/rag-architecture.md:28`) — only an embedding LRU exists;
  reranker "result cache" (spec §10) — `reranker.py:102-104` explicitly has none;
  DuckDuckGo web search (`pipeline.py:846`) — retrieval hardcodes Tavily
  (`nodes/retrieval.py:434-443`, ignoring `web_search_provider`). Fix docs or code
  before external/paper claims; do not describe unimplemented features as shipped.
- **[HIGH] Integrity audit silent pass:** `integrity.py:72` — chunk with no Mongo
  ref hash produces no mismatch and no flag. Add explicit `UNVERIFIED` status +
  "% audited" in trace/UI; a silent skip must never read as VERIFIED.
- **[MEDIUM lag] Gemini IDs — CORRECTION (2026-12-12, implementation pass):**
  `gemini-4-hydrogen/carbon/neon/argon` are **real** — verified live against
  official Google docs (ai.google.dev/gemini-api/docs/models), incl. the
  2026-12-15 Argon→Carbon deprecation. The subagent "fictional" label was wrong.
  Remaining fix applied: removed unasserted free-tier availability claim from
  `models.yaml`; IDs retained with verification citation.
- **[MEDIUM] SSE single-worker constraint:** ticket bound to worker PID
  (`analyses.py:182-185`) → 409 multi-worker; `BackgroundTasks` in-process execution
  leaves analyses pending on restart. Documented, but a hard prod constraint —
  state it in deployment docs, don't imply horizontal scalability.
- **[MEDIUM] Conflict detection is pairwise value-divergence heuristic**
  (`claims_evidence.py:304-401`), no entity/date normalization evidence —
  false-positive risk; needs precision measurement before claims.
- **[LOW] `ClaimInspector` filter tabs omit UNCHECKED** (counted in banner,
  unfilterable). **[LOW] Ingestion globally serialized** (`Semaphore(1)`) —
  intentional, undocumented throughput ceiling.
- **Coverage gate mismatch:** gate is 78% (`pyproject.toml --cov-fail-under=78`),
  AGENTS/CONTRIBUTING claim 80%. Align numbers or document the ratchet honestly.
- **Shim/barrel complexity:** 13 re-export shims + `_shim_or` indirection +
  `_graph_mod` late-import barrel workaround; dead `edges.should_verify`.
  Works, but brittle — budget a cleanup only with test-migration plan (see roadmap).

## 6. What was not verified this pass

Live MLX/llama.cpp/Ollama generation, Playwright E2E, k6, Docker runtime (stack down). `pip-audit`/`deptry` not installed. Coverage not re-measured. Literature verification limited to OpenAlex spot-checks (web search returned HTTP 402 in this env; prior 2026-12-12 OpenAlex verification retained). These are recorded as open, not assumed passing.

---
*Next:* `research-novelty-assessment.md` — what, if anything, is new.
