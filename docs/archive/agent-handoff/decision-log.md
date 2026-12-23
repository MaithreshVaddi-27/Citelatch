# Decision log (template)

Format: `D-NNN | YYYY-MM-DD | Question | Decision | Rationale/Evidence | Decided by | Consequences`.

## Pre-existing (recorded, from repo history)

- Docs honesty over feature-matching: delete false cache claims rather than implement caches (implementation-sequence P0-3).
- As-run polarity primary; negated detectors exploratory (EVAL report).
- Local-scoped evaluation replaces cloud plan; official ALCE P/R = future work (owner, 2026-12-13).
- Detector chain stopped; sequencer restart requires explicit direction (`73a23d1`).
- Branch protection ON with `enforce_admins=false` (owner bypass by design).

## 2026-12-13 audit decisions (auditor recommendations — owner ratifies via Q1–Q8)

- D-001 (proposed): Primary journal = *Knowledge-Based Systems*; workshop-first stepping stone. → Q1.
- D-002 (proposed): B4/B5 cite-only unless owner funds fair runs. → Q4.
- D-003 (proposed): E2-scoped fragments never scored; rerun-or-discard via P04. → Q3.

- D-004 | 2026-12-13 | Deep-link auth bounce | `_restoring` initializes true in `authStore.js` | Cold-load race: guards bounced to /login before restore effect ran; verified live (Playwright hard nav /knowledge-bases → /dashboard), fixed + E2E green | Muse Ember (working fix) | Protected deep links/refresh now wait for cookie restore probe |
- D-005 | 2026-12-13 | E2E specs vs cookie auth | Specs updated to cookie-era flows (API-minted token, #login-password, phase-aware console gate) | App correctly moved JWT out of localStorage; specs were stale | Muse Ember (working fix) | SEC-H1 still proven server-side; Q5 (cookie migration) is DONE, not pending |
- D-006 | 2026-12-13 | Live verification scope | MLX + llama.cpp legs, k6, Docker build/boot, coverage, pip-audit all executed 2026-12-13 | Owner direction: don't skip, start stack | Muse Ember | P09 confirmation-only for Codex; see execution-log live block |

<!-- Append owner decisions below. Do not edit history; supersede with new D-NNN. -->

## 2026-12-13 · P00 independent review

- D-007 | 2026-12-13 | Baseline | HOLD pending owner approval | [P00 review](codex-initial-review.md) records dirty ec7311a, host suites green, historical freeze preserved | Codex review | No stage execution, commit, push or PR. Q8 is separate from local review.
- D-008 | 2026-12-13 | Q6 and P01 | Proposed only | Superseded PDF blob absent from reachable Git history. Leave in place. Add EVAL overview and experiments README to docs-only scope | Codex recommendation | Owner must accept dirty development snapshot and authorize P01 scope. Clean release freeze remains required.
- D-009 | 2026-12-13 | P03/P04 evidence | Block new runs | CE ownership regression, arm/scorer mismatch, absent completion checks, invalid new-text span comparison and unpaired E5 scoring | Codex review | Preserve Q2 local-only and detector stop. Q3 retirement means exclusion with retention. Require approved protocol and explicit restart.
- D-010 | 2026-12-13 | Q1/Q4/Q7 | Proposed only | Workshop/demo nearer, KBS conditional, B4/B5 cite-only, human plan before labels | Codex recommendation | No venue selection, recruitment or spend authorized. D-006 remains historical evidence only for P09.

- D-011 | 2026-12-13 | P00 baseline and P01 | Approved by owner after P00 review | Accept the dirty snapshot for development, keep Q6 local and untouched, include EVAL overview, §9 and experiments README | Supersedes the P01 hold in D-007/D-008 only. Clean release freeze, experiment stop and later-stage approval requirements remain.

## 2026-12-13 · P03 reviewer note

- D-012 | 2026-12-13 | Sampling and lint | Engineering choices for future work only | Preserve historical HaluEval every-fifth and RAGTruth first-1,500 training samples as run. Use seeded sampling without replacement for separate follow-ups of 2,000 pairs and 1,500 training examples respectively, with fresh outputs. Existing first-N mirrors still require provenance review. Apply Ruff check and format check to every touched experiment Python file. | Codex | No retroactive protocol change, detector restart or owner approval of P04. Keep Q2 local-only, Q3/Q4 open and D-009 in force.

## 2026-12-13 · P04 preparation

- D-013 | 2026-12-13 | Owner directed continuation after the P03 recommendations | Q3-A fresh isolated local E2 pilot, 120 questions per arm with fragments retained and excluded. Q4-B Self-RAG and CRAG citation-only. Q2 stays local. | Preparation only. Supersedes the open Q3/Q4 choices in D-012. D-009 still blocks live runs pending protocol and verifier decisions.
- D-014 | 2026-12-13 | Proposed by Codex | [E2 pilot protocol](p04-e2-preparation.md) with same-model verification explicitly labelled, a coverage rule and exploratory paired comparisons. | Await owner decision. The different-model requirement for formal evaluation remains unchanged.

- D-015 | 2026-12-13 | Owner directed continuation in response to D-014 | Adopt the [proposed protocol and thresholds](p04-e2-preparation.md) for the local E2 feasibility pilot only. Authorize live checks and a fresh four-arm run conditional on passing the runtime gate. | Same-model verification is a disclosed pilot limitation. Preserve the different-model requirement for formal evaluation. No cloud, other phases, commits or pushes.

- D-016 | 2026-12-13 | E2 local decision under D-014/D-015 | [Feasibility only](p04-e2-feasibility.md). Shared answers 83 of 96 required. Delivery loss 34 against six allowed. | Both criteria failed. Retain every arm. No threshold revision, quality claim, automatic rerun or later phase. Formal E2 and independent verification remain open.

## 2026-12-14 · E2 diagnostic review

- D-017 | P05 readiness | HOLD | [Offline diagnostics](p04-e2-diagnostics.md) confirm the local 120-item pilot lacks the formal E6 sample and independent verifier. Recovery settings 0/1/2 produced 0/0/1 extra generations on persistent contradiction. The local comparison also changes fused verification. | Preserve D-016. No ablations or changes to runtime, presets or thresholds.
- D-018 | Proposed for owner decision | Define the recovery cap in units of additional generations for a future retry study, or retain current visit semantics and label them explicitly. | A semantic change would alter compute and comparability. Approval for an offline fix would leave live runs and formal P05 blocked.

- D-019 | 2026-12-14 | Owner approved D-018 for an offline fix | `max_recovery_attempts` now permits that many additional generation rounds after the initial one. A passing verdict, unusable strategy, provider failure or exhausted budget can stop the loop earlier. Config version 1.31 distinguishes the revised behavior. | Supersedes the visit-based interpretation for future runs. The v1.30 pilot, failed coverage decision and P05 hold remain unchanged. No new live run authorized.

## 2026-12-14 · P05 standalone local recovery fixture

- D-020 | Owner approved the separate 27-question pilot with zero, one and two retries, 81 fresh analyses. | Use the existing local fixture design, v1.31, one generator and verification policy, and fresh isolated storage. The formal P05 dependency stays open. No historical E2 comparisons, cloud work, E6g tampering or method changes.

- D-021 | 2026-12-14 | Reviewer disposition under D-020 | [Local pilot complete](p05-recovery-results.md). All 81 analyses validated. Zero, seven and fourteen extra generations left all 27 decisions unchanged. Each arm matched 23 labels. | Retain all nulls. No change to defaults or claims of equivalence, factuality improvement or isolated retry cost. D-016 and the formal P05 hold in D-017 remain in force.

## 2026-12-14 · P04 readiness follow-up

- D-022 | Reviewer finding after owner requested continuation with direct checks | [Two synthetic API analyses](p04-routing-readiness.md) demonstrated distinct MLX weights on B3. One required an individual fallback after two invalid batch responses. | Routing feasible under separate client and API settings. No verifier quality or throughput claim. D-016, D-017 and local-only Q2 remain in effect.
- D-023 | Proposed for owner decision | Exclude 120 previously observed ASQA questions, then draw 400 from 828 with seed 42. Use a separate 400-question ELI5 draw. | [Candidate only](../../../experiments/results/e2-routing-20261214/candidate-indices.json). Approval of this sampling choice would leave collection and compute decisions separate.

- D-024 | 2026-12-14 | Owner approved steps 1–5 | Adopt D-023 using the archived index file with SHA-256 `ac24840b5ba1328a1353b4faf78f29e43a10b74bb24509d5107e7f93bf3de2e7`. Preserve the original proposal. Authorize distinct verifier routing, malformed response handling, triple extraction corrections and live non-study validation. | Q2 remains local-only. Formal collection, P05 and later phases remain on hold.

- D-025 | 2026-12-14 | Engineering finding under D-024 | [Local validation](p04-local-remediation.md) verified separate MLX weights, corrected triples and bounded fallback for invalid batch output. A direct contradiction lacked a citation. A replay retained a wrong verdict with a valid segment number. | Keep D-016 and D-017 in force. No threshold changes, formal collection or later phase approval. Verifier suitability, independent scoring and compute remain open.

- D-026 | 2026-12-14 | Owner asked to finish remaining work and selected a fresh paired WikiContradict pilot | Review the [frozen local verifier diagnostic](../../../experiments/results/verifier-fever-local-20261214/plan.json), then compare B2 and T-Full on the [same 30 historical E4 questions](../../../experiments/results/e4-paired-local-20261214/plan.json). Keep the generator fixed, use separate verifier weights and report descriptive results only. | Preserve the earlier unpaired observations. No cloud, detector restart, formal E2, P05, publication or release decision.

- D-027 | 2026-12-15 | Reviewer disposition under D-026 | [FEVER diagnostic](p04-verifier-diagnostic.md) matched 68 of 100 mirror labels after citation checks. [Paired E4](p04-e4-paired-pilot.md) delivered 30/30 B2 and 22/30 T-Full. No lexical category changed on the 22 shared answers. | Preserve the unscored timeout attempt, the original observer flag and the verified continuation. Descriptive only. No threshold changes or promotion to formal evidence. Formal E2, P05 and P06 remain blocked.

- D-028 | 2026-12-15 | Owner decision on E2 | [Local input and scoring preparation](p04-e2-input-freeze.md) only. Defer formal collection and retain Q2 local-only. Require ≥320 joint completions and ≤20 net answers lost by T-Full relative to B2 per 400 assigned questions, separately for ASQA and ELI5. Both datasets must pass before a superiority claim. | Supersede the ASQA draw in D-024 after finding 10 overlaps with an older pilot. Redraw with seed 42 from 813 eligible questions after excluding 135 previously used. Preserve ELI5 and all earlier evidence. [New plan](../../../experiments/results/e2-preparation-20261215/approved-indices.json) SHA-256 `b6907cb4943fd44371925aaf6b9210e314b1769b68287013df6ef2257d4a72d5`. No P05 or P06 start.

- D-029 | 2026-12-15 | Owner requested lighter local execution across devices. Engineering selected [RAM-based limits and explicit overrides](../../deployment/performance-guide.md#8-concurrency--timeouts-free-correctness--speed) for local inference and streaming for offline preparation. | Keep D-028 in force. CPU, batch and cache settings can affect latency and numerical reproducibility. Freeze them before future collection and do not append to old runs under the changed defaults. No change to samples, scoring criteria, model identities or phase approvals.

- D-030 | 2026-12-15 | Owner requested GPU use where available and continued local work. Engineering selected [automatic GPU providers](../../deployment/performance-guide.md#gpu-selection) for embeddings and reranking with CPU fallback. Keep Metal for generation on this M2 given the measured Core ML overhead. | Preserve explicit providers. Record the policy and check it across arms. Confirm actual execution from runtime logs and profiles before future collection. D-028 remains in force.

- D-031 | 2026-12-15 | Owner authorized a commit and push to `origin/feature/trustrag-refined` and continued local work. This supersedes the earlier Git hold for this checkpoint. | Q8 covers the branch push here. No pull request, merge, formal collection or cloud compute requested. Q6 remains local. Preserve the separate pre-existing frontend edits and original evidence.

- D-032 | 2026-12-16 | PROPOSED by Codex, awaiting owner | Accept the reviewed a179939 development baseline with 16 identified untracked handoff files and three P00 appends. Correct R01 entry and probe scope per [P00 verification](codex-initial-review.md#a8--owner-decisions) before authorizing R01 alone. | Current guard rejects this snapshot and GET-only scope conflicts with chat generation. | No authority granted. D-017/D-028 and phase holds remain.
