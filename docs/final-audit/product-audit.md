# Product Audit

> **Superseded snapshot (2026-12-24/25):** See [docs/audit-2026-12-25/02-technical-findings.md](../audit-2026-12-25/02-technical-findings.md) for the current `2026-12-26` technical audit (`F-01`–`F-21` fixes, `P1-6` live-store CI, and `CI 11/11` green).

**Verdict:** **CONDITIONALLY READY**

## Architecture & Quality Gates

- **Stack:** FastAPI (Python 3.11–3.12, Pydantic v2, LangGraph), React 18 / Vite 6 / Tailwind CSS 3 / TanStack Query 5 / React Router 7, ONNX Runtime (`bge-small-en-v1.5` + optional `ms-marco-MiniLM-L-6-v2` int8), embedded Qdrant + MongoDB 7+.
- **CI (`.github/workflows/ci.yml`):** Covers backend lint/format/mypy ratchet, config validation, pytest (with 78% coverage floor), frontend lint/test/token-drift/build, cross-platform smoke (macOS + Windows), Playwright E2E, k6 load smoke, Docker build + Trivy SARIF, and Compose smoke.
- **Security (`.github/workflows/security.yml`):** Covers `pip-audit --strict` on locked requirements, `npm audit --audit-level=high`, Gitleaks full-history scan, `.env` check, `models.yaml` secret check, and Bandit SAST.
- **Secret scan (local):** 0 matches for private keys, AWS keys, GitHub tokens, or OpenAI project keys in tracked files.

## Verified Findings & Resolutions

1. **Stale editable install path (FIXED):** `apps/api/.venv` still pointed to `/Users/maithresh/Documents/Dev-Eng/Projects/TrustRAG/apps/api/` after the repository rename. Refreshed via `uv sync --frozen --python 3.12 --extra dev --extra local-models --extra cloud --reinstall-package trustrag-api --offline` and cleared stale `__pycache__`.
2. **Full CiteLatch rename (FIXED):** Updated `apps/web/public/.well-known/ard.json` URNs, `apps/web/public/manifest.json`, `apps/web/index.html`, and renamed `trustrag-icon.svg` to `citelatch-icon.svg`. Commit `bae8d51` renamed the database default (`citelatch_db`), JWT issuer/audience, cookies, Prometheus metrics, MCP tools, Docker/CI identifiers, and package names (`citelatch-api` / `citelatch-web`). The deprecated `TRUSTRAG_TRACING`, `TRUSTRAG_TIER`, `TRUSTRAG_STATE_DIR`, and `TRUSTRAG_PYTHON` env fallbacks were subsequently removed in favor of `CITELATCH_*` only.
3. **Sandbox hardware test (`test_get_optimal_torch_device`):** Fails inside the macOS sandbox because Metal GPU access is blocked (`torch` reports `cpu` while the torch-free profile reports Darwin arm64 `mps`). The test itself is intentionally strict and was **not** weakened. Re-verify outside the sandbox on Apple Silicon.

## Operational Caveats Carried Forward

- Per `docs/engineering/backend-model-readiness-2026-12-18.md`, MLX Llama 3.2 3B matched 20/27 expected statuses on `baseline_v1` (7 extra abstentions, Recall@8 95.8%). No explicit segment markers survived in baseline answers, so citation correctness was unscored.
- Gemini 4 Hydrogen previously returned HTTP 503 / timeout at 180 s; Gemini 3.5 Flash-Lite passed the 3-question synthetic check in 4.1 s median.
- Live end-to-end UI + browser walkthrough (desktop & mobile) was not re-run in this audit session.
