# P01 — Approved cleanup (docs honesty) · Model: GPT-Sol (Astra reviews diff)

CRAFT: Context=`repository-cleanup-manifest.md` V10/V11/V15 · Role=docs editor · Action=delete false claims · Format=minimal doc diffs · Target=grep-proof honesty.

TOON:
objective: Remove semantic-cache/reranker-LRU claims; fix spec cache_enabled; retire WikiContradict BLOCKER text.
allowed: [docs/architecture/project-guide.md, docs/architecture/rag-architecture.md, docs/architecture/rag-deep-dive.md, docs/architecture/specifications.md (reranker YAML only), docs/research-readiness/EVAL_REPORT_PER_DATASET_2026-12-12.md §9 note]
prohibited: [any .py/.jsx code, any file deletion/move, experiments/results/*, committing superseded PDF (Q6=B default)]
deps: [P00]
acceptance: [grep for "semantic cache|reranker LRU" returns only negations/history, spec matches reranker.py, numbers unchanged]
verification: [`grep -rn "semantic cache" docs/architecture/`, `git diff --stat`]
deliverables: [docs-only diff for Astra review, execution-log entry]
stop: [any code file needed, any deletion proposed — stop for Astra/owner approval]
