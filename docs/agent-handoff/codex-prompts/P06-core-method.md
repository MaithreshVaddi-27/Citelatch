# P06 — Core RAG methodology improvements (CONDITIONAL) · Model: GPT-6.3 Astra

CRAFT: Context=P04/P05 evidence · Role=RAG scientist · Action=evidence-warranted method change only · Format=code+paired evaluation · Target=justified delta or honest null.

TOON:
objective: IF P04/P05 show signal: tune claim-targeted retrieval / calibrated reliability / verifier-default per evidence. IF null: stop method work, narrow claims, record null as finding.
allowed: [apps/api/app/rag/verification/, retrieval/, generation/ (minimal), models.yaml (version bump + changelog)]
prohibited: [speculative rewrites, new models without E1-style evidence, claiming calibrated probability from heuristic score]
deps: [P05 evidence review with owner]
acceptance: [paired result vs B2 at matched coverage OR written null+claim-narrowing; full suites green]
verification: [`pytest -q --no-cov`, frontend suites if touched, paired scorer rerun]
deliverables: [diff+evidence or null report, execution-log entry]
stop: [no P05 signal and no owner direction to explore — STOP, do not invent method work]
