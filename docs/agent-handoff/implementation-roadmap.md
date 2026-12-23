# Implementation roadmap P00–P11 — 2026-12-13

> Dependency-ordered historical roadmap. Executed prompt templates were removed during final cleanup and remain in Git history. **Do not combine stages.** Model: **Astra** = research-critical/architecture/security decisions; **Sol** = narrow low-risk execution under Astra review.

| ID | Priority | Stage | Model | Depends on | Acceptance (short) |
|---|---|---|---|---|---|
| P00 | P0 | Context & baseline freeze | Astra | — | Clean-tree freeze @ HEAD recorded; baseline doc matches `ec7311a`; suites green |
| P01 | P0 | Approved repo cleanup (docs honesty only) | Sol (Astra review) | P00, Q6 | Semantic-cache claims gone; spec/WikiContradict text fixed; no code/artifact deletions |
| P02 | P0 | Critical correctness & security residuals | Astra | P00 | CI dev-key aligned; recovery-bound labelled; regression tests; suites+lint green |
| P03 | P0 | Evaluation infrastructure | Astra | P00 (+P01 docs) | Prompt/weight/seed hashes; Holm artifact; seeded sampling; completion manifests |
| P04 | P1 | Baselines & benchmark runs | Astra | P03, Q2/Q3/Q4 | B1/B2/B3/T-Full (+diff-verifier leg) raw predictions + manifests at stated n; e2scoped resolved |
| P05 | P1 | Ablations & statistics | Astra | P04 | E6 arms single-factor; tamper study; Holm artifacts + effect sizes |
| P06 | P1 | Core RAG methodology improvements | Astra | P05 evidence | Only evidence-warranted changes; nulls reported; no speculative rewrite |
| P07 | P2 | Architecture, reliability & performance | Astra | P02 | Ceilings documented; SSE/restart behaviour explicit; perf numbers from E7 |
| P08 | P2 | Frontend & DX | Sol (Astra owns Q5 design) | P02 (+Q5) | A11y/error residuals closed; cookie session only if approved |
| P09 | P2 | Cross-platform & reproducibility validation | Sol executes, Astra judges | P03 | Win/macOS/Linux + Docker/E2E/k6 actually run or waived with evidence; coverage measured |
| P10 | P0-gate | Final independent audit | Astra | P04+P05+P09 | Claim→evidence map re-scored; go/no-go for journal vs workshop |
| P11 | P1 | Manuscript & artifact package | Astra (Sol drafts tables) | P10 GO | Journal-formatted paper with artifact-traced numbers; release freeze; references verified |

## Task table (ID | Problem | Evidence | Files | Action | Risk | Verification)

Full per-task detail lives in each `codex-prompts/Pxx-*.md` (Objective/Scope/Allowed/Prohibited/Acceptance/Verification). Headline mapping:

- **P00:** stale freeze @48942b0 vs HEAD ec7311a; counts drift. Files: manifests, this pack. Verify: doctor + both suites + `apply_ports --check`.
- **P01:** V10/V11 doc dishonesty. Files: `project-guide.md`, `rag-architecture.md`, `rag-deep-dive.md`, `specifications.md`, EVAL §9. Verify: grep-proof.
- **P02:** T4 recovery labelling; CI key. Files: `recovery.py`, `llm_ledger.py`, `ci.yml`. Verify: targeted tests + full suites.
- **P03:** E0 gaps. Files: `experiments/scripts/_common.py`, `freeze_manifest.py`, `statistics.py` consumers. Verify: manifest contains hashes/seeds; Holm artifact emitted on a sample family.
- **P04:** H1 untested; e2scoped fragments. Files: `experiments/scripts/run_experiment.py`, `e2/e3_scoped_*`. Verify: completion manifest n matches design; raw JSONL preserved.
- **P05:** ablations missing. Files: arm presets, scorers. Verify: single-factor diffs + stats artifacts.
- **P06:** conditional. Files: verification/retrieval per evidence. Verify: E2-style paired result or explicit null report.
- **P07:** T8/T9 ceilings undocumented. Files: deployment docs, `sse.py`, `analyses.py` (docs-first). Verify: docs state single-worker constraint.
- **P08:** frontend residuals. Files: `apps/web/src/**`. Verify: vitest+lint+build.
- **P09:** UNRESOLVED live checks. Files: CI, `serve.*`. Verify: actual run logs (not CI-badge assumptions).
- **P10:** gate. Files: all. Verify: fresh suites + claim map.
- **P11:** manuscript. Files: `docs/research-paper/main.tex`. Verify: every number traced to artifact; refs verified.

## Sequencing notes

P01 ∥ P02 after P00 (disjoint files). P03 blocks P04/P05. E5 human recruitment (HUMAN) starts at first P04 outputs — owner action, not Codex. P06 is **conditional**: if P04/P05 are null, P06 = "report null + narrow claims" (Astra), not new method work. P10 is a hard gate: P11 must not start on a NO-GO.
