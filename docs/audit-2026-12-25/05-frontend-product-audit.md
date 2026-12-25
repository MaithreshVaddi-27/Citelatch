# 05 — Frontend & product UX audit

**Status: COMPLETE (2026-12-25).** Source read directly; backend traced only for contract verification.
No live browser, Lighthouse, or test-suite run performed (see Skipped).

## 1. Product UX as-built

**Public landing (`/`)** — Lazy-loaded marketing page: navbar → hero (two static claim records) →
pipeline diagram → `SimulationSandbox` (four static scenario buttons) → capabilities explorer →
benchmark tabs → comparison matrix → CTA/footer. No API calls. All copy/numbers hardcoded in
`src/components/landing/data/*.js`.

**Auth (`/login`, `/register`)** — `main.jsx:11` fire-and-forgets `authService.restoreSession()`
(`GET /auth/me`) before first render; guards in `App.jsx:44-68` wait on `sessionRestoring`.
Login: `POST /auth/login` → access JWT memory-only (`store/authStore.js:64`), httpOnly cookie server-side.
Register auto-logs in, falling back to `/login?registered=1`. Logout revokes server-side then clears (`services/auth.js:63-77`).

**Knowledge bases** — React Query CRUD; upload with progress (120 s timeout, `api.js:34-42`), accept list
matching backend formats; document page shows hash/size/effective window + first 50 chunks.

**Playground** — KB/provider/model selectors (providers poll 8 s), web-search switch hardcoded to `'tavily'`
(`PlaygroundPage.jsx:20`). Submit → `POST /analyses` → SSE ticket → EventSource + 2 s REST reconciliation →
detail fallback → ResultsPanel tabs (Answer/evidence/Claims/Trace).

**Dashboard/Evidence/Claims/Conflicts/Traces/Settings** — Async-state driven; polling 5–30 s with
partial-failure banners; settings composes health/cluster/hardware/LLM/embedding/registry/account panels.

## 2. Findings

