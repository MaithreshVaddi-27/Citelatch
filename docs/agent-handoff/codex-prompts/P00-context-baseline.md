# P00 — Context & baseline freeze · Model: GPT-6.3 Astra

CRAFT: Context=`docs/agent-handoff/{README,repository-baseline,codex-context}.md`+spec · Role=baseline engineer · Action=verify+freeze · Format=log+manifest · Target=clean submission-grade baseline @HEAD.

TOON:
objective: Establish exact HEAD baseline; re-freeze manifests; prove suites green before any change.
context_refs: [docs/agent-handoff/repository-baseline.md, docs/architecture/specifications.md, CONTRIBUTING.md]
scope: git status/doctor/suites; freeze regeneration; execution-log entry. NO code changes.
allowed: [experiments/results/freeze-manifest.json (regenerated), docs/agent-handoff/execution-log.md]
prohibited: [any app code, any artifact deletion, git push without Q8 approval, restarting detector chain]
deps: []
acceptance: [freeze dirty:false @HEAD with qdrant_schema+onnx hashes, backend+frontend suites recorded, untracked e2scoped/superseded preserved]
verification: [`git status --porcelain -b`, `python3 scripts/serve.py doctor`, `cd apps/api && .venv/bin/python -m pytest -q --no-cov`, `cd apps/web && npm test -- --run`, `python3 scripts/checks/apply_ports.py --check`]
deliverables: [regenerated freeze-manifest.json, execution-log P00 block with exit codes]
stop: [suites red, dirty tree unexplained, HEAD moved — stop and report, do not fix forward]
