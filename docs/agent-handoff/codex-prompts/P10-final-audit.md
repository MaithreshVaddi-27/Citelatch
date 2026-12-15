# P10 — Final independent audit (GATE) · Model: GPT-6.3 Astra

CRAFT: Context=all prior stages + E5 human results · Role=independent auditor · Action=re-score claim→evidence · Format=GO/NO-GO report · Target=honest gate for P11.

TOON:
objective: Fresh full suites + artifact trace of every paper-bound number; re-score Gates 1-6; GO (journal) / GO-WORKSHOP-ONLY / NO-GO verdict with blockers.
allowed: [docs/agent-handoff/ (audit report), docs/research-readiness/ (addendum)]
prohibited: [code changes, new experiments, editing prior artifacts]
deps: [P04, P05, P09, Q7 human eval]
acceptance: [every number traced to artifact path, Holm artifacts present, freeze state recorded, verdict signed in execution-log]
verification: [`pytest -q --no-cov`, `npm test -- --run`, `gh api .../protection`, manifest checks]
deliverables: [final-audit report, GO/NO-GO decision-log entry]
stop: [blocking evidence missing — verdict is NO-GO/WORKSHOP, P11 must not start as journal]
