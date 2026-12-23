# Re-audit addendum — 2026-12-13 (Muse Ember, HEAD `ec7311a`)

Fresh evidence appended to the 2026-12-12 audits (which remain the detail record; nothing overwritten).

- **Suites:** backend **1031 passed** `--no-cov` (28.4s); frontend **113 passed**; ESLint clean; tokens 14/14; `npm audit --omit=dev` 0; mypy ratchet 0 (133 files); ports `--check` PASS; doctor PASS×9 (live stack DOWN — expected).
- **Lint gap:** `experiments/scripts/` fails ruff (223 errors) — outside CI scope (`app tests scripts` only, format-clean 225 files). Research scorers need a lint policy (P03).
- **Fixed since deep-audit §5b:** FIX-01 `VERIFICATION_FAILURE` split + recovery routing verified in code; integrity `UNVERIFIED` status verified; temporal fail-closed verified; compose dev-key removed (CI smoke literal remains); ClaimInspector UNCHECKED filter present; ESLint 9 + jsx-a11y landed.
- **Residual:** semantic-cache claims persist in `project-guide.md`/`rag-architecture.md`/`rag-deep-dive.md`; spec reranker YAML `cache_enabled:true`; freeze @`48942b0` stale vs HEAD `ec7311a`.
- **Branch:** 38 ahead / 0 behind origin (fetched); protection ON verified live via `gh api` (strict, 4 contexts, `enforce_admins=false`).
- **E2-scoped fragments:** `experiments/results/e2scoped/` B1=5, B2=5, B3=21 lines (untracked) — **incomplete, do not score**. Sequencer was stopped per user direction.
- **Literature (TinyFish fresh):** Ge et al. EMNLP 2026 TrustRAG confirmed (ACL Anthology 2026.emnlp-main.1533); WikiContradict data confirmed (`ibm.biz/wikicontradict`, NeurIPS 2024); Self-RAG/CRAG/SAFE records confirmed. Journal primary: *Knowledge-Based Systems* (APC USD 3,240 OA, Scopus/SCIE — ScienceDirect Insights fetched).
- **Unresolved (stack down):** coverage %, Playwright E2E, k6, Docker runtime, live generation. Closure path: P09/P10.
- **Live closure (same day, follow-up):** stack started via `serve.py serve --detach`. Coverage **82.91% exit 0**; pip-audit **clean**; MLX live analysis **completed/TRUSTED 1.0 (14.6s, 2 SUPPORTED claims)**; llama.cpp LFM2.5-1.2B **abstained + recovery (10.3s)**; k6 **PASS (p95 9.04ms, 100% checks)**; Playwright auth/design/workflow-live **green** after 3 working fixes (authStore `_restoring=true` deep-link race, stale E2E specs vs cookie auth); Docker **build 1.16GB + container healthy**. Full-suite parallel+LIVE E2E hits login 5/min limiter locally (CI unaffected, 3 logins). Detail: `../agent-handoff/execution-log.md` live block. P09/P08 shrunk accordingly.

Handoff pack: `../agent-handoff/README.md`.
