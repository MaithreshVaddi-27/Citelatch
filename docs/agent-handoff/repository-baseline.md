# Repository baseline — 2026-12-13 (fresh, this audit)

## Git

| Item | Value (verified `git`/`gh` this pass) |
|---|---|
| Branch | `feature/trustrag-refined`, **38 ahead** of `origin/feature/trustrag-refined`, 0 behind (fetched this pass) |
| HEAD | `ec7311a38d7923cf2e5a1a1378e7f58192c0e308` — `fix(eval): cache JWT 50min (429 rate-limit) + sequencer login retries` |
| Remote | `origin https://github.com/MaithreshVaddi-27/TrustRAG.git` |
| Tracked files | 721 (`git ls-files`) · Repo size 3.6 GB (incl. ignored venv/caches/data) |
| Untracked (user work — preserve) | `docs/research-paper/TrustRAG_Research_Paper_2026-12-08_superseded.pdf` (1.0 MB) · `experiments/results/e2scoped/` (B1 5, B2 5, B3 21 JSONL lines — **incomplete sequencer run**) |
| Branch protection | **ON, verified live via `gh api`**: strict up-to-date, required contexts `CI Gate`, `Backend — Lint`, `Backend — Tests`, `Frontend — Lint & Tests`; `enforce_admins=false` (owner bypass by design); force-push/delete disallowed. Open PRs/issues: none listed. |
| Recent arc (30 commits) | Eval sequencer + E1/E2/E3-scoped scripts, RGB pair-order fix + reruns, freeze/E0 presets, detector-chain stop note. Detector generation chain was **stopped per user direction** (`73a23d1`) — do not auto-restart without Q-decision. |

## Host & toolchain (verified)

Apple M2, 8 GB RAM (`sysctl hw.memsize 8589934592`), macOS arm64. Python 3.12.16 (system) / 3.11 venv (`apps/api/.venv`, required `<3.13`), Node v24.22.1, npm 12.2.3. Binaries present: `ollama`, `mongod`, `llama-server`, `mlx_lm.server`, `docker` CLI (daemon not probed this pass). ONNX weights present: `bge-small-en-v1.5.onnx` (128 MB), `reranker-ms-marco-MiniLM-L-6-v2_int8.onnx` (87 MB). `python3 scripts/serve.py doctor`: PASS ports/.env/venv/npm/deps/proxy/ONNX/binaries; live Mongo/Ollama/backend/frontend DOWN (stack off — expected). `serve.py status`: all DOWN.

Hardware consequence: **one local LLM server at a time**; formal n≥400 sweeps + decoupled verifier + official ALCE TRUE scorer (T5-XXL, ~22 GB bf16) do **not** fit locally — see experiment design resource classes.

## Layout (tracked)

`apps/` 458 files (api: FastAPI `app/{api,rag,llm,config,persistence,observability,security,core,mcp,services}` + `tests/` pytest root + `scripts/{bench,eval,verify}`; web: React 18/Vite + colocated `*.test.jsx` + `e2e/`) · `docs/` 108 · `experiments/` 64 (scripts + raw results; `data/` gitignored ~979 MB) · `assets/brand/` 59 · `scripts/` 17 (serve/checks/setup/eval/servers) · `config/ports.yaml` (port SSOT) · `docker-compose.yml`, `load-test/smoke.js`, `.github/workflows/{ci,security}.yml`.

LOC (this pass): backend app 24,330 · backend tests 22,322 · frontend src 15,668.

## Dependencies & config SSOT

- Backend: `apps/api/pyproject.toml` (FastAPI, Pydantic v2, LangGraph/LangChain, Qdrant, motor/pymongo, ONNX Runtime torch-free; `cloud`/`local-models`/`dev`/`eval-ragas` extras opt-in). Coverage gate `--cov-fail-under=78`.
- Models/thresholds: `apps/api/config/models.yaml` v1.30 (single source; no IDs in code per CONTRIBUTING).
- Ports: `config/ports.yaml` → `scripts/checks/apply_ports.py --check` (PASS this pass).
- Frontend: `apps/web/package.json` (React 18.3.1, Vite 6, TanStack Query 5; ESLint 9 flat + `eslint-plugin-jsx-a11y`).

## Fresh test evidence (this pass, 2026-12-13)

| Check | Result |
|---|---|
| Backend `pytest -q --no-cov` | **1031 passed**, 9 warnings, 28.4 s (supersedes 1010/992 in prior audits) |
| Frontend `npm test -- --run` | **113 passed** (24 files) (supersedes 112) |
| Frontend lint / tokens / prod audit | clean (`--max-warnings 0`) / 14 values match / **0 vulnerabilities** |
| Ruff CI scope (`app tests scripts`) | format clean (225 files); `experiments/scripts/` **fails ruff (223 errors)** — outside CI scope, see cleanup manifest |
| mypy ratchet | 0 errors, 133 files |
| Ports `--check` | exit 0 |

Not re-run this pass: coverage % (full `--cov` run previously hit macOS teardown exit 134; gate is 78%), Playwright E2E, k6, Docker runtime, live MLX/llama.cpp/Ollama generation (stack down). Recorded as UNRESOLVED, not passing.

## Existing audits/experiments/paper (inventory)

Prior audits: `docs/research-readiness/*.md` (25 files incl. `INDEPENDENT_AUDIT_2026-12-12.md`, `deep-technical-audit.md`, `EVAL_REPORT_PER_DATASET_2026-12-12.md`) + `docs/research/{audit,planning,evaluation,publication,reports,archive}/`. Paper: `docs/research-paper/main.tex` (519 lines) → `TrustRAG_Research_Paper.pdf` (8 pp.); Dec-8 superseded PDF untracked locally. Experiments raw: `experiments/results/{ragtruth,halueval,rgb,ragbench,e1,wikicontradict,gate3-lite,B1,T-Full,e0-smoke}/` + freeze manifests (code freeze @ `48942b0` clean; dataset freeze 33 files). **Freeze is stale relative to HEAD `ec7311a`** — re-freeze at submission commit required (P00).

## Tooling available to next agent

OpenCode agents/skills/MCP per `~/.config/opencode/` (71 agents incl. planner/architect/tdd-guide/security-reviewer; 300+ skills; MCP: codegraph, tinyfish, lightpanda, playwright, etc.). Repo `.codegraph/` index present. CI: backend lint/test/config-validate, frontend lint/test/build, cross-platform (Windows+macOS) smoke, E2E+k6, Docker build, security workflow. Do not rediscover — use `codex-context.md`.
