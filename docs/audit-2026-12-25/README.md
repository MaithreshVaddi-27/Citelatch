# CiteLatch — Full Product & Research Publication Readiness Audit

**Date:** 2026-12-25 · **Branch:** `feature/citelatch-rebrand` · **HEAD:** `68d3413` (config `1.39`)
**Mode:** AUDIT ONLY. No source code modified. This folder is the deliverable.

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

## Headline findings (detail in files 02–03)

1. **DEFECTIVE paper paragraph:** Discussion presents v1.33 baseline numbers as "through 1.36" (`main.tex:235`). True v1.36 differs materially. Must fix before any upload. → `03-research-and-publication.md` row 12.
2. **No algorithmic novelty — and the paper wisely claims none.** Defensible contribution is a measurement/reproducibility artifact. TrustRAG (EMNLP 2026, **VERIFIED real**) and GRAB-RAG (AACL 2026, **VERIFIED real**) already occupy adjacent territory. → file 03 §3.
3. **Verifier costs −28pp delivery** (ASQA 83/120 vs B2 117/120; WikiContradict 22/30 vs 30/30). Retries burned exclusively on never-delivered questions. This *is* the finding; reframing, not more engineering, is the publication path.
4. **Config drift everywhere:** HEAD = 1.39 (`models.yaml:35`); README badge 1.36 (`README.md:7`); README "retry up to twice" (`README.md:51`) vs shipped default 1 (`models.yaml:273`); paper/venues frozen at 1.36/`490021a`; final-audit verification was on `507c114`, three behaviour commits behind HEAD.
5. **HEAD CI is red:** run `51575505329` @ `68d3413` = failure (macOS leg cancelled; 8 jobs incl. tests passed). Security workflow green. The "CI 11/11" claim in `docs/final-audit/` predates HEAD. **VERIFIED** via GitHub run records.
6. **Auth/CSRF/upload security is genuinely strong** (bcrypt-12, HS256+iss/aud/jti+denylist, double-submit CSRF, zip-bomb/XXE caps). Weakest links: in-memory rate limiting, staging credentialed-CORS regex, Docker secrets-by-convention. → file 02.
7. **Landing benchmarks DEFECTIVE (frontend audit, file 05 F1/F2):** headline figures + SimulationSandbox scenarios cite run artifacts (`trustrag_baseline_…1.29…json`, MLX 1.28) **absent from the repo**, contradicting the page's own "every figure comes from one measured run" caption and current v1.39 numbers. Restore artifacts or pull/replace numbers before any public release. Contracts, SSE, XSS posture, contrast tokens otherwise **VERIFIED**.
