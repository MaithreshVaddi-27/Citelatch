# Repository Cleanup Manifest

**Policy:** Never delete datasets, raw results, rejected experiment legs, superseded research documents, or historical evidence.

| Path | Action | Executed? | Reason / Evidence |
|---|---|---|---|
| `experiments/results/**` | **KEEP** | Retained | Raw experiment summaries, manifests, and rejected legs. |
| `docs/engineering/benchmark-results/**` | **KEEP** | Retained | Historical benchmark snapshots. |
| `docs/research-paper/main.tex`, `CiteLatch_Research_Paper.pdf`, `REMAINING_WORK.md` | **KEEP** | Retained | Current manuscript draft and evidence checklist. |
| `docs/research-paper/figs/**` | **ARCHIVE** (by index) | Retained | Dec 12 figures from superseded draft; preserved for provenance. |
| `docs/research-readiness/**`, `docs/research/**` | **KEEP** | Retained | Historical multi-revision audit provenance. |
| 17 untracked files (`docs/agent-handoff/**`, `docs/engineering/manual-ui-review-2026-12-17.md`) | **KEEP** | Retained | Owner decides whether to commit or archive locally. |
| `apps/web/public/.well-known/ard.json`, `manifest.json`, `index.html`, `public/trustrag-icon.svg` | **UPDATE** | **Yes** | Updated public-facing URNs and icon filename to `citelatch`. |
| `docs/agent-handoff/p04-e4-paired-pilot.md`, `docs/research/reports/model-compatibility-report.md` | **UPDATE** | **Yes** | Replaced 4 local-only/gitignored broken links with explicit inline-code notes. |
| `apps/api/.venv/` + stale `__pycache__` | **UPDATE** | **Yes** | Refreshed editable install from `TrustRAG` to `Citelatch` path. |
| `.trustrag-serve/`, `:memory:.ses`, `docs/research-paper/build/TrustRAG_Research_Paper.pdf` | **DELETE** (local ignored) | **Yes** | Safe local scratch / stale pre-rebrand PDF build artifact. |
| `apps/api/.model_cache/export-tkh_9wsr`, `export-z6d63azo` | **KEEP** | Retained | `export-tkh_9wsr` shares inode `2759186` (hardlink count 2) with live `reranker-ms-marco-MiniLM-L-6-v2_int8.onnx.data`. |
| `experiments/scripts/**` | **KEEP** | Retained | 99 Ruff findings, outside CI scope. Deferred to avoid unverified research-script churn. |
| `docs/final-audit/**` | **UPDATE** (new) | **Yes** | Required 10-file final audit documentation set. |
