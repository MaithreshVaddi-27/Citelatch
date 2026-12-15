# P04 — Baselines & benchmark implementation · Model: GPT-6.3 Astra

CRAFT: Context=E1/E2/E3/E4 designs + backlog Q2/Q3/Q4 · Role=RAG scientist · Action=identical-budget runs · Format=raw predictions+manifests · Target=H1 testable.

TOON:
objective: Run B1/B2/B3/T-Full identical-budget (same generator/chunker/index/temp0) incl. different-model verifier leg; resolve e2scoped (rerun complete per Q3 or discard with record); E4-live WikiContradict generation scoped-first.
context_refs: [../research-readiness/benchmark-and-experiment-design.md, ../research-readiness/EVAL_REPORT_PER_DATASET_2026-12-12.md, docs/agent-handoff/open-questions-and-decisions.md]
allowed: [experiments/scripts/e2_scoped_*.py, e3_scoped_*.py, e4_wikicontradict_live.py, run_experiment.py, experiments/results/<new-arm-dirs>/]
prohibited: [scoring fragments as results, proxy-as-official-ALCE, B4/B5 unless Q4=A, overwriting prior artifacts]
deps: [P03, Q2, Q3, Q4]
acceptance: [completion manifest n==design n per arm, raw JSONL+manifests preserved, completed% reported, eject-rejected legs kept]
verification: [`wc -l experiments/results/<arm>/*.jsonl` vs manifest, scorer rerun reproduces aggregates]
deliverables: [raw predictions, arm manifests, EVAL addendum draft, execution-log entry]
stop: [compute approval missing (Q2), server unavailable >1 retry loop, n shortfall unexplained — stop and report partial as partial]
resource: LOCAL-M2 scoped | CLOUD formal (per Q2) — state which in log
