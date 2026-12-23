# Architecture & improvement plan — 2026-12-13

> Keep the architecture. This plan is deliberately minimal (ponytail): no rewrites, no new dependencies, no god-file splits without test-shim migration.

## Current architecture (verified)

Modular monolith: FastAPI (`api/v1` routers + Pydantic v2 schemas) → services (`pipeline.py` orchestrator, `kb_service`, `auth_service`, `sse`, `analytics`) → LangGraph agent (`graph/{build,edges,state,budget}` + nodes) → RAG (`ingestion/`, `embedding/` ONNX, `retrieval/` hybrid+rerank, `generation/`, `verification/pipeline/`) → LangChain providers (`llm/providers/{mlx,llama_cpp,ollama,gemini}`, `model_registry.py` factory, `models.yaml` SSOT) → persistence (Mongo via motor, Qdrant per-KB) + MCP server + SSE. Frontend React 18 workbench consumes REST/SSE; `claimState.js` is the single frontend predicate source. Strengths: torch-free ONNX path, fail-closed retrieval/integrity, honest UNCHECKED semantics, strong test suite (1031+113). Weaknesses: shims/barrels (`_shim_or`, `_graph_mod`, 13 re-exports) brittle but functional; single-worker SSE/BackgroundTasks ceiling; same-model verifier default.

## Improvements by stage (dependency-ordered; detail in roadmap/prompts)

1. **Docs honesty (P01):** delete semantic-cache claims, fix spec YAML + WikiContradict BLOCKER text. No code.
2. **Correctness/security residuals (P02):** CI dev-key alignment; label recovery bound fired (estimate vs ledger cap); confirm no silent-pass paths remain (integrity/temporal already fail-closed — add regression tests if missing, do not refactor).
3. **Eval harness completeness (P03):** prompt-hash + weight-hash + seed in freeze manifest; Holm artifact file; seeded-random sampling replacing first-N; `experiments/scripts` lint policy. This unblocks every research claim.
4. **Baselines (P04):** B1/B2/B3/T-Full identical-budget arms via existing presets; different-model verifier leg; completion manifests. B4/B5 only if owner claims comparison (Q4) — otherwise cite.
5. **Statistics/ablations (P05):** E6 single-factor arms incl. tamper-injection (C2) + recovery 0/1/2; effect sizes + power; preserve Holm artifacts.
6. **Core method (P06):** only if E2 signal warrants — claim-targeted retrieval tuning, calibrated reliability (Platt/isotonic on human labels), decoupled-verifier default decision. Astra-owned; no speculative rewrites.
7. **Reliability/perf (P07):** document single-worker + ingestion-serialization ceilings; SSE restart behaviour; optional god-file split **only** with patch-target migration plan + full-suite proof.
8. **Frontend/DX (P08):** httpOnly-cookie session **only if Q5 approved** (separate design doc first); aria/error-surfacing residuals; copy-hook dedup. No visual redesign.
9. **Reproducibility (P09):** cross-platform (Win/macOS/Linux) + Docker/E2E/k6 live re-verification; coverage re-measure; Windows path/PowerShell checks.
10. **Final audit (P10)** → **manuscript (P11)** gated on evidence, not dates.

## Explicitly not doing

No vector-DB migration, no framework swap, no multi-worker SSE re-architecture, no semantic cache implementation (docs were wrong, code is right), no new embedding/reranker models without E1-style evidence. Any such proposal needs its own ADR in `docs/architecture/decision-log.md`.
