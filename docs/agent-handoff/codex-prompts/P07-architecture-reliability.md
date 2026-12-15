# P07 — Architecture, reliability & performance · Model: GPT-6.3 Astra

CRAFT: Context=T8/T9 ceilings + E7 cost design · Role=architect · Action=document ceilings, measure cost · Format=docs (+code only if trivial) · Target=no implied horizontal scalability.

TOON:
objective: Document single-worker SSE/BackgroundTasks + ingestion Semaphore(1) ceilings in deployment docs; E7 stage-split latency/token/RSS from P04 runs; SSE restart behaviour explicit.
allowed: [docs/deployment/, docs/architecture/, apps/api/app/services/sse.py + analyses.py (docs/comments/minimal only)]
prohibited: [multi-worker re-architecture, god-file splits without shim-migration plan approved by Astra+owner, queue/DB migrations]
deps: [P02]
acceptance: [deployment docs state constraints verbatim, E7 table from real runs (n, p50/p95, calls/query), suites green]
verification: [`pytest -q --no-cov`, grep deployment docs for constraint statements]
deliverables: [docs diff, E7 artifact/table, execution-log entry]
stop: [needs workers/queue redesign — stop, ADR draft only]
