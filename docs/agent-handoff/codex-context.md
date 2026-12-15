# Codex context — read this first (compact)

## Repo in one paragraph

TrustRAG (`feature/trustrag-refined` Harnessed @ `ec7311a`, 38 ahead of origin): local-first RAG reliability workbench. FastAPI backend (`apps/api/app/`: `api/v1` REST+MCP+SSE, `rag/` ingestion→ONNX-BGE hybrid-Qdrant retrieval→grounded generation→claim NLI verification→SHA-256/temporal audit→LangGraph bounded recovery→abstain, `llm/` MLX/llama.cpp/Ollama/Gemini-opt-in, Mongo+Qdrant persistence) + React 18/Vite workbench (`apps/web/src/`). Config SSOT: `apps/api/config/models.yaml` v1.30; ports SSOT: `config/ports.yaml`. Tests: backend pytest root `apps/api/tests/` (1031 pass `--no-cov`), frontend vitest colocated (113 pass). Research: `experiments/` (scripts + gitignored data + tracked raw results) + `docs/research-readiness/` (evidence) + `docs/research-paper/main.tex`.

## Non-negotiable rules

1. Spec first: `docs/architecture/specifications.md`; threat model `docs/security/threat-model.md` before security-touching code.
2. No model IDs in code; no secrets except repo-root `.env` (never `apps/api/.env` — shadowing bug).
3. Preserve all experiment artifacts incl. rejected legs; never hand-edit raw results JSON/JSONL.
4. Evidence honesty: as-run results primary; post-hoc corrections labelled exploratory; proxies ≠ pipeline; pilots labelled with n.
5. Minimal diffs; reuse existing helpers/patterns; no new dependencies without `pip-audit` + Astra approval; no god-file splits without shim-migration plan.
6. Verify: backend `cd apps/api && .venv/bin/python -m pytest -q --no-cov`, frontend `cd apps/web && npm test -- --run && npm run lint`, `python3 scripts/checks/apply_ports.py --check`, `bash scripts/checks/typecheck_ratchet.sh`. Stack: `python3 scripts/serve.py doctor|serve|status|stop` (one LLM server at a time on 8GB M2).

## Where things live

| Concern | Path |
|---|---|
| Pipeline graph | `apps/api/app/rag/agent/graph/{build,edges,state}.py`, `nodes/{retrieval,generation,verification,recovery}.py` |
| Verification | `apps/api/app/rag/verification/{verifier,verdict,integrity}.py`, `pipeline/{orchestrator,nli,decomposition,retrieval}.py` |
| Retrieval | `apps/api/app/rag/retrieval/{retriever,reranker,onnx_reranker}.py`, `rag/agent/router.py` |
| Generation | `apps/api/app/rag/generation/{runtime,prompt,context}.py` |
| Providers/config | `apps/api/app/llm/{model_registry,providers/}.py`, `apps/api/config/models.yaml` |
| Eval/stats | `experiments/scripts/{_common,run_experiment}.py`, `apps/api/tests/eval/statistics.py`, `experiments/results/` |
| Paper | `docs/research-paper/main.tex`, figs in `figs/` |

## Current truth (2026-12-13)

Suites green (1031/113). H1/H2 untested; C7 measurement is the evidenced contribution. Ge-EMNLP-2026 is the differentiation target. E2-scoped fragments incomplete — rerun per Q3. Freeze stale vs HEAD — P00 re-freezes. Full detail: sibling docs in this folder; evidence in `../research-readiness/`.
