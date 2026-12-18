# TrustRAG — Local-First RAG Reliability Workbench

Ask a question about your documents, then see which passages support each claim. TrustRAG retrieves evidence, checks the answer against it, and can retry or abstain when support is weak. The workbench shows citations, source integrity checks, and the reason for each decision.

[Install locally](#installation) · [Choose a model](#supported-llm-providers) · [Try your first question](#usage) · [Review model checks](docs/engineering/backend-model-readiness-2026-12-18.md)

![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)
![Python 3.11–3.12](https://img.shields.io/badge/python-3.11--3.12-blue.svg)
![Node 22+](https://img.shields.io/badge/node-22%2B-339933.svg)
![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688.svg)
![React 18](https://img.shields.io/badge/frontend-React%2018-61dafb.svg)
![Docker](https://img.shields.io/badge/deploy-Docker-2496ED.svg)

**Repository:** <https://github.com/MaithreshVaddi-27/TrustRAG> · **Version:** 0.1.0 · **License:** MIT ([LICENSE](LICENSE))

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [OS Compatibility](#os-compatibility)
- [Installation](#installation)
  - [Prepare the project](#1-prepare-the-project)
  - [Configure local inference](#2-configure-local-inference)
  - [Verify and launch](#3-verify-and-launch)
  - [Docker Compose](#docker-compose)
- [Configuration](#configuration)
- [Supported LLM Providers](#supported-llm-providers)
- [Usage](#usage)
- [API Reference](#api-reference)
- [Testing & Quality Gates](#testing--quality-gates)
- [Security](#security)
- [Documentation](#documentation)

---

## Overview

A fluent answer can still misrepresent its sources. TrustRAG makes the evidence and the checks visible at each step.

```text
Query → Route → Retrieve (hybrid) → Generate (grounded) → Decompose
      → Verify (NLI) → Audit (SHA-256) → Recover or Answer / Abstain
```

1. **Route** — deterministic query classification (no LLM call).
2. **Retrieve** — dense ONNX vectors (`BAAI/bge-small-en-v1.5`, 384-d) + BM25 sparse + RRF fusion, with optional ONNX cross-encoder reranking.
3. **Generate** — LLM answers strictly from retrieved chunks, pinning factual sentences to source segments.
4. **Decompose** — splits the draft answer into atomic, checkable claims.
5. **Verify** — judges each claim `SUPPORTED`, `CONTRADICTED`, or `NEUTRAL`.
6. **Audit** — SHA-256 tamper detection and temporal validity checks on sources.
7. **Recover** — rewrite and retrieve again within the configured budget (up to two additional generations by default).
8. **Answer or Abstain** — returns the grounded answer with reliability score, or refuses to guess.

Local inference, ONNX embeddings, embedded Qdrant and MongoDB run without cloud API keys. First-time setup needs network access for packages and models. Web search and cloud generation are optional.

**What the checks mean.** A matching hash shows the retrieved text matches the stored record. It cannot establish that the source is true. The default verifier can share the generator's model. Treat reliability scores as diagnostic signals and inspect the cited passages before relying on an answer.

---

## Features

| Area | Highlights |
|------|------------|
| **Verification** | 8-stage pipeline: route → retrieve → rerank → generate → decompose → verify → audit → recover |
| **Retrieval** | Hybrid dense + BM25 with server-side IDF and RRF fusion; deterministic router; 4 chunking strategies |
| **Ingestion** | PDF, DOCX, CSV, JSON, HTML, TXT, MD + RapidOCR fallback for scanned pages |
| **Reliability** | Bounded LangGraph recovery with token/latency budgets; safe abstention; conflict detection |
| **Auth & Security** | JWT (HS256, `iss`/`aud`), bcrypt, JTI revocation, login lockout, rate limits, SSRF & injection guards |
| **Integrations** | MCP server (JSON-RPC 2.0) for Claude Desktop / Cursor / Windsurf; SSE live-progress streaming |
| **Workbench UI** | Obsidian / Chrome Silver / Laser Crimson design system; NLI claim triples & SHA-256 evidence viewers |
| **Efficiency** | Torch-free ONNX embeddings & int8 reranker; KV cache quantization (`q8_0`); Metal/CUDA auto-detection |
| **Ops** | KB snapshots + rollback; Prometheus `/api/v1/metrics`; cross-platform `scripts/serve.py` & `scripts/serve.ps1` |

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React 18, Vite 6, Tailwind CSS 3, TanStack Query 5, React Router 7 |
| **Backend** | FastAPI, Python 3.11–3.12, Pydantic v2, LangGraph, LangChain |
| **LLM** | MLX (`mlx-lm`) on Apple Silicon · llama.cpp (`llama-server`) · Ollama · Gemini (`cloud` extra) |
| **Embeddings & Reranker** | `BAAI/bge-small-en-v1.5` & `ms-marco-MiniLM-L-6-v2` via ONNX Runtime (torch-free) |
| **Storage** | Qdrant (embedded `local` or server) + MongoDB 7+ (async `motor`) |
| **Quality Gates** | Ruff, mypy ratchet, pytest, ESLint, Vitest, Playwright, k6, token-drift & port-sync checks |

---

## Project Structure

```text
TrustRAG/
├── apps/
│   ├── api/                    # FastAPI backend (Python 3.11–3.12)
│   │   ├── app/
│   │   │   ├── api/v1/         # REST routers, Pydantic v2 schemas, auth deps
│   │   │   ├── rag/            # embedding/, retrieval/, ingestion/, generation/, verification/, agent/
│   │   │   ├── llm/            # providers/ (mlx, llama_cpp, ollama, gemini), model_registry.py, onnx_embeddings.py
│   │   │   ├── mcp/            # JSON-RPC 2.0 MCP tool server
│   │   │   ├── config/         # settings, model_config, YAML loader
│   │   │   ├── persistence/    # MongoDB & Qdrant clients
│   │   │   ├── observability/  # structured logging, Prometheus metrics, optional tracing
│   │   │   ├── security/       # JWT, bcrypt, SSRF, exceptions
│   │   │   ├── core/system/    # concurrency, hardware & memory telemetry (macOS/Linux/Windows)
│   │   │   ├── services/       # analysis, KB, auth, search, pipeline, SSE, analytics
│   │   │   └── main.py         # create_app() factory
│   │   ├── config/models.yaml  # model IDs, thresholds, tuning (v1.33)
│   │   ├── scripts/            # bench/, eval/, verify/ harnesses
│   │   └── tests/              # mocked unit & integration suite
│   └── web/                    # React 18 + Vite frontend (Node 22+)
│       ├── src/                # pages, components, services, lib, store, hooks, layouts, styles
│       └── e2e/                # Playwright specs (cross-platform e2e-preview.mjs)
├── config/ports.yaml           # canonical port registry (synced via scripts/checks/apply_ports.py)
├── scripts/
│   ├── serve.py                # cross-platform stack launcher (macOS, Linux, Windows)
│   ├── serve.ps1               # native Windows PowerShell wrapper for serve.py
│   ├── setup/                  # bootstrap.py, ensure_onnx_models.py, export_bge_onnx.py, setup.sh
│   ├── servers/                # start_local_llm.sh, start_mlx_server.sh
│   ├── checks/                 # apply_ports.py, typecheck_ratchet.sh, check_token_drift.py, e2e_manual_verify.sh
│   └── eval/                   # eval_provider.sh, run_baseline_eval.py, run_ragas_eval.py
├── docs/                       # architecture, deployment, security, design, engineering, research
├── experiments/                # research datasets & raw experiment outputs
├── load-test/smoke.js          # k6 load smoke test
├── docker-compose.yml          # lean api + web containers (host MongoDB + embedded/host Qdrant)
└── .env.example                # documented env template (copy to .env)
```

ONNX exports live in `apps/api/.model_cache/`. Your inference server manages its own language models. Keep weights, secrets and private documents out of Git.

---

## OS Compatibility

| Environment | Shell | Default inference | Setup notes |
|---|---|---|---|
| macOS 14+ on Apple Silicon | zsh or Bash | MLX | Llama App also works with the llama.cpp settings below. Use a native ARM terminal. |
| Windows 10/11 x64 | PowerShell | llama.cpp | Use the native Windows commands below. No virtual environment activation or execution policy change is required. |
| Linux x64 or ARM64 | Bash | llama.cpp | Choose a distribution with compatible wheels, such as Ubuntu 24.04. |
| WSL2 | Bash | llama.cpp | Run the Linux commands inside WSL. Keep the checkout and Python environment in the Linux filesystem. |

The local setup was checked on Apple Silicon. The [CI workflow](.github/workflows/ci.yml) covers Linux tests and macOS and Windows smoke checks. Live inference and acceleration depend on your hardware. The [locked PyTorch build](apps/api/uv.lock) has no Intel Mac wheel. Use a compatible Linux environment for export on Intel Macs.

## Installation

Install Git, [uv](https://docs.astral.sh/uv/), [Node.js 22+](https://nodejs.org/) with npm, and [MongoDB Community](https://www.mongodb.com/docs/manual/installation/) 7 or later. The API supports Python 3.11 and 3.12. The commands below let uv provision Python 3.12. On an 8 GB machine, run one inference server at a time.

### 1. Prepare the project

For a new checkout, use the refined branch. If you already have the repository, skip the clone. Run all remaining commands from the repository root.

```console
git clone --branch feature/trustrag-refined https://github.com/MaithreshVaddi-27/TrustRAG.git
cd TrustRAG
```

Install the locked API dependencies, test tools and model export packages. This command works in Bash, zsh and PowerShell.

```console
uv sync --project apps/api --frozen --python 3.12 --extra dev --extra local-models
```

Install the frontend and prepare the root `.env`. Choose the block for your shell. Each preserves an existing file.

**macOS, Linux and WSL2**

```bash
npm --prefix apps/web ci
[ -f .env ] || (umask 077 && cp .env.example .env)
apps/api/.venv/bin/python -c "import secrets; print(secrets.token_hex(64))"
```

**Windows PowerShell**

```powershell
npm.cmd --prefix apps/web ci
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\apps\api\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(64))"
```

For a new installation, paste the generated value into `JWT_SECRET` in the **root** `.env`. Keep it private. Leave an existing secret unchanged to preserve active sessions. The template uses MongoDB on port 27017 and embedded Qdrant. The launcher can start a local `mongod` on PATH. Otherwise start MongoDB separately before running the checks.

### 2. Configure local inference

Choose one option. Keep that server running while using TrustRAG.

**Llama App or llama.cpp** works with an OpenAI-compatible local endpoint. On the tested Mac, Llama App served the configured model on port 9931. Enable the app's local server and add these settings to `.env` to select it on Apple Silicon.

```dotenv
AI_PROVIDER=llama_cpp
LLAMACPP_BASE_URL=http://127.0.0.1:9931/v1
```

Check [the model list](http://127.0.0.1:9931/v1/models). If the served ID differs from the [configured default](apps/api/config/models.yaml), set `LLAMACPP_MODEL` to the exact ID. An unloaded model can appear in the list before its first request.

For a standalone server, install [llama-server](https://github.com/ggml-org/llama.cpp/releases) on PATH. In a separate terminal, replace the model path below with the path to your GGUF file. Set `LLAMACPP_MODEL=local-model` in `.env` to match the alias.

```console
llama-server --model "your-model.gguf" --alias local-model --host 127.0.0.1 --port 9931 --ctx-size 4096 --parallel 1
```

**MLX on Apple Silicon** uses port 8080. Leave `AI_PROVIDER` unset and install MLX separately from the locked API environment. Run these in a second terminal at the repo root.

```bash
uv tool install --python 3.12 mlx-lm
./scripts/servers/start_mlx_server.sh
```

**Ollama** uses port 11434. Start Ollama and set `AI_PROVIDER=ollama`. Use `ollama list` to check installed models. For the tested 3B setup, run `ollama pull granite4.2:3b` if it is missing. Set `OLLAMA_MODEL` only to pin a specific installed tag.

### 3. Verify and launch

Bootstrap downloads and exports the embedding and reranking models on first use. Subsequent runs check the cached models. Stop if a command fails.

**macOS, Linux and WSL2**

```bash
apps/api/.venv/bin/python scripts/setup/bootstrap.py --skip-discovery
apps/api/.venv/bin/python scripts/serve.py doctor
apps/api/.venv/bin/python scripts/serve.py serve --skip-ollama --detach
apps/api/.venv/bin/python scripts/serve.py status
```

**Windows PowerShell**

```powershell
.\apps\api\.venv\Scripts\python.exe scripts\setup\bootstrap.py --skip-discovery
.\apps\api\.venv\Scripts\python.exe scripts\serve.py doctor
.\apps\api\.venv\Scripts\python.exe scripts\serve.py serve --skip-ollama --detach
.\apps\api\.venv\Scripts\python.exe scripts\serve.py status
```

Open the [workbench](http://localhost:5173) and check [API readiness](http://localhost:8000/api/v1/health/ready). To stop the services started by the launcher, repeat the last command with `stop` in place of `status`. Stop a separately launched inference server in its own terminal.

| Symptom | What to check |
|---|---|
| `doctor` shows `DOWN` before launch | A stopped service can be expected. Resolve prerequisite rows marked `FAIL`. Ollama can stay down when using MLX or llama.cpp. |
| Model list is empty or chat fails | Check the selected provider, port, `/v1` suffix and exact model ID. Shell variables take precedence over `.env`. Restart the API after changes. |
| An ONNX model is missing or invalid | Run the bootstrap command with `--verify` for an offline check. Use `--force` only when you intend to rebuild cached exports. |
| UI reports the API is offline | Check API readiness, then leave `VITE_API_URL` empty in `apps/web/.env` so Vite proxies requests. |

### Docker Compose

The optional [Compose deployment](docker-compose.yml) runs the API and web app with host-exported ONNX weights and persistent embedded Qdrant. It expects MongoDB and inference to be reachable from the containers. Check `DOCKER_MONGODB_URI` and the provider URL first. A container's loopback address points to the container itself. Keep private services off public interfaces.

```console
docker compose up -d --build
docker compose ps
```

Stop the containers with `docker compose down`.

---

## Configuration

Start with the private root `.env`. Shell variables override matching entries. Restart the API after changing them. The [model configuration](apps/api/config/models.yaml) controls model preferences, context limits and verification. The [port registry](config/ports.yaml) defines the default service ports.

| Setting | Local setup |
|---|---|
| `JWT_SECRET`, `MONGODB_URI` | Required. Generate a random secret of at least 32 characters and use a reachable MongoDB instance. |
| `MONGODB_DATABASE`, `QDRANT_URL` | The template uses `trustrag_db` and `local` for persistent embedded vectors. Embedded mode needs no Qdrant port. |
| `CORS_ORIGINS` | The template allows the Vite origin `http://localhost:5173`. |
| `AI_PROVIDER` | Leave unset for platform selection or choose a provider below. |
| `RERANKER_ENABLED` | Off by default. Set to `true` to add cross-encoder reranking after retrieval. Embeddings always use ONNX. |
| `TRUSTRAG_TRACING` | External tracing is off by default. |

See the [API environment template](.env.example) and [browser configuration](apps/web/.env.example). Keep provider credentials in the private root `.env`.

### Optional Gemini and web search

After the base installation, add the locked cloud dependencies from the repository root. This preserves installed extras on macOS, Linux and Windows.

```console
uv sync --project apps/api --frozen --inexact --extra cloud
```

1. Set `GEMINI_API_KEY` for Gemini or `TAVILY_API_KEY` for optional search. Restart the API.
2. In **Playground**, select **Gemini** and click **Check Gemini access**. The check requests metadata for the server’s default Gemini model. It sends no document or prompt. **Key configured** only means the server has a key.
3. Confirm the model selection before running an analysis. Gemini receives your query and retrieved passages. Web search can send search terms to Tavily. Provider quotas and charges may apply.

A successful access check cannot confirm generation quota or access to a different model. See [Gemini troubleshooting](docs/deployment/onboarding-troubleshooting.md#gemini-access).

---

## Supported LLM Providers

When `AI_PROVIDER=auto` (default), TrustRAG selects **MLX** on native Apple Silicon macOS and **llama.cpp** elsewhere. Run only one local inference server at a time on shared-memory hosts.

| Provider | Default / Supported Models | Port | Notes |
|----------|----------------------------|------|-------|
| **mlx** | `mlx-community/Llama-3.2-3B-Instruct-4bit` (default), `mlx-community/Qwen3.5-2B-MLX-4bit` | `8080` | Apple Silicon only. The Qwen checks used Llama 3.2 3B as verifier. |
| **llama_cpp** | Discovery prefers LFM2.5 2.6B, then SmolLM3 3B, under the Q4_K_M aliases in `models.yaml`. The configured fallback is LFM2.5 1.2B. | `9931` | Default outside Apple Silicon. Use `LLAMACPP_MODEL` to pin the exact served model ID. |
| **ollama** | `granite4.2:3b` when discovered, `gemma3:1b` fallback | `11434` | Set `AI_PROVIDER=ollama`. The `qwen3:1.7b` model requires `DEEP_REASONING_MODE=true`. |
| **gemini** | `gemini-3.5-flash-lite` (interactive default), `gemini-4-hydrogen` | — | Opt-in (`[cloud]` extra + `GEMINI_API_KEY`). Set `GEMINI_MODEL` to override the default. |

Explicit requests and provider-specific model settings take precedence over discovery. A single discovered local model can serve as the default. Model availability and access vary by host and account.

Small local models use compact prompts and separate claim extraction and verification. Local context windows below 8,192 tokens use the lean limits of five claims and three chunks. Larger windows and Gemini allow eight of each. Embeddings use local ONNX BGE for every generation provider.

On one 8 GB Apple M2, Llama 3.2 3B via MLX had the lowest observed median time (3.1 s) across three synthetic returns questions. Granite via Ollama took 6.1 s and Gemini Flash-Lite took 4.1 s. The [model checks](docs/engineering/backend-model-readiness-2026-12-18.md) include failures, retries and the limits of this small comparison.

---

## Usage

### Read the dashboard

The dashboard shows recent API results. While the page is active, runs refresh every 5 seconds, claims and conflicts every 15 seconds, and knowledge bases every 30 seconds. **Pause** stops polling. The sync time reflects the oldest feed. **Incomplete** flags failed requests.

Mean reliability includes completed answers with valid scores. Abstentions are counted separately. **Unchecked** includes claims without a recognized verdict. Review the cited passages before relying on a score.

### Via the Playground UI

1. Open <http://localhost:5173>, register/sign in, and create a Knowledge Base under **Knowledge Bases**.
2. Upload a document (e.g. a `.txt` or `.pdf` file) and wait for **Indexed**.
3. Open **Playground**, select the KB, and ask a question supported by the document to inspect grounded claims, NLI verdicts, and SHA-256 evidence hashes.
4. Ask an out-of-scope question (with web search off) and inspect whether the run ends in `ABSTAINED`. A trusted verdict can still be wrong. See the [local release audit](docs/agent-handoff/r07-release-manifest.md).

### End-to-end via API

Register once, log in to obtain a JWT token, and inspect available providers:

```bash
curl -fsS http://localhost:8000/api/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"you@example.com","password":"Str0ng!Passphrase2026","full_name":"You"}'

TOKEN=$(curl -fsS http://localhost:8000/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"you@example.com","password":"Str0ng!Passphrase2026"}' \
  | python3 -c "import json, sys; print(json.load(sys.stdin)['access_token'])")

curl -fsS http://localhost:8000/api/v1/models/providers \
  -H "Authorization: Bearer $TOKEN"
```

---

## API Reference

Interactive Swagger docs: <http://localhost:8000/docs> · ReDoc: <http://localhost:8000/redoc>.

- **Auth:** `POST /api/v1/auth/{register,login,logout}` · `GET /api/v1/auth/me`
- **Knowledge Bases:** `POST/GET /api/v1/knowledge-bases` · `GET/DELETE /api/v1/knowledge-bases/{id}` · `GET/POST …/{id}/documents` · `POST …/{id}/snapshots` · `POST …/{id}/rollback/{snapshot_id}`
- **Analyses:** `POST/GET /api/v1/analyses` · `GET …/{id}` · `GET …/{id}/{claims,evidence,trace,detail,export}` · `POST …/{id}/stream-ticket` · `GET …/{id}/stream` (SSE)
- **Documents & Evidence:** `GET/DELETE /api/v1/documents/{id}` · `GET …/{id}/chunks` · `GET /api/v1/{evidence,claims,conflicts}`
- **Ops:** `GET /api/v1/health{,/ready,/detailed}` · `GET /api/v1/metrics` · `GET /api/v1/models/{providers,hardware}` · `POST /api/v1/models/gemini/check` · `POST /api/v1/models/memory/trim`
- **Internal (service-token gated):** `POST /api/v1/internal/{tokens,ingest/document,search,verify/claims}` · `GET /api/v1/internal/status`

---

## Testing & Quality Gates

Run from the repository root. In PowerShell, use `.\apps\api\.venv\Scripts\python.exe` for the Python executable and `npm.cmd` for npm.

```bash
apps/api/.venv/bin/python -m pytest apps/api/tests -q
apps/api/.venv/bin/python -m ruff check apps/api/app apps/api/tests scripts
apps/api/.venv/bin/python scripts/checks/apply_ports.py --check
npm --prefix apps/web test
npm --prefix apps/web run lint
npm --prefix apps/web run build
```

For type checking, run `bash scripts/checks/typecheck_ratchet.sh` on macOS or Linux. On Windows, run `.\apps\api\.venv\Scripts\python.exe -m mypy --config-file apps/api/pyproject.toml apps/api/app`. The browser and load tests require a running stack. See [scripts](scripts/README.md) for details.

### Evaluate a running backend

Follow the [baseline procedure](docs/evaluation/methodology.md) with all seven fixture files in a fresh knowledge base. The runner checks uploaded hashes and versions before the 27 questions. Raw reports stay local in `docs/evaluation/results/`.

In the [December 18 runs](docs/engineering/backend-model-readiness-2026-12-18.md), MLX Llama matched 20 of 27 expected answer or abstention outcomes. Recall@8 was 95.8% across 24 eligible queries. Seven answerable questions ended in abstention. Neither metric measures factual accuracy, and citation correctness was unscored.

---

## Security

- **Auth:** HS256 JWT (`iss`/`aud`, JTI revocation denylist), bcrypt cost 12, MongoDB TTL login lockout (`failed_logins`).
- The API applies `RATE_LIMIT_PER_MINUTE` per client across routes and per route. It reads `X-Forwarded-For` only from explicitly configured `TRUSTED_PROXIES`.
- **RAG Defenses:** XML `<premise>`/`<query>` fences, prompt-injection stripping, citation URL filtering, Pydantic v2 upload validation, and scoped MCP service tokens.

See [SECURITY.md](SECURITY.md), [docs/security/security-controls.md](docs/security/security-controls.md), and [docs/security/threat-model.md](docs/security/threat-model.md).

---

## Documentation

- **Master Docs Index:** [docs/README.md](docs/README.md)
- **Living Engineering Log:** [docs/engineering/backend-changelog-and-recommendations.md](docs/engineering/backend-changelog-and-recommendations.md)
- **System & RAG Architecture:** [docs/architecture/architecture.md](docs/architecture/architecture.md) · [docs/architecture/rag-architecture.md](docs/architecture/rag-architecture.md)
- **Project status:** [Execution log](docs/agent-handoff/execution-log.md) · [Decisions and research holds](docs/agent-handoff/decision-log.md)
- **Research Evaluation:** [docs/research/README.md](docs/research/README.md) · [docs/evaluation/methodology.md](docs/evaluation/methodology.md)
- **Contributing:** [CONTRIBUTING.md](CONTRIBUTING.md)
