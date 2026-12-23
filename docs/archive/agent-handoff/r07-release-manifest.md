# R07 · Product and repository audit · 2026-12-17

**Release remains NO-GO.** The [R06 reproduction](r06-live-stack-report.md) guided changes on top of 685b070. The port and discovery defects did not recur in the approved Mac retest. A follow-up query on ee29861 reached recovery, but the retry still received TRUSTED. The revised rule passed offline replay. Live terminal behavior after the final correction is unverified.

## Live observations and corrections

On December 16 the owner approved two more local analyses. An isolated MongoDB on 27017, embedded Qdrant, one API worker on 8000 and an empty discovery snapshot used the existing Llama App on 9931. Same README bytes as R06, 45 chunks, same two questions, same LiquidAI LFM2.5 1.2B model, no web search. No frontend provider visit. Both direct POSTs succeeded. The startup probe reads served IDs before accepting requests and waits at most three seconds. If unavailable, refresh the provider list after the inference server starts. The supervisor stopped its own API and database. Docker stayed stopped.

| Question | Actual live outcome | Check after the last fix |
|---|---|---|
| Llama App port | 6.17 s, completed, TRUSTED. Returned 9931 twice and unnecessary setup advice. No spurious duration. | Saved answer and two supported claims still yield TRUSTED. |
| Headquarters postal code | 7.07 s, completed, TRUSTED. No invented address, but the response said no postal code appeared anywhere in the supplied content. Zero retries. | With the saved text, query, three supported claims and configured thresholds, compute_verdict returns ABSTAINED. The shared refusal check now routes this wording to the recovery path. See the separately authorized follow-up below. |

Local detail SHA-256 values in table order were `49199ea3d213d46d103cee6f074f363c25b1e7d6c0f15f8f24f8e4adcb00bfee` and `3dcdb8d9801d54997bf923a7fec83ea36dc8a4df3c83ac834a7098680e20e97e`. Temporary databases and responses remain private. Reuse R06 for frontend proxy and stream evidence.

- The compact prompt now gives citation syntax without example facts. The final claim check requires explicit numeric durations in the verifier's linked chunks before adding generator citations. Missing matches become UNCHECKED, preventing TRUSTED. Tests cover wrong units, multiple durations and targeted retrieval. Presence alone cannot establish entailment. Written numbers, unit conversions, missing claims and equivalent wording remain limitations. Freeze the changed prompt and logic before future research runs.
- Global missing-information language now counts as refusal for the observed English pattern. A segment-specific caveat alone does not trigger this rule. Confirm actual recovery and terminal delivery on a separately authorized live run before release.
- The claim inspector now labels IDs “Linked evidence” because a link can contradict a claim. The regression checks that a contradicted claim retains its full accessible evidence ID.
- [Startup guide](../../deployment/onboarding-troubleshooting.md) and [index](../../README.md) point to the locked setup and one-worker limits. The example env has an explicit JWT placeholder and blank cloud keys. Settings enforce secret length and production checks. No credentials were staged.

## Follow-up · 2026-12-17

The owner authorized one further postal-code query on ee29861. Started the previously closed Llama App, a temporary API and MongoDB with a new discovery path and embedded Qdrant. Same README, 45 chunks, model and question. Direct submission succeeded. Analysis 6b2382644ca0a30596872238 completed in 10.37 s after one recovery. The retry ended with “Not applicable – no relevant fact found about a postal code.” Three incidental claims were marked supported and the result was TRUSTED at 1.0. Local detail SHA-256 was `b57d0bfe9f75ed554e006f6bc2796469d83a44717452518f8e8bbb1cbadbad51`. All services started for this check were stopped. Listener checks found none on 9931, 8000 or 27017.

The shared refusal rule now recognizes missing relevant facts with word boundaries. Both regression cases failed before the change. Replaying the saved answer through verification and routing selected recovery at attempt one, then termination with ABSTAINED and score zero when supplied at the limit of two. This checks both branches using the same saved response. A real second retry might generate different text. The rule is a wording heuristic and cannot establish that all supported claims answer the question. Keep the release hold.

Final offline pytest exited 0 with 1,110 passes, four optional skips and nine warnings. Ruff, formatting and type checks exited 0. No further model requests.

## Initial verification on macOS

| Command or group | Exit and result |
|---|---|
| apps/api · HF_HUB_OFFLINE=1 .venv/bin/python -m pytest -q --no-cov --tb=short -rs | 0, 1,108 passed, 4 optional Tavily/Gemini skips, 9 warnings. Initial exit 1 exposed three mock sources missing the durations their assertions required. Fixed those fixtures, preserving verdict assertions. |
| apps/web · npm test -- --maxWorkers=1 | 0, 114 passed across 24 files |
| npm run lint, npm run check:tokens, npm run build | 0 each |
| Backend Ruff check and format --check, bash scripts/checks/typecheck_ratchet.sh | 0 each, 133 mypy sources with zero errors |
| python3 scripts/checks/apply_ports.py --check, git diff --check | 0 each |
| python3 scripts/serve.py doctor and status | All prerequisites passed. MongoDB, Ollama, API and frontend down on follow-up. |
| git grep -IlE on tracked files for private key headers, AWS access IDs, GitHub token prefixes and OpenAI project keys | 1, no matches. Limited pattern check. |

No Windows or Linux live inference, browser interaction, new cloud runs or local Docker validation. CI smoke coverage is separate. No launcher lifecycle rerun beyond doctor/status and tests. The live services were explicitly supervised for isolation.

## Repository disposition

KEEP is the default. MERGE and ARCHIVE below are proposals requiring owner approval. No moves or deletions are proposed or executed.

| Paths | Action | Evidence and risk | Validation |
|---|---|---|---|
| docs/architecture/specifications.md, decision-log.md, production-config-guide.md | KEEP | Contract, historical choices and deployment constraints have distinct audiences. | Check settings and registry references before publishing. |
| docs/architecture/{architecture,rag-architecture,rag-deep-dive,project-guide}.md | MERGE duplicate overview sections only | Four walkthroughs overlap with the specification. Losing examples would harm onboarding. | Compare headings, preserve anchors and verify examples against code. |
| docs/deployment/{README,deployment-guide,deployment-runbook}.md | MERGE common setup into one linked section | Setup drifts across three guides. Keep recovery and rollback steps separate. | Check all shell variants and link targets before consolidation. |
| docs/deployment/{performance-guide,onboarding-troubleshooting}.md and docs/README.md | KEEP | Resource limits and failure remedies remain operational. Broken Windows setup link corrected. | Check root setup anchors, doctor and port drift. |
| docs/research/audit, docs/research-readiness/INDEPENDENT_AUDIT_2026-12-12.md, docs/agent-handoff/*audit*.md | ARCHIVE by index only | Three generations describe different revisions. Removing old findings breaks provenance. | Preserve every path, date and citation. Compare with execution-log.md. |
| docs/research-paper/TrustRAG_Research_Paper.pdf, experiments/results, historical prompts, logs and local-only evidence | KEEP | Superseded drafts, rejected runs and hashes remain evidence. | No artifact edits. Preserve the 16 original untracked handoff files locally. |

**Owner decisions.** Q8 remains open. On December 17 the GitHub branch API reported main unprotected and no open PR from this branch. Decide main protection and required checks before authorizing a PR or merge. Approve any future consolidation separately. No cleanup, manuscript changes or formal collection authorized by this audit.
