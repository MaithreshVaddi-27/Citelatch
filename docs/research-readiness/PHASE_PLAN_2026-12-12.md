# TrustRAG — Complete Re-Check & Phase-by-Phase Plan (2026-12-12)

> Status: **AWAITING APPROVAL** — no new implementation until approved.
> (Already-running background eval leg is the only in-flight activity.)
> Prior audits are not modified by this plan; it supersedes their TODOs.

## 0. Verified baseline (re-checked 2026-12-12, live)

| Item | State |
|---|---|
| Branch / commits | `feature/trustrag-refined`, 21 ahead of origin, **not pushed** |
| Backend tests | **1002 passed** (`--no-cov`) |
| Frontend tests / lint | 112 passed / clean (ESLint 9) |
| Ruff (CI scope) / mypy ratchet | clean / **0 errors** (ceiling 0) |
| Port registry | `--check` OK |
| Branch protection | **ON** (strict; CI Gate + Backend Lint/Tests + Frontend Lint&Tests; admins bypass) |
| npm prod audit | 0 vulnerabilities |
| Running now | mongod (tmp dbpath), llama-server :9931 pilot leg (~10/27), API (llama_cpp), throwaway pilot user (token in tmp creds — revoke at teardown; it appeared in `ps` via runner `--token`, the known CLI-arg exposure) |
| Working tree | clean except untracked `experiments/results/gate3-lite/mlx-llama3.2-3b/` |

