# P04 · Independent label check for the local verifier

**2026-12-14 · Development only.** The verifier agreed with 68 of the 100 stored labels after applying the citation and explanation rules. Twenty-one cases were unchecked. This evidence does not warrant using the verifier as an independent judge of TrustRAG’s own answers.

## Design and evidence

The [plan](../../../experiments/results/verifier-fever-local-20261214/plan.json) fixed all 100 rows of the local `copenlu/fever_gold_evidence` training mirror in their original order. The file matched the [dataset freeze](../../../experiments/results/dataset-freeze-manifest.json). Each of the 100 unique claims received exactly one singleton NLI call with the supplied evidence sentences and article titles. The prompts omitted the labels. The model, temperature and source hashes were fixed. We used no retrieval, answer generation, targeted retrieval or recovery. This is a direct verifier diagnostic.

The [trace](../../../experiments/results/verifier-fever-local-20261214/trace.jsonl) records request hashes, one SmolLM3 load and 100 served requests at temperature zero. The model revision and weights match the previous routing check. All 100 requests returned HTTP 200. The NLI client still reported 13 generation failures. Its generic error does not establish the underlying cause. The [driver](../../../experiments/results/verifier-fever-local-20261214/driver-sources.json), [predictions](../../../experiments/results/verifier-fever-local-20261214/predictions.jsonl) and [file hashes](../../../experiments/results/verifier-fever-local-20261214/manifest.json) preserve the run separately from the original downloads. Keep it local given the unresolved mirror provenance and redistribution conditions.

## Agreement with existing labels

| Measure | Returned verdict | With application rules applied offline |
| --- | ---: | ---: |
| Checked out of 100 | 87 | 79 |
| Matched out of 100 | 72 | 68 |
| Wilson 95% interval for match fraction | 62.5–79.9% | 58.3–76.3% |
| Unchecked | 13 | 21 |

The [offline scorer](../../../experiments/results/verifier-fever-local-20261214/score.py) replays explanation reconciliation and tests whether a decisive verdict cites at least one displayed segment. No explanation changed the label. Eight decisive verdicts had no valid citation. Four of these matched the reference label. All eight became unchecked. These are projected states for the supplied evidence, without persistence or additional calls.

| Mirror label | Supported | Contradicted | Neutral | Unchecked |
| --- | ---: | ---: | ---: | ---: |
| Supports (54) | 50 | 0 | 0 | 4 |
| Refutes (25) | 2 | 12 | 3 | 8 |
| Not enough information (21) | 4 | 2 | 6 | 9 |

## Manual review of zero-based rows

- **3.** An executive producer credit was used as evidence that the producer secured studio backing. The cited sentence establishes the credit alone.
- **23.** The evidence calls “Pop Style” a single. The verifier called a claim describing it as an album supported and cited segment 1. The citation rule cannot catch that semantic error.
- **30.** The 2012 revenue statement explicitly exceeds the threshold in the claim. The supported verdict cites the relevant segment.
- **38.** The supplied Anne Bancroft passage explicitly mentions winning an Oscar. The mirror label says insufficient information. The source of this mismatch needs independent adjudication. The original label and the disagreement both remain in the totals.

This training slice is neither random nor held out. The intervals describe uncertainty under a binomial model and do not correct for sample selection, repeated topics or label defects. The [summary](../../../experiments/results/verifier-fever-local-20261214/summary.json) measures agreement with this mirror only. Formal evaluation still needs independent scoring and agreed coverage criteria. Avoid tuning against these rows.

Reproduce the summary from the repository root with the frozen input available.

```sh
run=experiments/results/verifier-fever-local-20261214
apps/api/.venv/bin/python "$run/score.py" | cmp - "$run/summary.json"
```
