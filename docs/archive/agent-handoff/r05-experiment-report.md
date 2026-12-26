# R05 · Historical RAGTruth embedding scores · 2026-12-16

**D1 DONE.** The [approved row](r04-experiment-matrix.md#approved-analysis) reproduced the point estimate from the [original sentences](../../../experiments/results/ragtruth/ragtruth-test-predictions.jsonl). The interval quantifies uncertainty across sampled sources while retaining sentence weighting and within-source dependence.

| Historical score | Sentences | Responses | Sources | AUROC | Source bootstrap 95% interval | Bootstrap SD |
|---|---:|---:|---:|---:|---:|---:|
| Higher EMB predicts hallucination | 19,999 (1,681 positive) | 2,700 | 450 | 0.293603 | 0.276687–0.310844 | 0.008632 |

The interval lies below .5 for this polarity and task mixture. It does not establish general failure of relevance scoring or measure generated-answer quality. It assumes independent sources and cannot account for upstream labeling errors or model variation.

[Manifest](../../../experiments/results/r05-ragtruth-20261216/manifest.json) records the four verified hashes, commit, environment and seed. [Summary and ordered draws](../../../experiments/results/r05-ragtruth-20261216/summary.json) retain all 10,000 results. No invalid draws. A separate calculation grouped scores into exact ties, counted weighted negatives below each bin plus half its tied negatives and averaged over positives. The point and every draw matched exactly. Python statistics inclusive quantiles and sample SD agreed within 1e-15.

From the root with NumPy 2.5.2 and Python 3.12, run `python experiments/results/r05-ragtruth-20261216/bootstrap.py` to print the JSON. Repeated output matched byte for byte. The sandbox blocked the first timing utility's clock query after output completed. The measured repeat took 0.80 seconds with 66,387,968 bytes peak RSS.

**E0–E7 BLOCKED** per [R04](r04-experiment-matrix.md). No additional runs, inference, threshold changes or new labels. This analysis does not close G6.
