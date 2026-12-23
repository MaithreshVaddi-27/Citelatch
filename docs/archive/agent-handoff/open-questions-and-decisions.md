# Open questions & decisions — owner action required

> **Codex · R02 · 2026-12-16.** The dated updates and [decision log](decision-log.md) supersede the original options. Q2 stays local, Q3 pilot complete with failed coverage, Q4 cite-only, Q5 closed. Q7 requires a new paired protocol before recruitment. Q1 is open. See the [owner gates](codex-initial-review.md#a8--owner-decisions).

> Only material questions. Everything else was resolved by inspection. **P04 cannot start correctly until Q2–Q4 are answered.** Record answers in `decision-log.md`.

| ID | Question | Options | Recommendation | Blocks |
|---|---|---|---|---|
| Q1 | Venue ambition: journal-primary (KBS) with workshop-first step, or workshop-only? | A) KBS primary, workshop as stepping stone · B) Workshop/demo only · C) Main conference (months) | **A** — matches evidence trajectory; workshop de-risks | P11 framing |
| Q2 | Compute for formal E2/E3: cloud generator/scorer budget approved? (Official ALCE TRUE T5-XXL needs ≥24GB GPU; local 8GB scoped pilots already designed.) | A) Approve cloud (state $ cap) · B) Local-scoped only, official P/R = future work · C) 16GB+ hardware | **B for submission-v1 + A only if Q1=C** — scoped E2 with labelled proxies is publishable as pilot; do not silently substitute surrogates as "official" | P04 design |
| Q3 | Incomplete `e2scoped/` fragments (5/5/21 lines): rerun to n=120/arm or discard with record? | A) Rerun complete (P04) · B) Archive fragments + discard decision · C) Leave untracked | **A if Q2=B-scoped retained, else B.** Never score fragments. | P04 |
| Q4 | Claim B4 Self-RAG / B5 CRAG empirically, or cite-only? | A) Run fairly (expensive, needs trained Self-RAG + CRAG-2026) · B) Cite-only, compare B1/B2/B3/T-Full | **B** — running them badly weakens credibility (prior audit consensus) | P04 scope |
| Q5 | JWT localStorage → httpOnly cookie session migration? | — | **RESOLVED: already implemented** (httpOnly `trustrag_access` + CSRF cookie, memory JWT; verified live 2026-12-13 incl. deep-link race fix). No owner action. | — |
| Q6 | Superseded Dec-8 PDF (untracked, 1MB): commit to archive, keep local-only, or delete? | A) Move to `docs/research/archive/` + commit · B) Keep local untracked · C) Delete local (withdrawn) | **B approved** under D-011. No matching reachable blob. Preserve in place. | P01 |
| Q7 | Human annotators for E5 (n≥200, κ≥0.75): who/when? Longest lead time. | A) Recruit now (2 annotators + adjudicator) · B) Defer → journal NO-GO until done | Hold recruitment pending Q7 and protocol approval | P10 GO |
| Q8 | Push 38-ahead branch + open PR to `main`? (Protection ON; CI must be green.) | A) Push + PR after P00/P01 · B) Keep local until P10 | Push completed under D-031. No feature PR found. Main unprotected at P00. Separate owner decision required. | P00/P01 hygiene |

## Decisions already taken (do not relitigate without new evidence)

Local-first default (MLX/llama.cpp/Ollama; Gemini/Tavily opt-in) · Cloud declined for scoped eval (owner 2026-12-13) · Detector chain stopped (`73a23d1`) · As-run polarity primary, negations exploratory · God-file deferral · Branch protection ON.

## P00 update · 2026-12-13

[Independent review](codex-initial-review.md) and D-007–D-010 supersede conflicting recommendations above. No owner approval inferred.

