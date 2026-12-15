# TrustRAG — Agent Handoff (2026-12-13 re-audit)

> Branch `feature/trustrag-refined` @ `ec7311a` · Auditor: Muse Ember 1.1 (OpenCode) · Implementer: Codex GPT-6.3 Astra + GPT-Sol
> **2026-12-15 update.** This audit describes the original baseline. Read the [decision log](decision-log.md) and [execution log](execution-log.md) for subsequent work. Local P04 preparation is complete. Formal collection remains deferred.

The public branch contains the [approved sample plan](p04-e2-input-freeze.md), validation code, manifests and summaries. The original ASQA and WikiContradict records include served source passages and remain local, as do incomplete fragments and the recovery manifests containing workstation paths. Replaying those pilots or reconstructing the exclusion list from scratch requires the original local evidence. Regenerating inputs from the approved indices requires the pinned source datasets.

## Executive verdict

**Engineering: healthy and test-green. Research: NOT submittable as a superiority claim today.**

- Backend 1031 passed, frontend 113 passed, lint/mypy/ports green (fresh run 2026-12-13, see baseline).
- The 8-stage pipeline (route → hybrid retrieve → generate → decompose → NLI-verify → SHA-256/temporal audit → bounded recovery → answer/abstain) is real and unit-verified.
- **H1/H2/H3 (verification/temporal/recovery improve factuality) remain untested hypotheses.** No identical-budget B1–B5/T-Full pipeline result exists. Strongest evidenced result is the **measurement finding**: relevance proxies are inverted/degenerate as support detectors (RAGTruth as-run AUROC 0.294, RAGBench 0.307, HaluEval EMB 0.378 < chance).
- Name collision is material: Ge et al. EMNLP 2026 *TrustRAG* (metadata-governed RAG) is the primary differentiation target. Temporal/provenance headline novelty is **not defensible** against it.
- E2-scoped generation on disk is **incomplete** (B1 5 / B2 5 / B3 21 records, untracked) — not usable as evidence until rerun to completion.

## How to use this pack

| Need | Read |
|---|---|
| Start implementing | `codex-context.md` → `implementation-roadmap.md` → `codex-prompts/P00-*.md` in order |
| What was verified vs stale | `previous-audit-verification.md` |
| Full system trace | `complete-technical-audit.md` (detail: `../research-readiness/deep-technical-audit.md`) |
| Novelty / literature | `research-novelty-and-publication-audit.md` (detail: `../research-readiness/research-novelty-assessment.md`) |
| Eval numbers | `evaluation-system-audit.md` (detail: `../research-readiness/EVAL_REPORT_PER_DATASET_2026-12-12.md`) |
| Journal choice | `journal-target-assessment.md` — primary: *Knowledge-Based Systems* |
| Owner decisions needed | `open-questions-and-decisions.md` (Q1–Q8) |

## Document map

`repository-baseline.md` · `previous-audit-verification.md` · `complete-technical-audit.md` · `research-novelty-and-publication-audit.md` · `evaluation-system-audit.md` · `repository-cleanup-manifest.md` · `architecture-and-improvement-plan.md` · `benchmark-and-experiment-design.md` · `implementation-roadmap.md` · `journal-target-assessment.md` · `open-questions-and-decisions.md` · `codex-context.md` · `codex-prompt-index.md` · `risk-register.md` · `acceptance-criteria.md` · `execution-log.md` · `decision-log.md` · `codex-prompts/P00–P11`

Research evidence stays in `docs/research-readiness/` (linked, not duplicated). Fresh 2026-12-13 addendum: `../research-readiness/REAUDIT-ADDENDUM-2026-12-13.md`.

## Hard rules for the next agent

1. Read `docs/architecture/specifications.md` (source of truth) + `../research-readiness/EVAL_REPORT_PER_DATASET_2026-12-12.md` before coding.
2. No model IDs in code (only `apps/api/config/models.yaml`); no secrets except repo-root `.env`.
3. Never overwrite/delete experiment artifacts or rejected legs. No destructive cleanup without the P01 manifest approval.
4. No fabricated benchmarks/citations. As-run polarity is primary; negated AUROCs are exploratory only.
5. Stop conditions in each P-prompt are binding.
