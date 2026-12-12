# Independent Audit — TrustRAG (2026-12-12)

> **Date:** 2026-12-12 · **Branch:** `feature/trustrag-refined` · **HEAD at audit start:** `8fdf1ee`
> **Role:** senior AI research scientist / RAG evaluation researcher / principal architect / security auditor / paper reviewer.
> **Mode:** read-only reconnaissance + live re-runs. No application code changed in this pass;
> pre-existing uncommitted P0 proxy fixes (4 files) were present and left untouched during the audit.
> This report does not overwrite any prior audit; it supersedes their stale portions only.

---

## 1. Verified baseline (re-run 2026-12-12)

| Check | Result |
|---|---|
| Backend tests | **992 passed** (`--no-cov`, 19s) |
| Frontend tests | **112 passed** (24 files) |
| ESLint 9 flat config | clean (`--max-warnings 0`) |
| `npm audit --omit=dev` | 0 vulnerabilities |
| Freeze manifest on disk | **stale**: `dirty:true` @ `c39bfb0`; `models.yaml` sha256 drifted (`b73bd…` → `f60e3…`); bge ONNX hash still matches |
| Docker daemon | unavailable in audit env → prior-session Docker/E2E/k6 "verified" claims rest on CI (`.github/workflows/ci.yml` `docker-build` job) + prior session, **not re-verified here** |
| Branch protection (`feature/trustrag-refined`) | **absent** (GitHub API 404, checked live) |
| Open PRs / issues via `gh` | none listed |
| TODO/FIXME in `apps/` | none found |

Prior health audits (`FINAL_PROJECT_HEALTH_REPORT.md`, `FINAL_REAUDIT_REPORT.md`) are pinned to
`6582f22`/`6155e22`, two commits behind HEAD, and quote 991 backend tests. Counts above supersede them.

## 2. Existing-audit validation

| Prior claim | Verdict |
|---|---|
| 991 backend @ 82.56% cov, macOS SIGABRT teardown exit 134 | Superseded (992 pass `--no-cov`; teardown diagnosed in `REMAINING_ISSUES_ANALYSIS.md` §2; `--cov-fail-under=78` gate exists) |
| FIX-01 "Done": zero-claim decomposition mislabelled `RETRIEVAL_FAILURE` | **Partial.** Message distinguished (`rag/agent/graph/nodes/verification.py:173`) but `diagnosis_type` remains `RETRIEVAL_FAILURE` (:185), and recovery routes on that label (`recovery.py:154`) → zero-claim answers trigger query-rewrite instead of re-decomposition. Behavioural, not cosmetic |
| FIX-02…04 Docker / E2E / k6 verified | ESLint 9 re-verified live; Docker/E2E/k6 not re-runnable in this env (no daemon/stack) — CI evidence only |
| Research gates 1/6 complete (`RESEARCH_READINESS_GAP_REPORT.md`) | **Still accurate.** Gates 2–6 incomplete; B1–B5/T-Full never run |
| RAGTruth "still running / NOT VERIFIED" (`final-research-audit.md` F5) | **Stale.** Run completed (`3154353`); `experiments/results/ragtruth/ragtruth-detection.json` present. As-run EMB AUROC **0.294** (polarity-inverted); inverted 0.706 is exploratory post-hoc and must not become the headline |
| HaluEval discrimination numbers | Reproduce from raw CSV (prior audit). Genuine negative result: relevance proxies anti-correlate with correctness (LEX 0.548 > EMB 0.378 > RERANK 0.368, chance 0.5) |
| RGB pool-leakage caveat (F1) + EMB query-prefix handicap (F2) | Both stand. Stored RGB JSONs predate the (then-uncommitted) `embed_query` fix and contain no `per_query_raw` |

No fabricated metrics were found in prior audits; numbers spot-checked recount/recalculate consistently.
Staleness is in status text, not in data.

## 3. Findings by severity

### Critical (research validity)
- **C-1.** No experiment compares T-Full against any baseline. The central claim — claim-targeted
  verification with temporal & provenance constraints improves factual precision / citation alignment /
  obsolete-version detection (H1–H3, `research-gap-and-evaluation-plan.md`) — is an **untested hypothesis**.
  Proxy runs (RGB/HaluEval/RAGTruth-sentence) measure relevance detectors, not the pipeline.
  *Evidence: publication checklist Gates 3–5; `final-research-audit.md` F10.*

### High
- **H-1.** Research branch unprotected: no required checks or reviews before merge/push.
- **H-2.** FIX-01 incomplete (see §2): wrong `diagnosis_type` drives wrong recovery action.

### Medium
- **M-1.** `docs/architecture/specifications.md` (declared source of truth in `CONTRIBUTING.md`) still
  contains Gemini-era sections (§7, §35 acceptance item 7) while "stale references cleaned" was claimed
  for live docs. Spec/code drift risk.
