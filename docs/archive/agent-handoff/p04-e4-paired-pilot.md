# E4 · Paired WikiContradict local pilot

**2026-12-14 to 2026-12-15 IST · D-026 · Descriptive results only.** All 60 assigned analyses reached a terminal status. B2 delivered eight more answers than T-Full. On the 22 questions both answered, their lexical mention categories matched on every question. Neither finding establishes which system was more accurate.

## Results

| Arm | Answered / assigned | Wilson 95% interval | Abstained | Both / one / neither reference answer mentioned on delivered answers |
| --- | ---: | ---: | ---: | ---: |
| B2 (local-only `experiments/results/e4-paired-local-20261214-continued/B2-records.jsonl`) | 30/30 (100%) | 88.7–100% | 0 | 1 / 11 / 18 |
| T-Full (local-only `experiments/results/e4-paired-local-20261214-continued/T-Full-records.jsonl`) | 22/30 (73.3%) | 55.6–85.8% | 8 | 1 / 8 / 13 |

- **Paired delivery.** Both answered 22, only B2 answered eight, only T-Full answered zero, and neither answered zero. The observed T-Full minus B2 difference was −26.7 percentage points. Both arms had 1 / 8 / 13 mentions on shared completions. Nineteen shared answers were byte-identical as stored. IDs 108, 168 and 172 differed. The [summary](../../../experiments/results/e4-paired-local-20261214-continued/summary.json) includes all paired delivery IDs.
- **T-Full diagnoses.** Evidence conflict at 55, 156, 165, 181 and 230. Missing verifier citation at 51. Verification failure with no final claims at 145. Low coverage at 250. These are system diagnoses. No human conflict-accuracy labels were assigned.
- **Interpretation.** Six questions have identical source passages after whitespace normalization and 16 have yes/no references. A correct paraphrase can miss both strings. A self-contradictory answer can hit both. Citation markers were removed before lexical matching. Intervals describe delivery only. The sample is small, previously exposed and includes shared text.

## Direct case review

I compared the recorded answers with the original merged passages and checked the claim records and server logs.

| ID | Observation |
| --- | --- |
| 9 | Both answers chose 1934 for the establishment of Little America II. The 1933 date in the other passage concerns a wind plant. Counting both dates would reward an irrelevant mention. |
| 23 | The passages attribute the hut to different builders. Both arms named Greenwood alone. T-Full stored two supported claims and delivered the answer without disclosing the competing attribution. |
| 37 | The sole both-mentions answer says both yes and no about whether a mint stamp is always unused. Both arms delivered it. T-Full evaluated five claims. The [log](../../../experiments/results/e4-paired-local-20261214-continued/diagnostics.txt) records a supported verdict reversed by the explanation check. The explanation said the definition matched but repeated “contradict” after a negation. Four supported and one contradicted claim met both inclusive [thresholds](../../../apps/api/config/models.yaml). The [score calculation](../../../apps/api/app/rag/verification/verdict.py) gives 0.8 × 0.8 = 0.64. The final answer still contains inconsistent conclusions. |
| 51 and 55 | Both were withheld by T-Full. At 51 the verifier supplied no usable citation. At 55 the single passage contains opposing statements, and the verifier issued a cited contradiction. Those failure modes need separate review. |

## Design and execution

The [plan](../../../experiments/results/e4-paired-local-20261214-continued/plan.json) fixes the same seed-42 draw of 30 of 253 IDs as the [older unpaired run](../../../experiments/results/e4/wikicontradict-live-records.jsonl). That run contributed no predictions. B2 ran first and T-Full second. Each question used one knowledge base with the exact merged document, shared across arms. All 30 document hashes, positive chunk counts, knowledge-base identities and 60 distinct analysis IDs checked out. The local [model pins](../../../experiments/results/e4-paired-local-20261214-continued/models.json) identify Llama 3.2 3B for generation and SmolLM3 3B for verification at temperature zero. Both arms used reranking. B2 disabled verification and recovery. T-Full enabled verification and allowed two additional generation rounds. The T-Full preset enables fused mode, but the small-model check bypasses it. Several factors differ, so this comparison cannot identify the effect of verification alone.

1. The [initial attempt](../../../experiments/results/e4-paired-local-20261214/manifest.json) stopped while question 37 was processing after 301,763 ms. A 60-second shutdown wait also expired. I confirmed the services had stopped. Those 38 records remain separate and unscored.
2. The [fresh attempt](../../../experiments/results/e4-paired-local-20261214-retry/plan.json) increased the client wait to 1,200 seconds for both arms and recorded timeouts explicitly. The application thresholds, model limits, weights and sample stayed fixed. The observer stopped the run after 30 B2 and 19 T-Full records. Three verifier requests for 145 ended in broken pipes, and the pipeline withheld its answer. A late verifier return crossed the next analysis boundary.
3. **Observer correction.** In the zero-based [trace](../../../experiments/results/e4-paired-local-20261214-continued/trace.jsonl), request 313 concerned Building 98 (145). The next generator request, 314, concerned Farnese (151). Event 315 returned from SmolLM3 before the Llama load at 316 and generator return at 317. Requests 318 and 321 checked Farnese. I checked the original prompts locally. The original flagged record (local-only `experiments/results/e4-paired-local-20261214-retry/T-Full-records.jsonl`) is preserved. The derived checkpoint moved its observer error to `observer_flag` and attributed calls by request, preserving the answer, status, claims and timings. The [continuation driver](../../../experiments/results/e4-paired-local-20261214-continued/driver-sources.json) reopened the same database, rechecked all 30 documents and submitted only the remaining 11 IDs. No earlier prediction was regenerated in that continuation.
4. **Accounting.** B2 issued 30 generator requests. T-Full issued 53 generator and 144 verifier requests. Across the two arms 227 requests yielded 224 observed returns and three broken pipes. All 98 model loads matched the pinned revisions. The [trace check](../../../experiments/results/e4-paired-local-20261214-continued/check_trace.py) verifies the correction against the original files, request roles, documents and hashes. The [manifest](../../../experiments/results/e4-paired-local-20261214-continued/manifest.json) records the raw log digests. Timing and call counts include retries, fallbacks and the host interruption. They do not establish a throughput comparison.

## Reproduction

Run from the repository root with the frozen WikiContradict input available.

```sh
run=experiments/results/e4-paired-local-20261214-continued
apps/api/.venv/bin/python "$run/check_trace.py"
apps/api/.venv/bin/python "$run/score.py" | cmp - "$run/summary.json"
```

**Decision.** This completes the authorized local comparison. Retain the null lexical difference on shared completions and the observed delivery loss. Preserve the [independent label diagnostic](p04-verifier-diagnostic.md) separately. The formal E2 sample, independent scoring, coverage decision and compute approval remain outstanding. This pilot cannot supply the E2 inputs required for P05 or justify P06 changes.