### Done since the 2026-12-12 independent audit (verified)
- FIX-01 completed (`VERIFICATION_FAILURE` + recovery routing, tests)
- Compose Qdrant dev-key fallback removed; spec provider drift aligned
- RGB rerun with BGE query prefix + per-query raw (MRR recalculates exact); Qdrant schema pinned in freeze manifest; manifest regenerated clean-tree twice
- Frontend sweep batch: tablist keyboard nav, partial-failure honesty (Conflicts), health-timeout offline, JWT origin guard, console sanitization, dead-code removal, E2E route fix
- Scripts sweep batch: kill-scope (run_matrix, serve identity-gated listeners), fail-closed typecheck ratchet (proven exit 2), resilience path bug, ONNX verify propagation, CI JWT-secret removal, `npm ci`, Dependabot added
- Backend Highs (all 4): internal-search tenant binding ✓, MCP per-tool permissions + model allowlist ✓, LLM ledger effective-provider cap + pre-call refusal ✓, page-image retention bounded (parser cap + incremental pipeline) ✓
- Eval defects: baseline→RAGAS `reference` populated; `_common` registry-derived ONNX paths; `_common` offset corruption fixed (both branches); RAGBench `[key,text]` unpacking fixed + rerun (as-run inverted preserved + disclosed correction)
- Dataset freeze manifest (33 files, SHA-256, licences); Holm–Bonferroni applied to stored families; RAGTruth corrected AUROC from saved scores; WikiContradict identity verified (NeurIPS'24, arXiv:2406.13805), data still unlocated
- Gate-3-lite legs: gemma3:1b (Ollama, historical) done; qwen3 rejected-422 preserved + partial discarded per direction; **MLX Llama-3.2-3B done** (outcome-match 0.889, keyword-hit 0.87); llama.cpp in flight

### Current honest score: **6.5–7 / 10**
Engineering/product ~7.5 (gates green, Highs fixed; Mediums below hold it back).
Security ~8. Research **4/10** (pilot-grade Gate 3, no human eval, Gates 2/5 partial).

---

## Phase 1 — Finish in-flight legs & artifacts (hours, no new code paths)
1. Llama.cpp leg completes → score all fixture legs paired (McNemar on
   per-query keyword-hit/outcome, Wilson CIs already in scorer).
2. Commit MLX + llama.cpp artifacts; final `summary.json` via scorer
   (rejected dirs excluded).
- **Acceptance:** `experiments/results/gate3-lite/summary.json` with ≥3 legs;
  numbers cited in EVAL report Gate-3 section.

## Phase 2 — RAGTruth-QA generation pilot under MLX (30–60 min compute)
1. Restart MLX server + API (`AI_PROVIDER=mlx`); run `gate3_ragtruth_qa.py`
   (already parameterized): per-item KBs, detector threshold tuned on train-QA,
   paired TrustRAG-vs-original unsupported rates.
2. Generate blinded annotation sample (`make_annotation_sample.py`) →
   annotator CSV + separate key file.
- **Acceptance:** 30/30 records, `ragtruth-qa-summary.json`, sample CSV rows =
  items with both answers; checkpointing respected on rerun.

## Phase 3 — Backend Mediums A: authz/rate-limit/error-classification (days)
- `health.py` /metrics: reuse revocation-checked auth (`get_current_user/service`)
- `auth.py` limiter: shared `client_key` (per-peer bucket = global login DoS today)
- `rate_limiting.py`: trust only configured proxy CIDRs; rightmost-untrusted XFF; global per-client bucket
- `generation/runtime.py`: typed `GenerationError` instead of blanket `ABSTAIN`
- `generation/context.py`: reranker-order preservation; prune-to-budget incl. first
  segment; pass `context_chunks` to `strip_invalid_citations`
- `pipeline.py`/`schemas/analysis.py`: remove `answer_withheld` from user schema
- `retrieval.py`: sanitized URLs in trace `web_sources` (SSRF allowlist bypass)
- `parser.py` OCR: `text = ocr_result.text.strip() or native_text`
- **Acceptance:** per-item regression tests; full suite + ruff + mypy green.

## Phase 4 — Backend Mediums B: data integrity & lifecycle (days)
- KB snapshot: cleanup partial snapshot on failure (orphan KBs today)
- `delete_document`: vectors before metadata; ingestion re-checks tombstones
- Rollback: reject while original KB has pending docs/analyses
- `ocr_failed` propagation in all chunking strategies + attempt-stat resets
- `claims_evidence`: pagination >100, O(n²) conflict scan caps, exclude
  `EXTERNAL_UNAUDITED` from integrity conflicts
- SSE: subscribe-then-replay; loop until terminal (360s tick cap < 600s budget)
- `orchestrator.py` fused fallback imports the wrong function (works only via shim)
- `settings.py`: stop loading `apps/api/.env` (shadowing); Docker `ports.yaml` path
- `hardware.py` + `model_config.py` hardcoded fallbacks → config/loader validation
- `discovery.py`: evict uninstalled models (`replace=True` on successful discovery)
- `main.py`/`tracing.py`: LANGCHAIN_TRACING_V2 overwrite makes tracing unenableable
- Providers: ollama/llama defaults vs yaml (temperature, max_tokens plumbing);
  embedding cache case-collision; router tiebreak sort; client-pool `id()` →
  `WeakKeyDictionary`; registry lock around ONNX construction
- **Acceptance:** per-item tests; full suite + gates green.

## Phase 5 — Frontend remaining (days)
- **Design decision:** JWT localStorage → httpOnly cookie session (backend +
  CSRF) — separate small design doc before code. (Current High, mitigated by
  origin-guard + sanitized logging done in sweep batch.)
- Playground KB-load error surfacing; Document/Trace secondary-query errors
- Register/Login `aria-invalid`/`aria-describedby` associations
- Copy-feedback hook dedup (5 copies); `normalizeScore` funnel; 44px targets;
  dead `::selection`; `eslint-plugin-jsx-a11y` (fix findings it surfaces)
- **Acceptance:** frontend tests + lint (with a11y plugin) green.

## Phase 6 — Scripts/CI remaining (hours–days)
- `validate_resilience._stop` scoping to this repo's PIDs/dbpath
- `apply_ports --check`: fail on missing consumer files; require `mlx` key
- Bench/k6 known-password accounts → random per-run credentials (0600 file)
- `start_local_services.sh`: per-user state dir + PID identity check
- Baseline runner: row/token shape validation → documented exit codes
- CI: pin actions to SHAs (real SHAs only), pin pip tools, gitleaks in secret-scan
- **Acceptance:** shellcheck/`bash -n`, runner unit tests, CI green.

## Phase 7 — Research completion (days–weeks; Gate 4 needs humans)
1. **Gate 3 full**: formal B1–B5 + T-Full identical budgets (≥3B generator,
   decoupled verifier) — MLX 3B pilot methodology scales directly.
2. **ALCE pilot**: 20 ASQA items via per-item-KB pattern; citation P/R with
   non-generator entailment scorer.
3. **Gate 2 closure**: WikiContradict author contact; TimeQA/FEVER/HotpotQA
   mirror diffs vs official; FreshQA canonical sheet confirmation.
4. **Gate 4 execution**: annotators run the kit from Phase 2 (κ≥0.75,
   adjudication). **This is the one phase I cannot complete alone.**
5. **Gate 5**: pipeline ablations (reranker on/off = restart leg; recovery
   0/1/2), AUARC on pilot outputs, Span-F1-style scoring where applicable.
- **Acceptance:** checklist Gates 2–5 evidenced or explicitly excluded with rationale.

## Phase 8 — Publication & release finalization (hours, after Phase 7 items 1–3)
- Update `EVAL_REPORT_PER_DATASET_2026-12-12.md` Gate-3 section + publication
  package gate table with final numbers (no restated numbers without artifacts).
- Re-freeze both manifests at submission commit; versioned release directory.
- References final verification pass; venue pick (workshop first).
- Teardown: revoke pilot token (logout), stop servers, remove tmp Mongo data.
- Push branch (approval), open PR; optionally protect `main` identically.
- **Acceptance:** `dirty:false` freeze at HEAD, gates green, score re-stated.

## Dependencies & sequencing
- Phase 1 → Phase 2 (same API/stack; MLX restart between).
- Phases 3–6 independent of 1–2 (code-only; stack teardown after Phase 2 frees nothing).
- Phase 7.4 (humans) start recruiting ASAP in parallel — longest lead time.
- Phase 8 last.

## Risks
- 8 GB host: one local LLM server at a time; MLX 3B + API + Mongo fits, parallel legs do not.
- Pilot n=27/30: CIs wide; no superiority claims beyond paired pilot statistics.
- Branch protection strict mode: CI must stay green or merges block (admin bypass exists).
