# P02 — Critical correctness & security residuals · Model: GPT-6.3 Astra

CRAFT: Context=`complete-technical-audit.md` T4 + V6 · Role=security/correctness engineer · Action=narrow fixes+tests · Format=code+regression tests · Target=labelled bounds, no silent paths.

TOON:
objective: Align CI dev-key handling; label which recovery bound fired (estimate vs ledger cap); add missing regression tests for fail-closed paths if absent.
allowed: [apps/api/app/rag/agent/graph/nodes/recovery.py, apps/api/app/llm/llm_ledger.py, apps/api/tests/, .github/workflows/ci.yml (key handling only)]
prohibited: [auth redesign (Q5), god-file splits, new dependencies, weakening any fail-closed behaviour]
deps: [P00]
acceptance: [trace/log distinguishes estimate-vs-ledger bound, CI has no prod-applicable dev key, new tests fail-before/pass-after or pin existing behaviour]
verification: [`cd apps/api && .venv/bin/python -m pytest -q --no-cov`, `apps/api/.venv/bin/ruff check app tests`, `bash scripts/checks/typecheck_ratchet.sh`]
deliverables: [minimal diff + tests, execution-log entry]
stop: [fix requires auth/session redesign or schema migration — stop, write design note for owner]
