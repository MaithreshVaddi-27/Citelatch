# P04 · E2 local pilot · EVAL addendum draft

**Prepared 2026-12-13. No observations collected.** D-013 covers Q3-A and Q4-B for preparation. The owner still needs to decide whether to accept same-model verification for this pilot. The independent-verifier leg, official ALCE evaluation and human H1 endpoint remain open.

## Inputs checked offline

The [preflight record](../../../experiments/results/e2-local-p04-ec7311a/preflight.json) contains the development freeze, source digest, ordered sample indices, ASQA IDs, merged-document hashes and expected configurations. It has no predictions. The P03 freeze remains intact. The only changed harness digest is the E2 scorer.

- Seed 42 draws 120 of 948 rows without replacement. All 120 questions and sample IDs are unique. The 403 reference subquestions each have short answers. All 1,200 top-ten passages have text. The longest merged input is 7,361 bytes.
- Use the same ten passages in the same order for every arm. The pipeline ingests one merged document per question and retrieves chunks from it. The generator may see only part of that document.
- Use a fresh evaluation account and a fresh run directory. Share each indexed KB across arms. Leave the historical 5/5/21 fragments untouched. Never append to or score them.

## Expected settings

The four launch presets passed an offline check against `ModelConfig` and `arm_manifest.check_snapshot` with provider MLX and temperature 0. Each row uses temporal filtering. All use Llama-3.2-3B-Instruct-4bit and the same chunking and indexing config. The sampling seed does not guarantee deterministic inference.

| Arm | Rerank | Verification | Targeted retrieval cap when verifying | Recovery cap |
|---|---|---|---:|---:|
| B1 | Off | Off | — | 0 |
| B2 | On | Off | — | 0 |
| B3 | On | Two-step, same model | 0 | 0 |
| T-Full-local | On | Two-step, same model | 2 | 2 |

The default snapshot reports eight context chunks and three claim retrievals. The MLX lean tier limits generation to three chunks, verification to five claims and targeted retrieval to two calls, subject to the B3 override. See `ModelConfig.tier_caps`, `nodes/retrieval.py` and `verification/pipeline/orchestrator.py`. Record observed work separately. The full system changes multiple factors and can consume more calls.

**Verifier finding.** The launcher sets MLX for both stages. In `services/pipeline.py` the automatic verifier follows the 3B generator. Even with a different `VERIFICATION_MODEL`, `ModelConfig.verification_model_for("mlx")` uses the shared MLX override or YAML model. The registry points both clients at the same base URL. Two-step splits decomposition and verification. It provides no model independence. Other weights, including SmolLM3-3B, exist locally. Independent routing and memory feasibility on this 8 GiB host remain untested. A separate model requires a separately verified route and weight digest.

## Proposed analysis for owner approval

1. Treat this as a feasibility pilot. Report completed answers out of 120 assigned questions per arm with Wilson 95% intervals, abstentions, joint completions and both directions of discordance. Require 120 unique valid terminal records per arm. Failed, missing or mismatched records invalidate the run. Preserve partial records and stop.
2. **Proposed coverage rule.** Require at least 96 shared completions for B2 and T-Full-local and at most six fewer T-Full-local completions than B2. These proposed 80% overlap and five percentage point loss limits are operational choices. Below either threshold, report feasibility only. Avoid selecting a threshold after observing outcomes.
3. On common completions, estimate T-Full-local minus B2 mean STR-EM and mean maximum sentence cosine. Use the existing two-sided paired bootstrap by question, 10,000 resamples, seed 42, 95% intervals and one exploratory Holm family `E2-local-common-v1` at 0.05 for those two comparisons. Preserve raw and adjusted values. STR-HIT, citation-marker presence and B1/B3 summaries are descriptive. Strip citation numbers before short-answer matching. Marker presence measures neither citation correctness nor entailment. Cosine is a relevance proxy.
4. Selection into common completions can bias both contrasts. Show completed-only scores alongside the all-assigned delivered STR-EM sensitivity (abstentions earn no delivered credit). Preserve ties when comparing risk at common attainable coverage. If confidence or overlap is insufficient, declare that analysis unavailable. Do not infer superiority from complete cases. The current scorer supplies common-completion contrasts only. The all-assigned sensitivity and matched-coverage analysis still need verification before reporting.
5. **Precision limits.** At 120 assigned questions the maximum 95% Wilson half-width is about 8.8 percentage points. At 80% power, the normal approximation for a two-sided paired test at the first Holm cutoff gives a detectable standardized difference of about 0.28 for 120 pairs or 0.31 for 96 pairs, using `(z(.9875) + z(.80)) / sqrt(n)`. This is a planning approximation. It establishes neither bootstrap power nor power for the formal H1 endpoint.

## Live gate

Obtain explicit approval for the protocol and E2-only restart. Before the sweep, use a separate non-study fixture to verify the loaded MLX revision, effective switches including fused mode, local-only operation and observed caps. Check the document API's content hash, completed ingestion, chunk count and absence of extra documents in every KB. The shared loader currently accepts degraded ingestion and trusts filenames on reuse. The analysis snapshot omits the fused switch. Require independent checks of both before counting a run. Preserve the launch configuration, timings, usage and peak RSS if claiming E7. Keep human annotation and withheld-draft claims out of this pilot.

Stop on any mismatch, unexplained shortfall or continued server outage after one retry. For each complete arm reconcile JSONL line counts, IDs and digests with its sidecar and the preflight sample. Reproduce summaries and Holm values in fresh files before drafting results. No E1, E3, E4, E6, detector or cloud restart is covered here.
