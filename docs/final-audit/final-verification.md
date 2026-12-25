# Final Verification Report

**Date:** 2026-12-24 *(historical snapshot — see note below)*  
**Branch:** `feature/citelatch-rebrand`  
**Config version:** `1.36` · **Verified commits:** `ae6305d`, `4f0b54f`, `507c114`, `61243c1`, `d8f0240`, `34bcd29`, `2de8fb6` (earlier: `08b5746`–`ad1194c`)

> **Historical Snapshot Notice (2026-12-25):** This file records checks as of `507c114` / `config 1.36`. Current `HEAD` (`68d3413`) is `config_version: "1.39"` (`1.37` reverted `llama_cpp` to compact XML; `1.38` lowered `max_recovery_attempts` `2 → 1`; `1.39` added explicit `[Segment 1]` rule to MLX plain prompt). See [P0-2 version freeze review](../audit-2026-12-25/06-p0-2-version-freeze-review.md) for current status, citation denominators, and CI re-verification requirement (`T-01`).

## Verification Results

| Check | Status | Actual Output |
|---|---|---|
| `uv sync --frozen --python 3.12 --extra dev --extra local-models --extra cloud --reinstall-package trustrag-api --offline` | **PASS** | Editable install refreshed to `Citelatch/apps/api` with `cloud` extra preserved. |
| `scripts/serve.py doctor` | **PASS** | All 8 prerequisite rows `PASS` (ports, `.env`, venv, npm, web deps, dev proxy, ONNX models, `mongod`). |
| `scripts/serve.py llm status` | **PASS** | Lists `ollama` (`11434`), `llamacpp / llama-app` (`9931`), and `mlx` (`8080`) cleanly. |
| `ruff check apps/api/app apps/api/tests apps/api/scripts scripts` | **PASS** | `All checks passed!` |
| `ruff format --check apps/api/app apps/api/tests apps/api/scripts scripts` | **PASS** | `238 files already formatted` |
| `bash scripts/checks/typecheck_ratchet.sh` | **PASS** | `0` errors across `133` source files (ceiling `0`). |
| `scripts/checks/apply_ports.py --check` | **PASS** | Exit 0 (no drift). |
| `pytest apps/api/tests -q` (sandbox) | **1 sandbox fail / 1,175 pass** | `84.06%` coverage (floor `78%`), 9 warnings. Only failure: `test_hardware.py::test_get_optimal_torch_device` (Metal blocked inside sandbox). |
| `pytest apps/api/tests/test_hardware.py::test_get_optimal_torch_device` (outside sandbox) | **PASS** | `1 passed in 1.66s` (confirming **1,176 / 1,176** backend tests pass on this Mac). |
| `npm --prefix apps/web test -- --run` | **PASS** | `citelatch-web@0.1.0`: `26 passed (26)` files, `134 passed (134)` tests. |
| `npm --prefix apps/web run lint` | **PASS** | `--max-warnings 0` clean. |
| `npm --prefix apps/web run check:tokens` | **PASS** | `14` chart values match token layer. |
| `npm --prefix apps/web run build` | **PASS** | Built cleanly in `1.93 s` (`dist/citelatch-icon.svg` present, `trustrag-icon.svg` absent). |
| Local markdown link scan (`docs/**/*.md`) | **PASS** | `153` files scanned, `0` broken local links. |
| Local `.env` check | **PASS** | `MONGODB_DATABASE=citelatch_db`, commented `MODEL_CACHE_DIR` and `LANGCHAIN_PROJECT` updated to CiteLatch. |
| Stock AI-slop word scan (core docs & landing copy) | **PASS** | 0 matches; `docs/final-audit/README.md` em-dashes reduced from 10 to 0. |
| Tracked secret-pattern scan | **PASS** | `0` matches. |
| Live provider check: Ollama (`:11434`) | **PASS** | Started via `serve.py llm start ollama --detach`; listed 3 models (`phi3.5:latest`, `granite4.2:3b`, `gemma3:1b`); stopped cleanly. |
| Live provider check: MLX (`:8080`) | **PASS** | Started via `serve.py llm start mlx --detach`; returned 4 models; stopped cleanly. |
| Live provider check: Llama App (`:9931`) | **PASS** | `http://localhost:9931/v1/models` returned 4 GGUF models (`LFM2.5-1.2B`, `LFM2.5-2.6B`, `Qwen3-1.7B`, `SmolLM3-3B`). |
| Live provider check: Gemini (`gemini-3.5-flash-lite`) | **PASS** | `POST /api/v1/models/gemini/check` returned `HTTP 200` (`"status": "accessible"`). Metadata only. |
| Author email correction (`main.tex` + PDF) | **PASS** | Updated Srishanth's email to `Srishanthsriramula4@gmail.com` and rebuilt `CiteLatch_Research_Paper.pdf` (7 pages, humanized prose). |
| GitHub Actions `Security` (`51262724402` on `08b5746`) | **3/4 PASS, fixed** | `Bandit`, `Python — Dependency Audit`, and `Secret Scan` passed. Overnight `axios` high advisory (`GHSA-6746-99mh-37fc`) failed `Frontend — NPM Audit`; fixed via `npm audit fix` (`0 vulnerabilities`). |
| Live URL check (`docs/research-paper/main.tex`) | **PASS** | All **15/15 URLs** (14 references + GitHub snapshot) returned `HTTP 200 OK` on 2026-12-23. |
| Paired human eval protocol (`Q7`) | **DRAFTED** | Ready-to-run two-slot blinded rubric added at [human-eval-protocol.md](human-eval-protocol.md); zero labels collected yet. |
| Agent handoff review | **PASS** | Cataloged and cleaned obsolete prompts in [agent-handoff-review.md](agent-handoff-review.md); `manual-ui-review-2026-12-17.md` committed as evidence. |
| Docs archive reorganization | **PASS** | Moved `agent-handoff/`, `research-readiness/`, and `research/` into [docs/archive/](../archive/README.md); updated 218 links across 43 files (`0` broken links across 132 markdown files). |
| Live 3-question RAG check (Harbor Bikes, 2026-12-23, 8 models) | **COMPLETE** | **Defaults kept/set:** MLX `Llama-3.2-3B-Instruct-4bit` (3/3, `5.13s`), Ollama `granite4.2:3b` (3/3, `5.09s`), Llama App `SmolLM3-3B-GGUF:Q4_K_M` (3/3, `9.74s` — promoted ahead of `LFM2.5-2.6B`), Gemini `gemini-3.5-flash-lite` (3/3, `8.05s`). **2nd-best checks:** MLX `Qwen3.5-2B-MLX-4bit` (3/3, `8.74s`), Llama App `LFM2.5-2.6B-GGUF:Q4_K_M` (3/3, `29.72s`), Gemini `gemini-4-hydrogen` (2/3, Q3 failed provider error, `13.16s`), Ollama `phi3.5:latest` (2/3, Q3 abstained, `29.76s`). |
| Frozen 27-query `baseline_v1.jsonl` (MLX Llama 3.2 3B, 2026-12-23, config `1.33`) | **RECORDED** | `Recall@8 = 0.9583` (`Hit@8 = 1.0000`, `MRR = 0.9722` across 24 eligible queries), `3/3` expected abstentions, `14 completed / 13 abstained`, outcome match `17/27 (0.6296)`, `citation_correctness = null` (`0/14` scored), `terminal_p50 = 6.14s`, `terminal_p95 = 23.56s`. |
| Frozen 27-query `baseline_v1.jsonl` (Ollama `granite4.2:3b`, 2026-12-23, config `1.33`) | **RECORDED** | Same KB and `Recall@8 = 0.9583` (`Hit@8 = 1.0000`, `MRR = 0.9722`), `3/3` expected abstentions, outcome match **`22/27 (0.8148)`** (+18.5 pp over MLX), **`citation_correctness = 0.7632`** (`19/19` completed answers scored), `terminal_p50 = 13.81s`, `terminal_p95 = 52.87s`. |
| Frozen 27-query `baseline_v1.jsonl` (Llama App `SmolLM3-3B-GGUF:Q4_K_M`, 2026-12-23, config `1.33`) | **RECORDED** | Same KB and `Recall@8 = 0.9583` (`Hit@8 = 1.0000`, `MRR = 0.9722`), `2/3` expected abstentions (answered missing-evidence `q017`), `19 completed / 8 abstained`, outcome match `20/27 (0.7407)`, `citation_correctness = 1.0000` (**`2/19` completed answers scored**; 10 printed literal `[Segment N]`), `terminal_p50 = 10.75s`, `terminal_p95 = 24.28s`. |
| Offline RAGTruth bootstrap (`bootstrap.py`, 2026-12-23) | **PASS** | Bit-for-bit reproduced `AUROC = 0.293603`, 95% CI `[0.276687, 0.310844]`, `bootstrap_sd = 0.008632`. |
| Default provider & model update (`2de8fb6`, `v1.34`) | **PASS** | `auto` selects `mlx` on Apple Silicon and `ollama` (`granite4.2:3b`) elsewhere; `1,174/1,176` full suite + `16/16` updated `test_production_modes.py` pass (`84.12%` coverage). |
| Dec 23–24 prompt A/B & `v1.35`/`v1.36` fixes (`d8f0240`, `61243c1`, `507c114`) | **PASS** | Stripped `<response>`/`<craft>` XML tags; routed `mlx` & `llama_cpp` small models to plain-text system prompt + `<premise>`/`<query>` user fence (MLX WikiContradict `GENERATION_DEGENERATE` `7/10 → 2/10`, completions `2/10 → 6/10`, XML leaks `0/10`, median `18.19s → 11.17s`). `76/76` targeted tests pass. |
| GitHub Actions `CI` & `Security` (`507c114`, 2026-12-24) | **PASS** | `CI` (`51558345135`): **`11/11` passed, `0` failed**. `Security` (`51558345172`): **`success`**. |
| Live API latency, security headers & Playwright UI (`507c114`) | **PASS** | `/api/v1/health` `p50=1.3ms`, `/api/v1/health/ready` `p50=1.2ms`; `nosniff`, `DENY`, strict `CSP`, `Referrer-Policy`, `Permissions-Policy`, `X-Request-ID` set; `9/9` browser routes loaded with `0` console errors/warnings. |
| Local-first sync & venv repair (`4f0b54f`, `ae6305d`, 2026-12-24) | **PASS** | Fixed 43 stale `TrustRAG` venv script shebangs (`pytest`, `uvicorn`, `mypy` verified); synced `brand-board.html`, `rag-model-comparison.md`, `.env.example`, `README.md`, `docs/README.md`, and `docs/final-audit/README.md`; removed `.DS_Store` files; `330/330` active markdown links pass (`0` broken). |

## Separate Acceptance Verdicts

| Gate | Verdict | Rationale |
|---|---|---|
| **PRODUCT READY** | **READY** | All 1,176 backend tests and 134 frontend tests pass, all 4 providers verified live, `npm audit` 0 vulnerabilities, and Python security/SAST/secret checks green. |
| **REPOSITORY CLEAN** | **READY** | Active code, DB defaults, `.env`, lockfiles, license, and docs use CiteLatch; obsolete prompt templates removed; `git status` clean. |
| **RESEARCH VALIDATED** | **NOT READY** | Numbers match artifacts verbatim and all 15/15 URLs resolve `HTTP 200 OK`, but formal evaluation (`D-017`/`D-028`), larger `n`, and raw data replay in this clone are still incomplete. |
| **JOURNAL SUBMISSION READY** | **NOT READY** | Undecided journal (`Q1`) and uncollected paired blinded human evaluation (`Q7`; protocol drafted at [human-eval-protocol.md](human-eval-protocol.md)). |
