# CiteLatch — Full Product & Research Publication Readiness Audit

**Date:** 2026-12-25 (updated 2026-12-26 @ `62b6e9e`) · **Branch:** `feature/citelatch-rebrand` · **HEAD:** `62b6e9e` (config `1.39`)
**Mode:** Audit + approved Phase 1/2 hardening & `Q1` ratification (`6c4a2fa`..`62b6e9e`). Historical experimental data and `P0-1` preserved.

Prior audit docs under `docs/final-audit/` were treated as claims to verify, not truth.
All findings below carry file evidence and a label: **VERIFIED** (read in source / executed / fetched live),
**PARTIAL** (code-read, runtime not exercised), **UNVERIFIED** (not checked), **DEFECTIVE** (contradicts its own contract/docs).

## Files

| File | Contents |
|---|---|
| [01-product-and-architecture.md](01-product-and-architecture.md) | What CiteLatch actually does, as-built architecture, maturity |
| [02-technical-findings.md](02-technical-findings.md) | Backend + security + infra findings (P0–P3) with evidence |
| [03-research-and-publication.md](03-research-and-publication.md) | Paper-vs-artifact cross-check, novelty, experiment inventory, venues |
| [04-roadmap-and-execution-sequence.md](04-roadmap-and-execution-sequence.md) | Prioritized roadmap + exact execution order with verification criteria |
| [05-frontend-product-audit.md](05-frontend-product-audit.md) | Frontend/UX audit — COMPLETE (landing benchmarks DEFECTIVE: cite missing artifacts) |
| [06-p0-2-version-freeze-review.md](06-p0-2-version-freeze-review.md) | Independent P0-2 version/evidence freeze review, `v1.30`–`v1.39` mapping, and corrected checklist |
| [07-q7-human-eval-protocol.md](07-q7-human-eval-protocol.md) | Pre-registered Q7 paired blinded human-evaluation protocol (`q7.v1` JSONL tooling, 0 labels collected) |

## Repository coverage (951 tracked files)

| Area | Inspected | Excluded / limits |
|---|---|---|
| `apps/api/app/**` (~120 py files) | Full reads of entry, API, RAG graph/retrieval/verification/generation, providers, persistence, security, MCP | `core/system/{hardware,memory}`, `observability/*`, text stemming/stopwords skimmed only |
| `apps/api/tests/**` (68 files) | Structure, conftest, mock density; `test_router.py` executed (21 passed) | Full suite NOT run; test bodies beyond conftest not fully read |
| `apps/api/{pyproject,Dockerfile,config}` + `docker-compose.yml` | Full | No live boot of stack |
| `apps/web/src/**` | Full source audit (file 05): pages, services, hooks, landing data, e2e, configs, CSS tokens | No live browser/Lighthouse/test run; test bodies counted not run |
| `experiments/{scripts,results,data}` | All scripts inventoried; key summaries/manifests read + spot-recomputed (E2/E4/E6/RAGTruth, hashes) | Every JSONL/draw array not fully read; raw data local-only (gitignored) |
| `docs/research-paper/**` | `main.tex` full read; all 4 venue drafts inventoried | Venue PDFs not text-diffed against `.tex` sources |
| `docs/{final-audit,architecture,security,deployment,archive}` | Key docs read as claims; archive inventoried, not line-audited | ~120 archive files inventoried only |
| `.github/workflows`, `scripts/**`, `.env.example`, lockfiles | Full workflow/setup reads; secret values never printed | Heavy dep audit / exploit PoCs not run |
| Live external | ACL Anthology (2 riskiest cites), IEEE Access APC page, JOSS about page — fetched 2026-12-25 | Web search unavailable (402); ScienceDirect/PeerJ pages unreachable |

## Verdicts (separate axes, as requested)

