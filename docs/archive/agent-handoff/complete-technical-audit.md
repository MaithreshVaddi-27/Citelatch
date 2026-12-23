# Complete technical audit — 2026-12-13

> Detail trace: `../research-readiness/deep-technical-audit.md` (still accurate on architecture; numbers below supersede counts). This file records deltas + residual defects only — read both.

## Verified end-to-end trace

Upload → parse (+RapidOCR fallback <50 chars/page) → normalize/zone → chunk (4 strategies, default sliding 512/64) → embed ONNX BGE-small 384-d (torch-free, query-prefix via `embed_query`) → Qdrant per-KB `kb_{id}` (dense COSINE + sparse-text IDF) → deterministic regex router (SIMPLE/TEMPORAL/COMPARISON/COMPLEX, fan-out ≤3) → hybrid retrieve (dense 20 + sparse 20 parallel, RRF k=60 width 20, 45s branch/60s hybrid; either-branch timeout = hard outage, never silent partial) → temporal filter (**fail-closed** on null/orphan doc — fixed) → optional rerank (OFF default, ONNX int8, fails closed to RRF) → SHA-256 integrity audit (VERIFIED/CORRUPTED/**UNVERIFIED**/EXTERNAL_UNAUDITED) → serve ≤8 chunks → grounded generate (`[Segment N]` pinning, untrusted-evidence fences) → decompose (fused or two-step) → NLI verify (batch → per-claim fallback ≤8, `UNCHECKED` ≠ NEUTRAL, unsupported-citation downgrade) → verdict (PASS iff coverage ≥0.80 ∧ contradiction ≤0.20; score heuristic, **not** calibrated) → diagnose (`VERIFICATION_FAILURE` split **fixed**) → bounded recovery ≤2 attempts/≤2000 tok est./≤180s node/≤600s total → re-verify → ANSWER/ABSTAIN + reliability + SSE trace + Mongo records. MCP (JSON-RPC 2.0, Tavily-only live search) + REST + SSE subscribe-then-replay.

LangGraph: `graph/build.py` nodes retrieval→generation→verification→conditional-recovery→retrieval; single mutable `AgentState`, no checkpointing/secrets in state. Persistence: Mongo (ownership server-side, snapshots/rollback) + Qdrant. Frontend: React 18 workbench (claim inspector incl. UNCHECKED filter ✓, evidence/SHA viewers, trace timeline), ESLint 9 + jsx-a11y.

## Defects (fix before research claims)

| ID | Severity | Defect | Evidence | Fix stage |
|---|---|---|---|---|
| T1 | HIGH (validity) | Verifier = generator by default (same provider+model). "Decoupled" = separately invoked only. | `models.yaml` llm vs verification blocks identical per provider; `model_registry.py get_verification_model` | P04 arm + P06 wording/code default only if different-model leg adopted |
| T2 | MEDIUM (honesty) | Semantic-cache claims still in `project-guide.md`, `rag-architecture.md:376`, `rag-deep-dive.md` — feature does not exist. | Grep this pass | P01 docs-only |
| T3 | MEDIUM (integrity semantics) | SHA-256 audit is self-referential (served vs ingest hash of same ingest); cannot detect poisoned ingest. No tamper-injection measurement. | `integrity.py` | P05 E6g tamper study; paper limitation already states — keep prominent |
| T4 | MEDIUM | Recovery token budget is chars/4 estimate locally; cloud guard relies on ledger cap (24 calls). Label which bound fired. | `recovery.py`, `llm_ledger.py` | P02/P07 |
| T5 | MEDIUM | Conflict detection = pairwise value-divergence heuristic, no precision measurement. | `claims_evidence.py` | P05 measurement before claims |
| T6 | LOW | Spec illustrative YAML `reranker.cache_enabled: true` contradicts code ("no result cache"). | `specifications.md` reranker block | P01 |
| T7 | LOW | `experiments/scripts/` fails ruff (223 errors) and is outside CI lint scope — research code rots invisibly. | Fresh ruff run | P01 (lint scope decision) / P03 |
| T8 | LOW | Ingestion globally serialized `Semaphore(1)` — intentional 8GB ceiling, undocumented as throughput limit. | `ingestion/pipeline.py:53` | P07 docs |
| T9 | INFO | SSE ticket bound to worker PID + in-process BackgroundTasks → single-worker constraint; analyses pending on restart. Hard prod constraint. | `analyses.py`, deep §5b | P07 docs/architecture |
| T10 | INFO | God files (pipeline 1206L, model_config 1000L) — deferral agreed; split only with test-shim migration. | wc -l this pass | P07 (optional, gated) |

## Security spot-checks (not a pentest)

Sound (code-verified): JWT HS256 `iss`/`aud` + JTI revocation (`security.py:85-126`), bcrypt, login lockout, per-route rate limits, cookie+CSRF (Bearer retained), KB ownership server-side, MCP scoped service tokens, SSRF DNS/IP pinning + prompt-injection fences, loopback binds + `no-new-privileges` + mem/cpu caps in compose, SHA-pinned CI actions, k6 checksum-verified download. Watch: CI compose-smoke dev key (V6), `enforce_admins=false`, JWT in localStorage → httpOnly-cookie session is a **design decision pending owner approval** (Q5) — do not half-migrate. No hardcoded secrets in code (doctor PASS; secrets root `.env` only).

## Performance / cross-platform

MLX p50 ~6s terminal (fixture pilot); reranker adds ~54% median latency with null end-to-end effect at pilot scale (pool-level ranking gain ≠ pipeline gain). CoreML EP measured slower (295/606 nodes) — CPU EP correct here. CI cross-platform job (Windows+macOS) covers imports/lint/test/build; Linux is primary. Windows `serve.ps1` + memory telemetry via ctypes; Linux via `/proc`. **Not re-verified live this pass** (stack down): Docker runtime, Playwright E2E, k6, live generation. See P09/P10.

## What was not checked

Live-stack behaviour, Docker daemon runtime, full-corpus pentest, `pip-audit`/`deptry` locally (CI runs pip-audit), coverage % re-measure. All UNRESOLVED above — P09/P10 must close or explicitly waive.
