# Corrections Log

All changes applied on **2026-12-22** after owner approval. **No commits, pushes, or releases performed.**

| # | Priority | Target | Change | Reason |
|---|---|---|---|---|
| 1 | P1 | `apps/api/.venv/` + stale `__pycache__` | Reinstalled editable `trustrag-api` with `uv sync --frozen --python 3.12 --extra dev --extra local-models --extra cloud --reinstall-package trustrag-api --offline` and cleared `apps/api/{app,tests}/__pycache__`. | Editable install and `.pyc` files referenced pre-rename `TrustRAG` directory. |
| 2 | P2 | `docs/agent-handoff/p04-e4-paired-pilot.md` | Replaced 3 broken relative links to local-only E4 JSONLs with explicit inline-code paths. | Files are intentionally local/gitignored; eliminates false-positive broken links. |
| 3 | P2 | `docs/research/reports/model-compatibility-report.md` | Replaced 1 broken relative link to `apps/api/data/qdrant/meta.json` with inline-code note `(gitignored)`. | Target is local Qdrant state. |
| 4 | P2 | `apps/web/public/trustrag-icon.svg` → `citelatch-icon.svg`, `index.html`, `public/manifest.json` | Renamed public SVG favicon and updated both references. | Complete public-facing rebrand without altering breaking technical IDs. |
| 5 | P2 | `apps/web/public/.well-known/ard.json` | Updated `urn:air:trustrag.local:workbench:{trustrag,api}` → `urn:air:citelatch.local:workbench:{citelatch,api}`. | Align public discovery metadata with CiteLatch name. |
| 6 | P3 | `.trustrag-serve/`, `:memory:.ses`, `docs/research-paper/build/TrustRAG_Research_Paper.pdf` | Removed 3 safe local gitignored scratch items. Left `export-tkh_9wsr` intact due to hardlink (`inode 2759186`, links `2`) with live reranker weights. | Remove obsolete local scratch safely without risking live ONNX cache. |
| 7 | P1 | `docs/final-audit/*.md` (10 files) | Created final audit documentation package. | Required deliverable; historical reports preserved untouched. |