| Axis | Verdict | One-line reason |
|---|---|---|
| **Product readiness** | **NOT PRODUCTION-READY — local demo-ready** | Main pipeline is genuinely fail-closed and runnable locally, but Docker path is broken-by-default (F-01/F-02), internal ingest lies (F-03), HEAD CI is red, and no live-integration test exists against real Mongo/Qdrant/ONNX |
| **Research validity** | **PARTIAL — honest pilot, no causal claim survives** | Every core number matches its artifact (verified), stats code is real, nulls retained — but n=27, fixed order, same-weight self-verification, zero human labels |
| **Publication readiness** | **NOT READY** | One DEFECTIVE mislabel (`main.tex:235`), venue drafts frozen at config 1.36 vs HEAD 1.39, Q1 venue undecided, Q7 human eval = 0 labels, JOSS 6-month rule unmet, no Zenodo/raw-data package |
| **Repository hygiene** | **GOOD** | `.env`/data/venv untracked, lockfiles committed, 30 MB `.git`, MIT license — better than most student repos; debt is docs/config drift, not chaos |

## Status update (2026-12-26 @ `62b6e9e` + live 4-provider smoke + gitleaks fix)

- **CI & Security:** `62b6e9e` CI run `51916182989` **11/11 `completed/success`**; Security run `51916182981` passed NPM Audit, Python Dependency Audit, and Bandit, and failed **only** Secret Scan on 2 gitleaks false positives for public Hugging Face git commit SHAs added in `3d31ffd:.env.example:218-219` (fixed via commit-scoped `.gitleaksignore` entries; prior `ae53f92` runs `51914881732` / `51914881701` and `75f4fd6` runs `51913857297` / `51913857257` were all green). Local full suite verified 2026-12-26: **1,206 passed** (`84.51%` coverage, floor `78%`; live Metal test passed outside sandbox; live embedded Qdrant passed), **134/134** Vitest tests, **0** mypy issues (133 files), **242** Ruff-formatted files, **0** broken active markdown links.
- **Live 4-provider smoke test (2026-12-26, disposable KB `office.txt`, `q1` supported / `q2` unanswerable, cleaned up after: `124` trace events, `5` claims, `12` evidence rows, `10` analyses, KB HTTP `204`, `1` user deleted):**
  - **Gemini** (`gemini-3.5-flash-lite`, `POST /models/gemini/check` HTTP 200 `accessible`): `q1` `completed` 5.53 s (`6b2f6f1d9dd137b7d8eaa311`, 1 ev `VERIFIED`, 1 claim `SUPPORTED`); `q2` `abstained` 12.54 s (`6b2f6f239dd137b7d8eaa31f`, 2 ev `VERIFIED`, 0 claims).
  - **Llama App (`llama_cpp`)**: default `ggml-org/SmolLM3-3B-GGUF:Q4_K_M` `q1` `abstained` 12.63 s (`6b2f6f939dd137b7d8eaa335`, `answer_withheld` echoed `--- Segment 1 [Source: office.txt, Page 1] ---`, caught and withheld by degenerate-output gate; `q2` `abstained` 6.15 s `6b2f6fa09dd137b7d8eaa342`); `LiquidAI/LFM2.5-2.6B-GGUF:Q4_K_M` `q1` `completed` 24.34 s (`6b2f707e9dd137b7d8eaa350`, 1 ev `VERIFIED`, 1 claim `SUPPORTED`), `q2` `abstained` 22.35 s (`6b2f70969dd137b7d8eaa35e`, 2 ev `VERIFIED`, 0 claims).
  - **Ollama** (`granite4.2:3b`): `q1` `completed` 13.26 s (`6b2f70ee9dd137b7d8eaa374`, 1 ev `VERIFIED`, 2 claims `SUPPORTED`); `q2` `abstained` 2.12 s (`6b2f70fb9dd137b7d8eaa383`, 1 ev `VERIFIED`, 0 claims).
  - **MLX** (`mlx-community/Llama-3.2-3B-Instruct-4bit`): `q1` `completed` 7.29 s (`6b2f71219dd137b7d8eaa391`, 1 ev `VERIFIED`, 1 claim `SUPPORTED`); `q2` `abstained` 3.12 s (`6b2f71299dd137b7d8eaa39f`, 1 ev `VERIFIED`, 0 claims) — confirms live `mlx_lm.server` accepts `llama_cpp.py` payload fields without error.
  - Note: `AnalysisResponse` (`apps/api/app/api/v1/schemas/analysis.py:173-213`) nests `reliability.{score,status}` and `diagnosis.{type,failures}` rather than flat `verdict_status`/`diagnosis_type` keys (verified not an API defect).
