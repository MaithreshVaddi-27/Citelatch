# P03 — Evaluation infrastructure · Model: GPT-6.3 Astra

CRAFT: Context=`benchmark-and-experiment-design.md` E0 + `evaluation-system-audit.md` · Role=eval engineer · Action=hash/seed/Holm/manifest completeness · Format=harness code+tests · Target=auditable runs.

TOON:
objective: Add prompt SHA + generator-weight hashes + seed to freeze/run manifests; emit Holm artifact files; seeded-random sampling; per-arm completion manifests (expected vs actual n); decide experiments/scripts lint policy.
allowed: [experiments/scripts/, scripts/eval/freeze_manifest.py, apps/api/tests/eval/, experiments/results/*manifest*.json (regenerated)]
prohibited: [hand-editing raw results, deleting rejected legs, cloud spend, changing pre-registered designs without Astra note]
deps: [P00]
acceptance: [sample family produces Holm artifact on disk, manifest shows prompt+weight+seed, interrupted run is detectably incomplete via manifest]
verification: [`cd apps/api && .venv/bin/python -m pytest tests/eval/ -q --no-cov`, `apps/api/.venv/bin/ruff check ../../experiments/scripts/<touched>`]
deliverables: [harness diff + tests, updated freeze manifest, execution-log entry]
stop: [design change needed (n/metric/arm) — stop for owner Q2/Q3/Q4]
