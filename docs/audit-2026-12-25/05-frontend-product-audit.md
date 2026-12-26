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
| F1 | **High** | **FIXED** | **Landing benchmarks untraceable.** **FIXED 2026-12-25 (`f6e3aca` + Helium audit):** replaced with committed clean `v1.39` Ollama `granite4.2:3b` run (`9fbcb8f` per `MANIFEST.json`, `baseline-20261225-v139/`), pinned URLs to tag `baseline-v1.39-freeze`, rendered `Raw run JSON` as clickable link, added 5 s poll disclosure (`--poll-interval 5.0`), disclosed `top_k 8` eval vs `<=3` gen segments, `q011` (`completed` missing `"14 days"`), and `q013`/`q014` (`50%` recall). |
| F2 | **High** | **FIXED** | **SimulationSandbox scenarios untraceable.** **FIXED 2026-12-25 (`f6e3aca` + Helium audit):** verbatim `q010`, `q015`, `q016`, `q026` from clean `v1.39` Ollama run; fixed `q010` claim 2 citation (`limits-2026.txt · chunk 0`), disclosed `citation correctness 0%`, `q010` claim 2 explanation quirk, and `q015` quoted-sentence mismatch. |
| F3 | Med | **FIXED** | **Recovery bound/trigger stale in landing + README.** **FIXED 2026-12-25 (`9fbcb8f`, `f6e3aca`):** synced to `max_recovery_attempts: 1` and `verdict_status != PASS` trigger across `README.md`, `capabilities.js`, `pipeline.js`, and `comparison.js`. |
| F4 | Med | **FIXED** | **Hero stat selective / misleading.** **FIXED 2026-12-25 (`f6e3aca` + Helium audit):** relabeled as unversioned pre-`1.39` `gemma3-1b` probe (`96.3%` recall, `37.0%` answer accuracy — percentages, `16` abstentions + `1` wrong completed answer = `21/33` total abstentions, fixing the buggy top-level `false_abstentions` count of 17). Fixed `HeroSection.jsx` header (`1 unchecked`, single `v1.39` run) and disclosed `q010` `0%` citation correctness. |
| F5 | Med | PARTIAL | Live E2E spec now env-gates credentials (no hardcoded fallback) and has an honest route-smoke docstring (`workflow.live.spec.js:1-8`); full upload → chunks → SSE → export live flow remains unautomated until a live-store fixture is provisioned. |
| F6 | Med | **FIXED** | Playground observation cap raised from `300_000` to `600_000` ms (`useAnalysisStream.js:7`) to match backend `max_analysis_seconds: 600`; tests updated. |
| F7 | Low-Med | PARTIAL | Internal provider `base_url`s rendered to any authenticated user (`AIEngineSelector.jsx:119`, `LocalLLMPanel.jsx`); backend itself warns these "must not be publicly exposed" (`api/v1/models.py`). Auth-gated, mitigating. |
| F8 | Low-Med | PARTIAL | **Updated 2026-12-26:** added the 7 missing backend-emitted events to `traceEvents.js` (`analysis.grounding_gate`, `analysis.outage`, `claims.skipped_disabled`, `retrieval.routed`, `retrieval.self_heal_batch`, `retrieval.self_heal_failed`, `retrieval.web_grounded`). Remaining minor drift: verify helper-emitted `recovery.rewrite`/`regenerate`/`generation.*` labels against runtime streams. |
| F9 | Low-Med | **FIXED** | ClusterPanel hardcoded ports/fallbacks removed (`ClusterPanel.jsx`): no hardcoded `27017`/`6333` ports, Qdrant noted as embedded or remote, missing env/version report `Unknown`. |
| F10 | Low | **FIXED** | Backslash relative-URL bypass closed (`lib/url.js:10`): `allowRelative` now accepts only `/` or `#`, never `\\`. |
| F11 | Low | **FIXED** | Undefined CSS var `--icon-stroke` replaced with `gap: 0.35em` (`loaders.css:15`). |
| F12 | Low | **FIXED** | Added `lx-skip-link` skip links to `AuthLayout.jsx` and `NotFoundPage.jsx` (`id="main-content"`). |
| F13 | Low | **FIXED** | Added UTF-8 `maxBytes` (`<= 72 bytes`) rule to `lib/passwordRules.js`; `AuthPages.test.jsx` updated (6 rules total). |
| F14 | Low | **FIXED** | `AccountMenu.jsx:26-57` now focuses the first `menuitem` on open and implements `ArrowDown`/`ArrowUp`/`Home`/`End` roving keyboard focus alongside `Escape` close-to-trigger (uncommitted 2026-12-26). Sign-out remains immediate. |
| F15 | Low | **FIXED** | Replaced `<p>` inside `<button>` with `<span className="block ...">` in `ClaimRow.jsx:49-51`; removed redundant unconditional `focus:outline-none` in `CollectionLedger.jsx:140` (uncommitted 2026-12-26). |
| F16 | Low | PARTIAL | Duplicated/dead logic: telemetry markup ×2 (`Navbar.jsx:58-140` vs `EngineTelemetry.jsx:26-102`); 422 normalization ×2 (`httpClient.js:88-105` vs `apiResponse.js:81-172`); dead exports (`withRetry`, `normalizeError`, `ERROR_CODES`); bespoke KB fetch vs React Query elsewhere; localStorage engine override never expiry/user-checked (stale across logout on shared browser). |
| F17 | Low | PARTIAL | Added `Strict-Transport-Security` to `apps/web/public/_headers` (2026-12-26). Manifest still declares `display: standalone` with no service-worker registration; `connect-src` requires `VITE_API_URL` at build time. |
| F18 | Low | **FIXED** | `footer.js:51-57` pinned from `feature/citelatch-rebrand` to permanent commit `e7f902d`, matching `benchmarks.js` and `hero.js` (uncommitted 2026-12-26). |
| F19 | Low | **FIXED** | `PipelineArchitecture.jsx:75-79` overclaim replaced with honest statement ("checks each claim against retrieved passages and withholds answers that fail policy, reducing—not eliminating—unsupported output"; uncommitted 2026-12-26). |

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
