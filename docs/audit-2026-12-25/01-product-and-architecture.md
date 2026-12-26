# 01 — Product assessment & architecture as-built

## What CiteLatch actually does (VERIFIED by code trace)

CiteLatch is a **local-first, single-user-workbench RAG system with claim-level verification gating**.
A user creates a knowledge base (KB), uploads documents, asks questions, and receives either a grounded
answer whose claims passed an NLI-style verification gate, or a fixed abstention. Every step emits a
trace (SSE + persisted) showing retrieval, generation, per-claim verdicts, and recovery attempts.

It is **not** a general chatbot, not multi-tenant SaaS, and not a new verification algorithm.
Its engineering centre of gravity is: *make the delivery/abstention decision auditable*.

## As-built architecture

```text
React 18/Vite (apps/web) ──cookie JWT+CSRF──▶ FastAPI (apps/api/app/main.py:create_app L549)
                                              │  lifespan: Mongo connect+indexes, orphan reaper (1 worker),
                                              │  discovery cache, non-blocking warmup
Upload ─▶ POST /knowledge-bases/{id}/documents (knowledge_bases.py:214-275)
        ─▶ parse (parser.py: PDF/DOCX/TXT/MD/CSV/JSON/HTML, magic bytes, 20 MB, XXE/zip caps)
        ─▶ chunk (chunker.py sliding-window default; strategies in chunking_strategies.py)
        ─▶ embed ONNX BGE-small-en-v1.5 (384-d) + BM25-style sparse (sparse_vector.py)
        ─▶ Mongo (docs/chunks) + Qdrant per-KB collection kb_{id}, deterministic point IDs
Query ──▶ POST /analyses ─▶ services/pipeline.py:create_analysis (ownership, budget, preflight probe)
        ─▶ LangGraph: retrieval → generation → verification ⇄ recovery  (graph/build.py:116-135)
             retrieval: dense ∥ sparse (fail-closed: either fails ⇒ outage, never partial),
                        RRF k=60, temporal filter (fail-closed orphans), optional rerank,
                        SHA-256 integrity audit vs Mongo, Tavily MCP chunks = EXTERNAL_UNAUDITED
             generation: [Segment N] blocks, provider/size-selected prompt (prompt.py:179-195)
             verify: decompose → NLI batch → targeted retrieval for NEUTRAL → UNCHECKED downgrade
             verdict: ≥80% supported, ≤20% contradicted, 0 unchecked, responsive (verdict.py)
             recovery: query_rewrite / re_retrieve / regenerate, budget-capped
        ─▶ grounding gate: only TRUSTED prose reaches the user; else fixed abstention (pipeline.py:1056)
LLM: ollama | llama_cpp (+Llama App) | mlx (alias of llama_cpp client) | gemini (opt-in cloud extra)
     auto = MLX on Apple Silicon else Ollama (model_config.py:78-85). NO provider failover.
MCP: stdio server (app/mcp/server.py), service-token auth, KB/tenant binding.
```

Key properties, all **VERIFIED** in source:

- **Fail-closed everywhere that matters:** both retrieval legs required; orphan/no-doc chunks dropped;
  unchecked claims can never be TRUSTED; non-TRUSTED prose withheld (raw withheld answer persisted server-side only).
- **Provenance is real but narrow:** SHA-256 `text_hash` check proves retrieved text == stored text.
  The README/paper correctly state it cannot prove the source is *true*.
- **Self-verification caveat is structural:** in all pilots, the same 3B weights generate and verify
  (except WikiContradict paired pilot's distinct SmolLM3 verifier). The verifier is not independent.
- **Single-process assumptions:** in-memory rate limiting, per-loop ingestion semaphore, orphan reaper
  "single-worker only". Every launcher pins `--workers 1`. Horizontal scaling breaks stated budgets.

## Maturity assessment

| Dimension | Level | Evidence |
|---|---|---|
| Core pipeline correctness | **Working** | Traced end-to-end; `test_router.py` 21 passed; slowapi live probe 401×5→429 |
| Local runnability (Apple Silicon/Linux) | **Works, with manual prerequisites** | Mongo + inference server must be provided by user; `serve.py` auto-starts `mongod` on PATH |
| Docker deployment | **Broken by default** | F-01/F-02 (file 02): `.env` Atlas URI shadowed; `w=majority` vs standalone Mongo; web = root Vite dev server |
| Production readiness (multi-user, scaled) | **No** | In-memory limiters, collection-name-only tenant isolation at query time (F-14), no refresh tokens (by design), staging CORS regex |
| Test suite | **Broad but mocked** | 68 backend test files, 78% coverage floor; Mongo/Qdrant/LLM faked; **zero live-store integration tests** |
| Docs honesty | **Unusually high** | Limitations, nulls, and failed eligibility criteria disclosed in paper + audits; defects are drift, not deception — except F-03 endpoint and `main.tex:235` |

## Product purpose & differentiation (honest answer)

Purpose: give a researcher/auditor a *local, reproducible* way to see exactly why a RAG answer was
delivered, retried, or withheld — per claim, with hashes and traces. Differentiation vs LangChain/RAG
frameworks is the verification gate + trace accounting, not retrieval quality. Differentiation vs
TrustRAG (Ge et al., EMNLP 2026) is real but narrow: claim-level NLI verdicts + retry accounting on
consumer hardware vs metadata-governance routing on frontier models. Differentiation vs GRAB-RAG
(Setiawan, AACL 2026) is thinner: paired-context abstention benchmarking with small models is now
prior art; CiteLatch's delta is in-application trace measurement, not the benchmark idea.

Real-world usefulness today: credible as a **research/teaching workbench on one machine**.
Not credible as a deployable product without the P0/P1 fixes in file 04.
