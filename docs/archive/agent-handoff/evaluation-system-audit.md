# Evaluation system audit — 2026-12-13

> **Codex · R02 · 2026-12-16.** Historical v1.30 snapshot. Current configuration is v1.32. See [P00 verification](codex-initial-review.md) for the artifact checks and [execution log](execution-log.md) for dated suite counts. [Sentence ownership](../../../experiments/scripts/_common.py#L281) is restored and the [regression test](../../../apps/api/tests/eval/test_evaluation_harness.py#L20) checks empty rows and 1,025 scores across batches. R03 still needs to execute it. No historical score was replaced.

> Numbers source of truth: `../research-readiness/EVAL_REPORT_PER_DATASET_2026-12-12.md` (§1–§13) + `../research-readiness/EVAL_REPORT...` addendum below. This file audits the pipeline Dataset → Config → Execution → Predictions → Raw Evidence → Metrics → Stats → Reports; it does not restate every number.

## Pipeline audit

| Stage | Status | Evidence / gap |
|---|---|---|
| Datasets | PARTIAL | [Freeze manifest](../../../experiments/results/dataset-freeze-manifest.json) (35 file entries, 989,017,820 bytes, correcting the historical 33/~979 MB) + per-file licence/provenance. Gaps: TimeQA/FEVER/HotpotQA **mirrors unaudited vs official** (licences now identified: TimeQA bsd-3-clear, FEVER cc-by-sa-3.0+gpl-3.0 dual, HotpotQA untagged); RAGBench/RGB licence unverified; FreshQA canonical sheet unconfirmed; WikiContradict now sourced (MIT) — retire BLOCKER. First-N/sorted/every-5th slices = file-order artifacts (TimeQA 500/500 hard). |
| Configuration | PARTIAL | `models.yaml` v1.30 at the original audit + arm presets (`run_experiment.py`, T-Full-local, T-recovery-1) + config snapshot per run. The [P03 development freeze](../../../experiments/results/freeze-manifest-p03-ec7311a.json) is dirty. A clean candidate freeze remains open. |
| Execution | PARTIAL | Offline proxies reproducible; Gate-3-lite live pilots (fixture n=27 ×4 legs, RAGTruth-QA n=30, ALCE n=20) + E0 B1/T-Full smoke + E1 retrieval + E4-lite retrieval. The original E2 fragments were superseded by a separate pilot. No formal B1–B5/T-Full at scale. |
| Predictions / raw evidence | GOOD | Raw JSON/JSONL/CSV preserved incl. rejected legs (qwen rejected, JWT-expired partial, B1 pre-verdict-fix). Per-query ranks saved (RGB, E1, WikiContradict). Never hand-edited. |
| Metrics | PARTIAL | Stats library solid (`tests/eval/statistics.py`: McNemar exact/χ², paired bootstrap B=10,000 seeded, Holm, κ, AUARC tie-grouped). [Holm output](../../../experiments/results/e6-fixture-v131-20261214/summary.holm.json) is available for the recovery fixture. Gaps include effect sizes and a priori power, served k=3/k=8 on real corpora missing (fixture saturated 1.0); official ALCE P/R + Span-F1 missing. |
| Reports | GOOD with caveats | EVAL report honest (as-run primary, exploratory labelled). WikiContradict sourced (§9). Sections 3 and 13 supersede earlier reranking claims. `docs/evaluation/results/` gitignored — submission package must version artifacts explicitly. |

## Historical measurements

Sources include the [dataset report](../research-readiness/EVAL_REPORT_PER_DATASET_2026-12-12.md), [E0 summary](../../../experiments/results/e0-smoke/summary.json) and [P00 independent checks](codex-initial-review.md). Treat any number without a reproducible artifact as unverified for publication.

- **RAGTruth proxy** (n=19,999): EMB AUROC **0.294** as-run (polarity inverted); negated 0.706 exploratory only. **RAGBench** (1,212): AUROC **0.307**, TN=1 degenerate; corrected 0.693 exploratory. **HaluEval** (n=2,000): LEX 0.548 > EMB **0.378** < chance. HaluEval measures paired accuracy. The AUROCs measure ranking with high similarity scored as non-support. Reversing the sign complements AUROC. This demonstrates orientation sensitivity, without establishing general failure.
- **RGB pools (post CE-fix)**: rerank−EMB ΔMRR refine **+0.096 SIG**, fact +0.063 p=.038 — pool-conditional ranking signal only; LEX 1.0 = leakage.
- **E1 HotpotQA open corpus** (n=1,000, 5,860 corpus): EMB MRR 0.948 > LEX 0.857 SIG; HYBRID(RRF proxy) 0.940 ≈ EMB n.s.; EMB+RERANK 0.979 (ΔMRR +0.031 SIG). Passage-level, TF-IDF transductive — scoped pilot, not Qdrant end-to-end.
- **Fixture pilot**: MLX-3B kw-hit 0.87 vs gemma-1B 0.43 (p=.013 vs weakest only); reranker ON vs OFF identical (0 discordant, +54% latency); retrieval saturated 1.0 every leg. **E0 smoke**: B1 outcome-match 0.926 vs T-Full 0.852 (Δ−0.074, CI includes 0, p=.625) — no T-Full advantage at n=27.
- **RAGTruth-QA generation pilot**: completed-only ours 0.224 vs original 0.144 unsupported (negative direction, n=12). **ALCE pilot**: proxy only (0.629 unsupported-proxy), never official P/R.

## Historical E2 fragments (unavailable here)

`experiments/results/e2scoped/{B1,B2,B3}-records.jsonl` (untracked): **5 / 5 / 21 lines** vs scoped design n=120/arm. Generation was stopped mid-sequencer (detector chain stopped per user direction; final commits add JWT-cache/sequencer retries but no completion artifacts). **Do not score, cite, or extend these fragments as results.** The separate [120-per-arm pilot](p04-e2-feasibility.md) failed coverage. The [400+400 preparation](p04-e2-input-freeze.md) contains no formal outcomes.

## RAGAS / judge reliability

RAGAS runner exists (Faithfulness+ContextRecall, loopback judge, extra-gated) but **no RAGAS artifact exists in repo** — any RAGAS number in prose is unsupported. LLM judges never ground truth in this project (correct). Human eval (Gate 4): [legacy 30-item kit](../research-readiness/ANNOTATION_KIT.md) invalid for paired comparison; **annotators not engaged, κ unmeasured**. AUARC confidence is system-internal and saturates (23/27 at 1.0) — report ties, never oversell.

## Gates

G1 complete · G2 partial · G3 pilot-only · G4 not run · G5 partial · G6 partial (re-freeze pending). Claim→evidence: H1/H2 **none**; general relevance sufficiency unresolved; rerank-helps-ranking **pool/E1-supported**; end-to-end rerank benefit **null at pilot scale**.

Resource classes: E1/proxies/internal-corpus = LOCAL-M2 · E2/E3 formal + official ALCE = CLOUD or 16GB+ (T5-XXL needs ≥24GB-class GPU) · E5 = HUMAN. Detailed designs: `benchmark-and-experiment-design.md` + `../research-readiness/benchmark-and-experiment-design.md` (E0–E7).