| # | Sev | Status | Finding (file:line) |
|---|---|---|---|
| F1 | **High** | DEFECTIVE | **Landing benchmarks untraceable.** `benchmarks.js:30-38,51` cites `docs/evaluation/results/trustrag_baseline_reliability_phase1_1.29_20261106T130113Z.json` — **file absent** (dir has only `backend-20261218/`, `baseline-20261223/`, `baseline-20261224-v136/v139/`); filename occurs only in `benchmarks.js`, `scenarios.js`, `09-pages.md`. All figures (Recall/MRR/nDCG 88.9%, snippet 85.2%, coverage 74.1%, citation 100%, latencies 2581/5145/15903/18809 ms) unverifiable, and disagree with methodology table (recall .88, coverage .92, p50 3624, p95 13448) **and** current v1.39 run (recall .958, MRR .972, outcome .815). `LandingPage.jsx:69` captions a missing run. |
| F2 | **High** | DEFECTIVE | **SimulationSandbox scenarios untraceable.** `scenarios.js:22-29` cites the same missing file + absent `…/mlx/trustrag_baseline_mlx_1.28_…json`; analysis IDs occur only in `scenarios.js`. Component claims "Nothing here is a mock… read back out of the run record" (`SimulationSandbox.jsx:8-15`) — not checkable from repo. Internal config conflict too (1.28 audit text vs 1.29 provenance line). |
| F3 | Med | DEFECTIVE | **Recovery bound/trigger stale in landing + README.** "Up to two attempts" (`capabilities.js:41`, `pipeline.js:62`, `comparison.js:47`, `README.md:51`) vs shipped `max_recovery_attempts: 1` (`models.yaml:273`). Trigger wrong too: "reliability < 0.50 → recovery" vs actual `verdict_status != PASS` (`edges.py:29-44`); 0.50 is abstain floor, not trigger. |
| F4 | Med | PARTIAL | Hero stat selective: "33-question test, 26 of 27" **verified** (computed from `eval_accuracy_gemma3_1b.json`: n=33, answerable=27, recall .963) — but same file's `answer_accuracy 0.3704`, 17 false abstentions omitted from landing. |
| F5 | Med | DEFECTIVE | Live E2E spec doesn't do what it documents: promises login→upload→chunks→SSE→export, body only navigates + asserts headings/no-console-errors (`workflow.live.spec.js:4-7`). Hardcoded fallback credentials `:17-18` when env unset. |
| F6 | Med | PARTIAL | Playground observation cap 300 s (`useAnalysisStream.js:7,120-126`) < backend `max_analysis_seconds: 600` (`models.yaml:310`); runs >5 min show `OBSERVATION_TIMEOUT` while still executing. |
| F7 | Low-Med | PARTIAL | Internal provider `base_url`s rendered to any authenticated user (`AIEngineSelector.jsx:119`, `LocalLLMPanel.jsx`); backend itself warns these "must not be publicly exposed" (`api/v1/models.py`). Auth-gated, mitigating. |
| F8 | Low-Med | PARTIAL | Trace-event taxonomy drift both ways: backend emits `analysis.outage`, `analysis.grounding_gate`, `claims.skipped_disabled`, `retrieval.routed/self_heal/web_grounded` — absent from `traceEvents.js` (raw-string fallback labels); frontend-only `recovery.rewrite/regenerate` etc. have no backend emitter found — Playground recovery labels appear unreachable. |
| F9 | Low-Med | DEFECTIVE | ClusterPanel hardcodes Mongo 27017 / Qdrant 6333 (`ClusterPanel.jsx:17,24`) — README states embedded Qdrant needs no port. Fabricates `'development'`/`'0.1.0'` fallbacks when health omits them. |
| F10 | Low | PARTIAL | Backslash relative-URL bypass: `"\\evil.example"` passes `allowRelative` (`lib/url.js:10-17`) → rendered target=_blank anchor (`FormattedAnswer.jsx:45-52`). Phishing vector from model markdown; not script XSS. |
| F11 | Low | DEFECTIVE | Undefined CSS var `--icon-stroke` (`loaders.css:15`) — sole occurrence repo-wide; gap invalid, orbs collapse. Exactly the token-bug class `08-verification.md` warns about. |
| F12 | Low | DEFECTIVE | No skip link on auth/404 routes (present in `AppLayout.jsx:45`, `LandingPage.jsx:27`; absent `AuthLayout.jsx`, `NotFoundPage.jsx`) — contradicts `05-accessibility.md:97`. |
| F13 | Low | PARTIAL | Password >72-byte ceiling not mirrored client-side (`lib/passwordRules.js` no max rule; no `maxLength`) — valid-looking passwords 422 server-side. |
| F14 | Low | PARTIAL | AccountMenu not an APG menu: `role=menu` without arrow-key nav/focus-in (`AccountMenu.jsx:71-100`); sign-out immediate vs Settings confirm (inconsistent). |
| F15 | Low | PARTIAL | Invalid nesting `<p>` in `<button>` (`ClaimRow.jsx:41-51`); toggle `focus:outline-none` exception (`CollectionLedger.jsx:140`). |
| F16 | Low | PARTIAL | Duplicated/dead logic: telemetry markup ×2 (`Navbar.jsx:58-140` vs `EngineTelemetry.jsx:26-102`); 422 normalization ×2 (`httpClient.js:88-105` vs `apiResponse.js:81-172`); dead exports (`withRetry`, `normalizeError`, `ERROR_CODES`); bespoke KB fetch vs React Query elsewhere; localStorage engine override never expiry/user-checked (stale across logout on shared browser). |
| F17 | Low | PARTIAL | Manifest declares `display: standalone` but no service-worker registration anywhere — installability unsupported. `_headers` sets no HSTS; `connect-src` correct only if `VITE_API_URL` present at build. |
| F18 | Low | PARTIAL | Hardcoded `feature/citelatch-rebrand` branch URLs in landing data (rot on rename/merge). Methodology + hero links resolve to existing files (**VERIFIED**). |
| F19 | Low | PARTIAL | Overclaim in empty-state primer: "deterministic pipeline that stops a hallucination leaving the system" (`PipelineArchitecture.jsx:76-77`) vs README's own "A confident answer can still be wrong" and 22/27 best outcome. |

