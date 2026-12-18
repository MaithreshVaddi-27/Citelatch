# TRUSTRAG Documentation Index

Start with [installation](../README.md#installation), [dashboard metrics](../README.md#read-the-dashboard) or [Gemini access](deployment/onboarding-troubleshooting.md#gemini-access).

For the [agent handoff](agent-handoff/README.md), start with the [decision log](agent-handoff/decision-log.md) and [execution log](agent-handoff/execution-log.md). They supersede dated plans. See the [independent review](agent-handoff/codex-initial-review.md), [paired E4 pilot](agent-handoff/p04-e4-paired-pilot.md) and [E2 input freeze](agent-handoff/p04-e2-input-freeze.md) for the Dec 13–16 evidence. Historical audits remain available for provenance.

## Backend evidence

- [Model checks and known failures](engineering/backend-model-readiness-2026-12-18.md) include [reviewed per-query data](engineering/benchmark-results/backend-2026-12-18.json) for four providers.
- [Evaluation methodology](evaluation/methodology.md) explains the 27-question baseline, document identity checks and metric exclusions.
- [Engineering history](engineering/backend-changelog-and-recommendations.md) records earlier changes. Preserve the snapshots in `engineering/benchmark-results/`. Keep raw local runs in `evaluation/results/`.

---

## Running locally (all platforms)

Follow the [installation guide](../README.md#installation) for macOS, Windows PowerShell or Linux. On an 8 GB machine use one API worker and one inference server. The launcher manages MongoDB, the API and Vite. Start Llama App, llama.cpp or MLX separately.

Use the [launch and shutdown commands](../README.md#3-verify-and-launch) for your shell. See [troubleshooting](deployment/onboarding-troubleshooting.md) for discovery failures and the [R07 release audit](agent-handoff/r07-release-manifest.md) for the limits of the trust verdict.

---

## Documentation structure

```
docs/
├── README.md                          # Master index (this file)
├── roadmap.md                         # Product vision, milestones, phase tracking
├── architecture/
│   ├── specifications.md              # Full product specification (source of truth)
│   ├── project-guide.md               # Code-first walkthrough of the whole product
│   ├── rag-deep-dive.md               # Beginner-to-mentor guide to the RAG subsystem
│   ├── architecture.md                # End-to-end system design, MCP tools, LangGraph loop
│   ├── rag-architecture.md            # RAG pipeline technical reference
│   ├── decision-log.md                # ADRs D-01 onward
│   └── production-config-guide.md     # Every models.yaml key, what it does
├── deployment/
│   ├── deployment-guide.md            # Cloud production runbook
│   ├── deployment-runbook.md          # Rollback drill, health probes, common issues
│   ├── onboarding-troubleshooting.md  # Per-OS setup guide + failure table
│   ├── performance-guide.md           # Free speed/RAM tuning + MLX on Mac
│   └── README.md                      # Env vars, local/Compose setup
├── security/
│   ├── security-controls.md           # Auth, anti-IDOR, SSRF, rate limits, headers
│   └── threat-model.md                # STRIDE threat model and mitigations
├── evaluation/
│   ├── methodology.md                 # Dataset, metrics, ablation plan, run procedure
│   └── results/                       # Live eval-run JSON (gitignored, local only)
├── design/
│   ├── README.md                      # Current design decision record
│   ├── dark-luxury/                   # Canonical design system
│   ├── ui-deep-audit-2026-11-25.md    # Verification of the shipped UI
│   └── ui-deep-plan-2026-11-25.md     # Executed cleanup plan and verification
├── engineering/
│   ├── backend-changelog-and-recommendations.md  # Living engineering log
│   ├── benchmark-results/*.json       # Frozen benchmark / quality / accuracy snapshots
│   ├── evals/                         # Frozen provider evaluation snapshots
│   └── rag-model-comparison.md        # Local model comparison notes
├── research/                          # Audits, evaluation, planning, publication (see research/README.md)
└── research-readiness/                # Restructuring records, audits (incl. INDEPENDENT_AUDIT_2026-12-12.md,
                                     # EVAL_REPORT_PER_DATASET_2026-12-12.md), provider & health reports
```

---

## Core sections

### Product & planning

- [**Specification**](architecture/specifications.md) — product definition, architecture,
  configuration, ingestion → recovery pipeline, API, testing and acceptance
  criteria. Read this first before contributing.
- [**Roadmap**](roadmap.md) — completed phases and prioritized upcoming work.
- [**Performance Guide**](deployment/performance-guide.md) — config-only speed/RAM wins and
  MLX local inference on Apple Silicon.
- [**Onboarding & Troubleshooting**](deployment/onboarding-troubleshooting.md) — per-OS setup,
  failure table and live verification backlog.
- [**Project Guide**](architecture/project-guide.md) — code-first walkthrough for
  someone who did not build the system.
- [**RAG Deep Dive**](architecture/rag-deep-dive.md) — beginner-to-mentor guide to
  ingestion, retrieval, generation, verification and recovery.

### Backend engineering

- [**Backend Changelog & Recommendations**](engineering/backend-changelog-and-recommendations.md)
  — the living engineering log: findings, measured before/after, accepted
  degradations, refinements and open decisions.
- **Benchmark artifacts** (`engineering/benchmark-results/*.json`) — frozen API latency, retrieval
  quality, RAG accuracy, resilience and integration snapshots cited by the log.

### Architecture

- [**System Architecture**](architecture/architecture.md) — LangGraph agent loop,
  MCP tools, hybrid retrieval, claim decomposition → NLI → verdict.
- [**RAG Reference**](architecture/rag-architecture.md) — pipeline flow, state,
  ingestion/retrieval/generation/verification internals and data stores.
- [**Decision Log**](architecture/decision-log.md) — ADRs covering providers,
  storage, ports, embeddings, NLI, reranking, chunking, recovery and security.
- [**Production Config Guide**](architecture/production-config-guide.md) — every
  `models.yaml` key, what it does, and when to change it.

### Security

- [**Security Controls**](security/security-controls.md) — auth, anti-IDOR, SSRF,
  rate limits, headers and upload scanning.
- [**Threat Model**](security/threat-model.md) — assets, STRIDE threats,
  mitigations and residual risks.

### Evaluation

- [**Methodology**](evaluation/methodology.md) — experiment configs, metrics,
  ablation plan, frozen `baseline_v1` dataset and live run procedure.

### Design

- [**Design system**](design/dark-luxury/README.md) — Obsidian / Chrome Silver /
  Laser Crimson foundations, tokens, components, patterns, accessibility, voice,
  verification and pages. The shipped implementation is
  [`apps/web/DESIGN.md`](../apps/web/DESIGN.md).
- [**UI re-deep audit**](design/ui-deep-audit-2026-11-25.md) — verification of
  the shipped UI, top findings and the full evidence register.
- [**UI re-deep plan**](design/ui-deep-plan-2026-11-25.md) — the executed
  cleanup plan, implementation log and final verification.

### Deployment

- [**Production Runbook**](deployment/deployment-guide.md) — deploy order,
  providers, CORS, smoke test and production gotchas.
- [**Deploy Reference**](deployment/README.md) — environment variables, local and
  Compose setup, health checks, re-indexing and pre-production checklist.
- [**Rollback Runbook**](deployment/deployment-runbook.md) — the rollback drill: health
  probes, step-by-step procedure, common issues and drill cadence.

---

## Verification snapshot

Measured on `feature/trustrag-refined`; full numbers and method are in the
[backend living log](engineering/backend-changelog-and-recommendations.md).

- **Backend tests**: 992 passed. Coverage 82.56 % (gate 78 %).
- **Frontend**: 112 Vitest tests across 24 files, ESLint clean, Vite build green.
- **UI**: Lighthouse desktop and mobile 100 / 100 / 100 / 100 on the landing
  page; no console errors, no overflow, no idle animations; reduced motion
  resolves to static states.
- **CI**: Ubuntu jobs plus a Windows/macOS smoke matrix, Playwright E2E and a k6
  load smoke.
- **Integration**: every frontend API call matches a backend route — 0 missing —
  verified by `apps/api/scripts/verify/validate_integration.py`.
- **Resilience**: concurrency, rate limit, provider outage and database outage
  all behave — verified by `apps/api/scripts/verify/validate_resilience.py`.
- **Stack**: Python 3.11–3.12, Node 22+, ONNX-only local model runtime.
