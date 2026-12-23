# TrustRAG — Research Evaluation Gap Analysis

> **Codex · R02 · 2026-12-16.** Historical planning record. The [verified inventory](../agent-handoff/codex-initial-review.md) counts 35 dataset files. WikiContradict has [253 questions](../../../experiments/results/wikicontradict/wikicontradict-retrieval.json), superseding the 506-row estimate. Any recruitment or execution instructions below are superseded by the [paired protocol hold](ANNOTATION_KIT.md) and [decision log](../agent-handoff/decision-log.md).

> **Date:** 2026-12-12 · **Sources:** `experiments/results/` artifacts +
> `EVAL_REPORT_PER_DATASET_2026-12-12.md` + this pass's re-runs.
> **Headline:** harness engineering is unusually honest; evidence is still
> pilots + offline proxies. **No H1–H3 superiority claim is currently supported.**

## 1. Gate status (honest)

| Gate | Status | Evidence |
|---|---|---|
| 1 Engineering & evaluator integrity | **Complete** | 1010 backend + 112 frontend tests pass (re-run this pass); provenance/`UNCHECKED` honesty; freeze manifests |
| 2 Benchmarks, splits & leakage | **Partial** | Dataset freeze (33 files SHA-256, ~979 MB). **Correction:** WikiContradict data IS public (`ibm/Wikipedia_contradict_benchmark`, MIT, 506 rows via arXiv:2406.13805) — prior "unlocated" claim false (see novelty §1b); add to E4. **Open:** TimeQA/FEVER/HotpotQA mirror provenance unaudited; RAGBench/RGB licences unverified; FreshQA canonical sheet unconfirmed; generator cutoffs undocumented; RGB pool leakage; first-N convenience slices (not seeded-random) |
| 3 Identical-budget B1–B5/T-Full | **NOT RUN** (pilot only) | Gate-3-lite: fixture n=27 ×4 generator legs + RAGTruth-QA n=30 + ALCE n=20. No per-arm switches exist to run B1–B5 formally (see `benchmark-and-experiment-design.md` E0) |
| 4 Human evaluation | **NOT RUN** | Kit + blinded 30-item sample + κ scorer ready (`ANNOTATION_KIT.md`, `score_annotations.py`); needs 2 annotators + adjudicator, target n≥200, κ≥0.75 |
| 5 Metrics/ablations/stats | **Partial** | Statistics library solid + unit-tested (McNemar exact/χ², paired bootstrap B=10,000 seeded, Holm–Bonferroni, Cohen/Fleiss κ, AUARC tie-grouped). Applied to proxies/pilots. **Missing:** Holm output artifact on disk (reanalysis claimed, no file preserved — preserve it); effect sizes (odds ratio / Cohen's h); a-priori power analysis; served k=3/k=8 on real corpora; Span-F1; official ALCE P/R at scale; 5 of 6 ablations |
| 6 Reproducibility package | **Partial** | Clean-tree freeze at `91b09a4` + dataset freeze; raw predictions preserved incl. rejected legs. **Missing:** re-freeze at submission commit (HEAD now `22c0211`); prompt hashes + generator-weight hashes in manifest (only ONNX emb/reranker pinned); seeds; versioned release dir; `docs/evaluation/results/` is gitignored |

## 2. What the existing numbers actually show (artifact-backed only)

| Experiment | Result (as-run, primary) | Interpretation |
|---|---|---|
| RAGTruth detector proxy (n=19,999 sentences) | EMB AUROC **0.294**, P=0.070/R=0.750/F1=0.128 @thr 0.613 | Relevance score polarity-inverted vs hallucination. Negated 0.706 = exploratory post-hoc, never primary. Regex sentence-splitting caveats apply. |
| RAGBench proxy (test 1,212 sentences) | AUROC **0.307**, TN=1 (degenerate) | Same polarity lesson. Corrected −maxcos AUROC 0.693 exploratory. First-100 slices; licence unverified; not TRACe. |
| HaluEval-QA pairs (n=2,000) | LEX 0.548, EMB **0.378**, RERANK 0.368 (chance 0.5) | Relevance proxies anti-correlate with correctness (fluent hallucinations overlap more). Genuine negative result; synthetic negatives + length confound disclosed. |
| RGB refine/fact (300/100, rerun w/ query prefix) | LEX R@1=1.000 (pool leakage), EMB 0.78/0.63, EMB+RERANK lower (refine ΔMRR −0.073 significant harm) | Measures pool construction, not retriever quality. Reranker harm is pool-conditional. Open-corpus re-pooling not done. |
| Fixture pilot Gate-3-lite (n=27, 23 scored) | kw-hit: gemma1B 0.43, LFM2.5 0.65, MLX-3B 0.87, MLX+rerank 0.87 (0 discordant, p=1.0, +54% latency). AUARC risk MLX 0.016 / llama.cpp 0.108 / gemma 0.453 (self-referential confidence). Served recall 1.0 all legs (saturated). | Generator-size effect vs weakest leg only (p=0.013). Retrieval saturated → differences are generation/verification, not retrieval. Reranker null at pipeline level too. |
| RAGTruth-QA generation pilot (n=30, MLX 3B) | 12 completed/18 abstained; completed-only unsupported ours 0.224 vs original 0.144 (3W/8L/1T) | Negative direction at pilot scale vs frontier-generated originals under frozen detector. No superiority claim survives. |
| ALCE ASQA pilot (n=20) | 17 compl./3 abst.; proxy unsupported 0.629, alias hit 0.118 | **Not official ALCE P/R.** 3B brevity dominates. Official entailment scoring remains Gate-5 work. |
| Methodology snapshot 2026-09-19 (n=27) | All arms recall 0.88 saturated; dense-v1 row 0.00 "(broken)" | Uninterpretable as ablation evidence. Historical record only. |

## 3. Metric validity threats (must carry into any paper)

1. **Citation correctness ≠ entailment** in current runner (existence/snippet check,
   `methodology.md:119-122`). ALCE-style P/R required for citation claims.
2. **Claim metrics are system-internal** (pipeline's own verifier judging itself)
   unless human/ALCE labels used — circularity forbidden as ground truth (Gate-4 rule).
3. **Polarity:** max-cosine points the wrong way on RAGTruth/RAGBench. Any future
   detector must pre-register direction on dev split; post-hoc negation = exploratory.
4. **Confidence saturation:** AUARC signal (claims-with-evidence rate) =1.0 on 23/27
   fixture queries → curve mostly ties. Report tie handling; don't oversell AUARC 0.016.
5. **Transductive fits:** TF-IDF fit on evaluated pools (RGB/HaluEval) — mild IDF leakage, disclosed.
6. **Sampling frames:** first-N / sorted / every-5th slices inherit file ordering
   (TimeQA sample is 500/500 `hard`). Replace with seeded-random draws + recorded seed.
7. **RAGAS:** runner exists (Faithfulness+ContextRecall, loopback judge, extra-gated),
   **no results artifact in repo**, judge "passed 3-case smoke only"
   (`local-providers.yaml`). RAGAS = LLM-judge decomposition with same small-model
   instability documented elsewhere. Secondary diagnostic only until agreement with
   human/ALCE labels measured on ≥200 items. Never ground truth.

## 4. Harness fragmentation

Three overlapping harnesses measure overlapping things with different queries:
`run_baseline_eval.py` (n=27) · `eval_accuracy.py` matrix (33 probes) ·
`experiments/scripts/*` proxies · plus bench tooling (5 probes) and
`security_v0.jsonl` (16, schema-validated, no scored run). Numbers across them
are not comparable. Consolidate behind one runner with arm switches (E0) rather
than adding a fourth harness. Strengths to keep: mocked-API contract tests are
strong (`test_baseline_runner.py` 330L), eligibility exclusions explicit,
rejected legs preserved in git.

## 5. Power reality check (for planning, McNemar α=.05, power=.8)

- 65/35 discordant split → ~87 discordant pairs → N≈348 @25% discordance, ≈581 @15%.
- 60/40 split → N≈784 @25%.
- Proportion CI half-width @p=0.7: n=200→±0.064, n=300→±0.052, n=500→±0.040.
- Pilot n=23–30 CIs are ±0.2 — endpoint differences are fragile. Formal runs
  need n≥300–500 per primary comparison (see benchmark design E1–E3 scales).

---
*Next:* `benchmark-and-experiment-design.md` — exact experiments E0–E7.