- **Resolved since `68d3413`:** `P0-1` (`f4baf46`), `P0-4` (`cf8aa61`, `8900854`, `e04feae`), `P0-6` (`f6e3aca`, `b7044c7`), Docker `F-01`/`F-02` (`3c01733`, `f880092`), `I-03` locked `uv.lock` CI (`4de1553`), P2 hardening (`9fe0a66`), `F-12`/`F-14`/`F-20` + Q7 guards (`6c4a2fa`), frontend `F-13`/`F14`/`F15`/`F18`/`F19`/`F5` (`30770e8`), `F-18`/`F-19`/`F17`/`P1-6` (`14feb35`), `Q1` ratification + `main.tex` clarity & rebuild (`75f4fd6`), `F-21` + `F-07`/`F-08` docs (`ae53f92`), `.env.example` rewrite + `setup.sh` alignment (`3d31ffd`), and doc/config cleanup (`62b6e9e`).
- **Note on `MANIFEST.json` `citation_cff_version: "1.0.0"`:** Historically accurate at snapshot commit `9fbcb8f` (verified via `git show 9fbcb8f:CITATION.cff`); `CITATION.cff` was later synced to `"0.1.0"` in `c2fe987`. `MANIFEST.json` was intentionally left immutable so `SHA256SUMS` (25/25 `OK`) remains intact.
- **Still open / gated:** `P0-5` Zenodo DOI + TimeQA hash churn (`24 OK / 5 MISMATCH / 6 MISSING`), `P1-2` counterbalanced rerun (`verifier ≠ generator`), `P1-1` `Q7` human evaluation (`0` labels, pending KMIT ethics `D-032+`), `I-01`/`I-02` prod web image & image digests, and rebuilding the chosen official venue template PDFs (`Q1` ratified 2026-12-26: **TMLR** Paper B primary / **JORS** Paper A fallback; **JOSS is NOT Scopus**). `P1-6` (`test_live_stores_integration.py`) wired into CI `e2e` job alongside `mongo:7`.

## Headline findings (detail in files 02–03)

1. **DEFECTIVE paper paragraph:** Discussion presents v1.33 baseline numbers as "through 1.36" (`main.tex:235`). True v1.36 differs materially. Must fix before any upload. → `03-research-and-publication.md` row 12.
2. **No algorithmic novelty — and the paper wisely claims none.** Defensible contribution is a measurement/reproducibility artifact. TrustRAG (EMNLP 2026, **VERIFIED real**) and GRAB-RAG (AACL 2026, **VERIFIED real**) already occupy adjacent territory. → file 03 §3.
3. **Verifier costs −28pp delivery** (ASQA 83/120 vs B2 117/120; WikiContradict 22/30 vs 30/30). Retries burned exclusively on never-delivered questions. This *is* the finding; reframing, not more engineering, is the publication path.
4. **Config drift everywhere:** HEAD = 1.39 (`models.yaml:35`); README badge 1.36 (`README.md:7`); README "retry up to twice" (`README.md:51`) vs shipped default 1 (`models.yaml:273`); paper/venues frozen at 1.36/`490021a`; final-audit verification was on `507c114`, three behaviour commits behind HEAD.
5. **HEAD CI is red:** run `51575505329` @ `68d3413` = failure (macOS leg cancelled; 8 jobs incl. tests passed). Security workflow green. The "CI 11/11" claim in `docs/final-audit/` predates HEAD. **VERIFIED** via GitHub run records.
6. **Auth/CSRF/upload security is genuinely strong** (bcrypt-12, HS256+iss/aud/jti+denylist, double-submit CSRF, zip-bomb/XXE caps). Weakest links: in-memory rate limiting, staging credentialed-CORS regex, Docker secrets-by-convention. → file 02.
7. **Landing benchmarks DEFECTIVE (frontend audit, file 05 F1/F2):** headline figures + SimulationSandbox scenarios cite run artifacts (`trustrag_baseline_…1.29…json`, MLX 1.28) **absent from the repo**, contradicting the page's own "every figure comes from one measured run" caption and current v1.39 numbers. Restore artifacts or pull/replace numbers before any public release. Contracts, SSE, XSS posture, contrast tokens otherwise **VERIFIED**.
