# Acceptance criteria (program-level gates)

## Every stage (must all hold)

- [ ] Backend `pytest -q --no-cov` green; frontend `npm test -- --run` + `npm run lint` green (or stage-specific subset + full suite at stage end, recorded in `execution-log.md`)
- [ ] `ruff check` on touched files; `typecheck_ratchet.sh` PASS; `apply_ports.py --check` PASS
- [ ] No model IDs/secrets added outside SSOTs; no raw experiment artifact hand-edited/deleted
- [ ] Diff scoped to prompt's allowed files; prohibited files untouched (`git diff --stat` recorded)

## Research gates (journal GO requires all)

- [ ] **G2:** mirrors diffed/replaced or excluded with rationale; licences verified; WikiContradict sourced (done: MIT) and run live (E4)
- [ ] **G3:** B1/B2/B3/T-Full identical-budget raw predictions + manifests at pre-registered n; different-model verifier leg; B4/B5 only if Q4=A
- [ ] **G4:** blind dual annotation n≥200, κ≥0.75/dimension, adjudication log (HUMAN — Q7)
- [ ] **G5:** Holm artifacts on disk; effect sizes + CIs; E6 ablations incl. tamper + recovery sweep; official ALCE P/R **or** explicitly-labelled scoped proxies with limitations
- [ ] **G6:** submission-commit freeze `dirty:false` (code+data+prompt/weight hashes+seeds); versioned release dir; every paper number traced to artifact

## Stage gates

P10 GO/NO-GO is binding for P11. P06 proceeds only on P05 evidence (null → report null, narrow claims). P08 cookie-session only if Q5=A with design doc first.