## 3. Verified strengths (VERIFIED)

- **Auth/CSRF/storage:** httpOnly access cookie + readable CSRF cookie, double-submit for cookie mutations,
  Bearer exempt; frontend echoes CSRF same-origin only, JWT memory-only, legacy token purged,
  401 clears only matching session, server-side logout revocation.
- **SSE:** short-lived single-use ticket, JWT never in URL, 60 s TTL; terminal events match backend;
  REST reconciliation + detail fallback with unavailability flags.
- **API contracts match backend schemas** for all traced flows (auth, KB CRUD, documents/chunks, upload
  formats, analysis create/detail, conflicts, providers/hardware/registry, health). Minor label drift:
  `EvidenceChunk.jsx:126-131` falls back `dense_score→retrieval_score` etc. — works.
- **Landing code samples import real modules** (all grep-confirmed incl. MCP tool `citelatch_verify_claim`);
  hero SHA-256 hashes match fixture corpus recomputed locally.
- **XSS surface minimal:** zero `dangerouslySetInnerHTML`; react-markdown without rehype-raw, scheme-checked
  links, same-origin images. Exception F10.
- **Contrast tokens as documented** (computed): silver-500 5.26–5.73:1; crimson-400 ≥5.06:1 text;
  `check_token_drift.py` passes. Silver-600 never used as text.
- **Error/empty/loading states strong:** `AsyncState` everywhere; partial-error vs stale distinguished;
  Conflicts partial-error prevents false all-clear. No hardcoded API URL in src. Landing anchors resolve.

## 4. Docs vs reality

| Claim | Reality |
|---|---|
| "Every figure comes from one measured run, caption names it" (`LandingPage.jsx:69`); "Do not add a number without a source" (`benchmarks.js:10-13`) | Source run file **missing from repo** (F1/F2). `09-pages.md` records this exact fabrication class as previously fixed — fix incomplete. |
| README Dec-23/24 numbers | **Verify** against `baseline-20261223/` artifacts (Ollama .8148/cit .7632/13.81s; llama.cpp .7407/cit 1.0/10.75s). Config badge + "twice" stale (F3). |
| Accessibility doc: skip link every route; "33 unit tests" | Skip link absent auth/404 (F12). Test count stale (~134 occurrences, 26 files). |
| `08-verification.md`: "known backend defect: evidence/claims/detail 500" | Outdated — `serialize_evidence` now coerces `document_id` to str (`pipeline.py:216`). |
| Lighthouse-100 tables (`05:187`, `08:102`, `09-pages`) | Unverifiable from source (no browser run); dated snapshots, not current evidence. |

## 5. Files inspected / not inspected

**Inspected:** App/main, services, lib, store; all pages; hooks (stream/model/KB/health/engine);
landing data files + sandbox/benchmarks/hero components; workbench/results/playground/settings(kb/layout)
components traced; package/vite/playwright/tailwind configs, index.html, public headers/manifest/robots,
e2e specs; tokens/base/loaders CSS; README, design docs 05/08/09, methodology; backend contract files;
hero/v1.33/v1.39 artifacts computed; token-drift script executed (passes).

**Not inspected:** unit-test bodies (26 files counted, not run); dashboard chart internals beyond two
components; landing diagram/explorer/matrix rendering internals; most CSS beyond tokens/base/loaders;
`dist/**` beyond sizes; live app (no browser/Lighthouse/runtime).

**Skipped:** running app/tests/Lighthouse — runtime behaviour and Lighthouse-100 claims remain unverified.
Key risk: landing headline numbers cite absent artifacts (F1/F2) — may exist in an untracked archive,
but as-shipped they are unverifiable and stale vs config 1.39.
