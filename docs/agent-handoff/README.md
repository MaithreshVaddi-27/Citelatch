# TrustRAG handoff

Start with the latest entries in the [execution log](execution-log.md) and [decision log](decision-log.md). The original P00–P11 sequence records the December 13 plan. P01–P05 already ran with changes. Replaying the prompts in order would duplicate work.

| Question | Evidence |
|---|---|
| What changed after the initial review? | [Independent review](codex-initial-review.md), [correctness checks](r03-correctness-security-report.md) and [release audit](r07-release-manifest.md) |
| Which results can I reproduce? | [Experiment matrix](r04-experiment-matrix.md), [offline analysis](r05-experiment-report.md) and [application baseline](../evaluation/methodology.md) |
| What happened on a live stack? | [Local smoke test](r06-live-stack-report.md) and [later provider checks](../engineering/backend-model-readiness-2026-12-18.md) |
| What remains open? | [Roadmap](../roadmap.md) and [dated decisions](decision-log.md). Venue choice, human evaluation and formal collection require owner decisions. |

The branch contains the [approved sample plan](p04-e2-input-freeze.md), validation code, manifests and summaries. The original ASQA and WikiContradict records include served source passages and remain local, as do incomplete fragments and the recovery manifests containing workstation paths. Replaying those pilots or reconstructing the exclusion list from scratch requires the original local evidence. Regenerating inputs from the approved indices requires the pinned source datasets.

## Original audit context

The sections below describe the December 13 audit at `ec7311a`. Treat test counts, model choices and proposed journal targets as historical. As-run score direction matters. A low AUROC alone cannot establish that a proxy fails generally.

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
| Original execution sequence | `codex-context.md` → `implementation-roadmap.md` → `codex-prompts/P00-*.md` in order |
| What was verified vs stale | `previous-audit-verification.md` |
| Full system trace | `complete-technical-audit.md` (detail: `../research-readiness/deep-technical-audit.md`) |
| Novelty / literature | `research-novelty-and-publication-audit.md` (detail: `../research-readiness/research-novelty-assessment.md`) |
| Eval numbers | `evaluation-system-audit.md` (detail: `../research-readiness/EVAL_REPORT_PER_DATASET_2026-12-12.md`) |
| Journal choice | `journal-target-assessment.md` — primary: *Knowledge-Based Systems* |
| Owner decisions needed | `open-questions-and-decisions.md` (Q1–Q8) |

## Document map

`repository-baseline.md` · `previous-audit-verification.md` · `complete-technical-audit.md` · `research-novelty-and-publication-audit.md` · `evaluation-system-audit.md` · `repository-cleanup-manifest.md` · `architecture-and-improvement-plan.md` · `benchmark-and-experiment-design.md` · `implementation-roadmap.md` · `journal-target-assessment.md` · `open-questions-and-decisions.md` · `codex-context.md` · `codex-prompt-index.md` · `risk-register.md` · `acceptance-criteria.md` · `execution-log.md` · `decision-log.md` · `codex-prompts/P00–P11`

Research evidence stays in `docs/research-readiness/` (linked, not duplicated). Fresh 2026-12-13 addendum: `../research-readiness/REAUDIT-ADDENDUM-2026-12-13.md`.

## Original handoff constraints

1. Read `docs/architecture/specifications.md` (source of truth) + `../research-readiness/EVAL_REPORT_PER_DATASET_2026-12-12.md` before coding.
2. No model IDs in code (only `apps/api/config/models.yaml`); no secrets except repo-root `.env`.
3. Never overwrite/delete experiment artifacts or rejected legs. No destructive cleanup without the P01 manifest approval.
4. No fabricated benchmarks/citations. As-run polarity is primary; negated AUROCs are exploratory only.
5. Stop conditions in each P-prompt are binding.
