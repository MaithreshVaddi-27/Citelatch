# Risk register — 2026-12-13

| ID | Risk | L×I | Mitigation (stage) |
|---|---|---|---|
| R1 | Submitting superiority claim without E2/E5 evidence → desk reject / retraction risk | M×Critical | Claim narrowing (done in paper); P04/P05/P10 gate; Q1/Q2 decisions |
| R2 | Ge-2026 overlap read as duplication (same name + temporal/conflict moves) | H×High | Mechanism title + §2 differentiation; engage metadata-governance explicitly (P11) |
| R3 | Scoring incomplete e2scoped fragments as results | M×High | P04 completion manifests; Q3 decision; fragments quarantined untracked |
| R4 | 8GB host: concurrent servers OOM / multi-hour sweeps stall | H×Medium | One server at a time; scoped n; cloud decision Q2; E7 cost reporting |
| R5 | Same-model verifier circularity invalidates H1 | H×High | Different-model leg in P04; wording narrowed until then |
| R6 | Mirror/licence debt (TimeQA/FEVER/HotpotQA/RAGBench/RGB) taints redistribution | M×Medium | P03 provenance audits; exclude unverified mirrors from release |
| R7 | Freeze staleness: submission claims dirty-tree=false falsely | M×Medium | P00/P11 re-freeze at exact commit; CI `--check` gates |
| R8 | God-file split churn breaks patch-target tests, burns context | M×Medium | Defer (P07 gated); no opportunistic splits |
| R9 | Semantic-cache doc claims repeated externally | M×Medium | P01 grep-proof fix before any external/paper claim |
| R10 | Branch protection `enforce_admins=false` bypass merges red CI unnoticed | L×Medium | Owner discipline by design; P10 checks `gh` merge history |
| R11 | Human eval never recruited → permanent NO-GO | M×High | Q7 recruit immediately in parallel; kit ready |
| R12 | `experiments/scripts` lint rot hides broken scorers | M×Low | P03 lint policy (CI scope or fix-on-touch) |