- **Now** — Will you accept the recorded dirty tree for development only and approve P01 documentation corrections, including the EVAL overview and §9 and `experiments/README.md`, with Q6 kept local and untouched? The exact PDF was not found in reachable Git history. Approval would leave the clean release gate in force.
- **Before runs** — Q2 stays local-only unless explicitly changed. Resolve Q3 fresh isolated pilot vs retirement with preservation, Q4 comparator scope, distinct-verifier feasibility and which phases may restart. No fragment scoring, cloud use or automatic sequencer restart.
- **Later** — Q5 migration is closed. Review the local test changes separately. Q7 needs a paired annotation protocol before collection. Q1 is conditional on evidence and venue rules. Q8 requires separate authorization.

**P01 update (2026-12-13).** The owner approved the immediate question above (D-011). Q6 is resolved as keep local. P02 and later stages remain outside this approval.

**P04 preparation update (2026-12-13).** D-013 resolves Q3-A and Q4-B. Q2 remains local-only. The [offline preparation and proposed protocol](p04-e2-preparation.md) show that the current MLX path uses the generator for verification. The outstanding decision is whether to authorize E2-only live checks and a same-model feasibility pilot under D-014, conditional on passing those checks, or require independent verifier routing first. Other phases remain paused.

**P04 runtime update (2026-12-13).** D-015 authorizes D-014 on this local pilot only. The four non-study runtime checks passed. The formal different-model leg and all other phase decisions remain separate.

**2026-12-14 · D-018.** The [recovery check](p04-e2-diagnostics.md) found the last allowed visit restores the preceding verdict without another generation. Should the cap continue to count visits, or should it limit additional generation rounds? Recommend additional rounds for the proposed retry study, tested offline first. The independent verifier and formal P04 sample remain outstanding.

**2026-12-14 · D-018 resolved by D-019.** The owner approved additional generation rounds. The offline graph check passed at caps zero, one and two. The earlier pilot remains a v1.30 observation. Formal P04 evidence and a single-factor P05 design remain outstanding.

**2026-12-14 · D-020 and D-021.** The [standalone local pilot](p05-recovery-results.md) is complete. Only the retry cap varied. No delivery decision changed. The next material decision concerns a distinct local verifier and a qualifying formal P04 sample. Verify routing before approving collection. Q2 remains local-only. Formal P05 and P06 have not started.

**2026-12-14 · D-022 and D-023.** [Live routing evidence and sampling proposal](p04-routing-readiness.md) confirm separate generation and verification on two synthetic B3 requests. The unchanged seed-42 ASQA draw reuses all 120 pilot items. Decide whether to adopt the proposed exclusion and sample 400 of the remaining 828. This decision changes the study population. Formal collection remains on hold.

**2026-12-14 · D-024 resolves D-023.** The owner approved the 400-question ASQA draw excluding the 120 pilot items and the separate 400-question ELI5 draw. The original candidate file remains unchanged. The approval also covers local engineering fixes and synthetic validation. Formal collection, compute and scoring decisions remain separate.

**2026-12-14 · D-025.** [Local remediation](p04-local-remediation.md) verified routing and exposed remaining citation and claim coverage errors. Keep formal collection on hold. Before collection, decide how to assess the verifier against independent labels, what coverage to require and how to fund the run. The approved sampling plan remains unchanged.

**2026-12-15 · D-026 and D-027.** The [paired WikiContradict pilot](p04-e4-paired-pilot.md) and [verifier diagnostic](p04-verifier-diagnostic.md) are complete. The diagnostic used pre-existing training labels from an unaudited mirror. It does not resolve independent scoring. Before formal E2, agree on independent labels and scoring, minimum shared coverage and allowable delivery loss, and eligible compute under Q2. The approved draws remain uncollected. No automatic phase restart.

**2026-12-15 · D-028.** The [local E2 preparation](p04-e2-input-freeze.md) resolves the prior-exposure correction, per-dataset coverage limits and current compute scope. The owner deferred formal collection. Independent scoring, protected handling of withheld drafts, matched coverage with tied scores and the human evaluation plan remain unresolved. The 800 prepared inputs supply no P05 outcomes.
