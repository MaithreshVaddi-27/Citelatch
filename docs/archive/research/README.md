# TrustRAG research records

For the current evidence limits, read the [experiment matrix](../agent-handoff/r04-experiment-matrix.md), [offline interval analysis](../agent-handoff/r05-experiment-report.md) and [decision log](../agent-handoff/decision-log.md). The [application checks](../../engineering/backend-model-readiness-2026-12-18.md) describe engineering behavior across revisions. They cannot establish a comparative research result.

The [experiments directory](../../../experiments/README.md) holds scripts, manifests and selected outputs. Raw datasets and some pilot records require separate access. Preserve rejected legs alongside accepted summaries.

| Directory | Contents |
|---|---|
| [`audit/`](audit/) | Independent audits and session/verification records |
| [`evaluation/`](evaluation/) | Experiment results summary and cross-dataset comparison |
| [`planning/`](planning/) | Roadmap, remediation plan, research-gap plan, remaining gaps |
| [`publication/`](publication/) | Peer-reviewed publication readiness checklist (Gate 1–6) |
| [`reports/`](reports/) | Phase 1–3 inspection reports (environment, models, manual, quality/security, frontend) |
| [`archive/`](archive/) | Superseded snapshots kept for history — do not cite as current state |

## Earlier reviews and plans

1. [`audit/final-research-audit.md`](audit/final-research-audit.md) — independent verdicts at the time of the audit
   (Engineering PARTIAL · Contribution NOT VERIFIED · Experiments PARTIAL · Reproducibility PARTIAL · Publication FAIL-as-submission).
2. [`evaluation/experiment-results-summary.md`](evaluation/experiment-results-summary.md) — recalculated results per experiment.
3. [`evaluation/evaluation-comparison.md`](evaluation/evaluation-comparison.md) — cross-dataset comparison table.
4. [`publication/research-publication-checklist.md`](publication/research-publication-checklist.md) — Gate 1–6 checklist, evidence-ticked.
5. [`planning/remaining-publication-gaps.md`](planning/remaining-publication-gaps.md) — ordered remaining work (P0–P5).
6. [`planning/implementation-roadmap.md`](planning/implementation-roadmap.md) — engineering items I-01–I-15 (note: header overclaims; see audit).

## Conventions

- Filenames: `kebab-case.md` (repo convention for docs). One concern per directory.
- Raw data and machine-generated results are **not** stored here — see `experiments/data/` (gitignored)
  and `experiments/results/` (committed raw JSON/CSV).
- Superseded documents move to `archive/` rather than being deleted; cite the audit for current state.
