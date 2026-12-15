# Repository cleanup manifest — 2026-12-13 (proposal only, nothing deleted)

> Rule: no destructive cleanup in audit phase. P01 executes only approved rows. **Never delete research evidence, rejected legs, or user untracked work without explicit approval.**

| PATH | ACTION | PURPOSE / PROBLEM | EVIDENCE | DEPS / RISK | VALIDATION |
|---|---|---|---|---|---|
| `docs/architecture/project-guide.md:93,343`, `rag-architecture.md:376`, `rag-deep-dive.md:614` | MERGE-fix (docs) | Claim JSON semantic cache / reranker LRU that don't exist | Grep this pass; `reranker.py:101` "No result cache" | Low risk; docs only | Grep-proof + link check |
| `docs/architecture/specifications.md` (reranker YAML) | MERGE-fix | `cache_enabled: true` illustrative contradicts code | Spec vs `reranker.py` | Low | Diff review |
| `docs/research-readiness/EVAL_REPORT...§9` + `experiments/README.md` WikiContradict BLOCKER | MERGE-fix | States unlocated; data exists (MIT 506 rows) | TinyFish NeurIPS record + E4-lite artifact | Low | Numbers unchanged |
| `experiments/scripts/` (223 ruff errors) | KEEP + lint decision | Research code outside CI lint scope rots | Fresh ruff run | Medium: fixing 223 errors = churn; prefer scoped fix in P03 | Ruff on touched files only |
| `experiments/results/e2scoped/` (untracked, incomplete) | ARCHIVE-pending-decision | 5/5/21-line fragments; scoring them would fabricate evidence | wc -l this pass | **High if mishandled**: keep untracked until P04 rerun or owner-directed discard (Q3) | Completion manifest or explicit discard record |
| `docs/research-paper/TrustRAG_Research_Paper_2026-12-08_superseded.pdf` (untracked) | KEEP (local) or MOVE to `docs/research/archive/` | Template reference; also in git history | REMAINING_WORK.md | Low; do not commit 1MB binary without approval | Owner decision Q6 |
| `docs/engineering/benchmark-results/*.json` (19 tracked) | KEEP (historical) | Early bench/eval snapshots; superseded by `experiments/results/` but part of record | git ls-files | Low; **do not delete** — archive-note instead | README pointer |
| `docs/research-readiness/` (25) + `docs/research/` (18) | KEEP + index | Overlapping audits/reports; value is provenance, cost is confusion | Inventory this pass | Medium confusion risk; mitigate with handoff index, **no moves in P01** | This pack's links |
| `docs/evaluation/results/` (gitignored JSONs) | KEEP | Local eval outputs intentionally unversioned | .gitignore | Low | Submission package versions selected artifacts (P11) |
| `.github/workflows/ci.yml` compose-smoke `trustrag-dev-key-change-me` | MERGE-fix | Dev key literal in CI (loopback, CI-only) | Grep this pass | Low | CI green |
| God files (`pipeline.py` 1206L etc.) | KEEP (defer) | Cohesive; tests patch globals — split needs shim migration | Prior audits + wc -l | High churn if rushed | P07 gated design only |
| Generated/ignored (`dist/`, caches, `__pycache__`, `.model_cache/`, `experiments/data/`) | KEEP (ignored) | Correctly gitignored; do not commit | doctor + .gitignore | — | `git status` clean aside from 2 untracked above |

## Proposed clean structure (target, P01+ only — no moves without approval)

Keep current top-level (it is already clean: `apps/ config/ scripts/ docs/ experiments/ assets/ load-test/`). Only additions: `docs/agent-handoff/` (this pack) and submission release dir under `docs/research-readiness/releases/<commit>/` in P11. No directory renames proposed — rename churn breaks freeze hashes, paper figures, and test patch targets for zero research gain.

## Explicit non-actions

Do not delete rejected experiment legs, freeze manifests, or superseded PDFs. Do not gitignore `experiments/results/` wholesale (raw evidence is the record). Do not remove `docs/research/archive/`.