- **M-2.** Compose Qdrant dev-key fallback `${QDRANT_API_KEY:-trustrag-dev-key-change-me}`
  (`docker-compose.yml:28,83`). Mitigated by loopback port binding; JWT secret itself is properly
  validated (`config/settings.py:254`). Fail-closed outside loopback recommended.
- **M-3.** Freeze manifest regeneration was pending on a dirty tree at an old commit (now addressed by P0 sequence, §6).

### Low / Info
- God files (`services/pipeline.py` 1151L, `config/model_config.py` 958L, `kb_service.py` 739L,
  `main.py` 619L) with a sound deferral rationale (patch-target churn in tests). Agree: defer.
- Spot-checked sound: KB ownership enforced server-side (`kb_service.py` `_get_owned_kb_doc`),
  service-token revocation denylist (`api/deps.py`), JWT `iss`/`aud` + JTI revocation, rate limiting,
  loopback binds + `no-new-privileges` + resource caps in compose.

## 4. Literature & novelty assessment

Verified 2026-12-12 via OpenAlex (web search unavailable in audit env; Semantic Scholar API rate-limited).

- **Name collision (material):** "TrustRAG" is already published — arXiv 2025 *TrustRAG: Enhancing
  Robustness and Trustworthiness in Retrieval-Augmented Generation*; arXiv 2025 *TrustRAG: An
  Information Assistant with Retrieval Augmented Generation*; Qeios 2025 variant; EMNLP-source 2026
  *TrustRAG: Metadata-Governed RAG for Compliance-Oriented Question Answering*; arXiv 2026 blockchain
  variant. Any submission must cite and differentiate from these, and should consider renaming the contribution.
- **Established prior art:** Self-RAG (ICLR 2024), CRAG (2024), RAGTruth/ALCE citation evaluation,
  claim decomposition + NLI verification, hybrid retrieval + cross-encoder reranking.
- **Engineering integration (valuable, not novel alone):** torch-free ONNX hybrid retrieval, bounded
  LangGraph recovery (≤2), SHA-256 source-integrity audit, safe abstention, local-first providers.
- **Potentially defensible novelty (untested):** claim-targeted *secondary* retrieval with
  temporal-version propagation and separate provenance accounting, under identical budgets vs B1–B5.
  That experiment is the paper; until it runs, novelty is NOT VERIFIED.
- **Claims to narrow/remove now:** unconditional "improves factual precision"; RGB pool rankings as
  retriever-quality evidence; RAGTruth inverted AUROC as a primary result; any LLM-judge score as ground truth.

## 5. Publication feasibility

**Not submittable today** (prior FAIL verdict stands). HaluEval/RAGTruth proxy negatives can support a
measurement/analysis contribution meanwhile. Realistic venue sequence: workshop / system-demo track
after Gates 2–3 evidence; main conference only if H1/H2 survive identical-budget evaluation with
effect sizes, blind human evaluation (n≥200, κ≥0.75), ablations, and corrected statistics.

## 6. Phase plan & acceptance criteria (approved 2026-12-12: "Docs + P0 rerun")

| Phase | Work | Acceptance |
|---|---|---|
| **P0** (this pass) | Commit audit doc + pre-existing proxy fixes (`embed_query`, per-query raw RGB saving, B=10,000 bootstrap, Qdrant schema pin in freeze manifest); rerun RGB refine+fact; regenerate freeze manifest on clean tree | RGB JSONs contain `per_query_raw`; EMB numbers from query-prefixed embeddings; manifest `dirty:false` with `qdrant_schema`; targeted tests + ruff pass |
| P1 | Dataset provenance/licence freeze; WikiContradict sourced or formally excluded; mirror audits (TimeQA/FEVER/HotpotQA); FreshQA canonical sheet frozen | Gate 2 checklist items evidenced or explicitly excluded with rationale |
| P2 | Identical-budget B1–B5 + T-Full generation runs (≥3B decoupled verifier, temp 0.0, same chunker/index); ALCE citation scoring | Raw predictions + traces preserved; served k=3/k=8 retrieval metrics |
| P3 | Blind dual human annotation n≥200, κ≥0.75, adjudication | Rubric + annotations released |
| P4 | Ablations (5 remaining), bootstrap B=10,000, Holm–Bonferroni per family | Gate 5 complete |
| P5 | Clean-tree release package at submission commit | Gate 6 complete |
| Product (parallel, small) | Branch protection; finish FIX-01 diagnosis split + recovery-routing test; spec §7/§35 alignment; compose dev-key fail-closed | Each with unit test / `gh` verification |

Claim→evidence map: H1/H2/H3 currently map to **no pipeline evidence** (proxies only).
No claim in this report depends on LLM-as-judge scores.

## 7. What was not checked

Live-stack behaviour (MLX/llama.cpp/Ollama servers, Docker runtime, Playwright E2E, k6) — no daemon or
running stack in audit env. `pip-audit`/`deptry`/`vulture`/`knip` not installed. Full-corpus security
pentest out of scope; security findings above are spot-checks, not a penetration test.
