# TrustRAG — Complete Evaluation Report Per Dataset (2026-12-12)

> **Codex · R02 · 2026-12-16.** The original scope statement applies to detector and retrieval experiments. Later live pilots are separately identified in §§9–11. For RAGTruth and RAGBench, keep 0.294 and 0.307 as-run with higher similarity scored as non-support. Negation is exploratory. The [P00 review](../agent-handoff/codex-initial-review.md) separates sign choice from threshold behavior and sample composition.

> **Date:** 2026-12-12 · **Branch:** `feature/trustrag-refined`
> **Sources of numbers:** `experiments/results/` JSONs only (recomputed from raw where noted).
> **Scope honesty:** all executed experiments are *offline detector/retrieval proxies* over frozen
> datasets. No experiment in this report runs TrustRAG generation, the NLI verifier, Self-RAG, or
> CRAG; none is a B1–B5/T-Full pipeline result (Gate 3 NOT RUN). LLM-as-judge scores are not used
> as ground truth anywhere below.

## Summary

| Dataset | Data acquired | Experiment run | Status |
|---|---|---|---|
| RAGTruth | Full corpus (MIT), test 2,700 responses / 19,999 sentences | Sentence-level unsupported-detection proxy | **DONE** (polarity caveat ↓) |
| HaluEval-QA | 10,000 records; every-5th sample n=2,000 | Pairwise right-vs-hallucinated discrimination proxy | **DONE** (negative result) |
| RGB (en_refine / en_fact) | 300 / 100 queries | Within-pool ranking LEX vs EMB vs EMB+RERANK | **DONE, rerun 2026-12-12** (pool-leakage caveat) |
| RAGBench | Sampled rows, 4 configs × 100 (val+test) | Unsupported-sentence detector proxy | **DONE 2026-12-12** (after pair-format fix ↓) |
| ALCE (ASQA/QAMPARI/ELI5) | Full tar (MIT); 948/1,000/1,000 per retrieval file | Citation precision/recall | **NOT RUN** (needs generator + judge) |
| TimeQA | Mirror sample 500 rows, 500/500 `hard` | Temporal answering | **NOT RUN** |
| FreshQA | Sheet 1, 600 rows | Temporal/false-premise answering | **NOT RUN** (canonical sheet unconfirmed) |
| FEVER / NQ-open | 100-row mirror samples | — | **NOT RUN** (sanity only) |
| HotpotQA (E1 scoped) | 1,000 sampled queries / 5,860 corpus | Open-corpus LEX vs EMB vs HYBRID vs EMB+RERANK | **DONE 2026-12-13** (§13) |
| WikiContradict | 253 questions (MIT) | E4-lite retrieval and a 30-question live pilot | Sourced. See §9 for scope and artifacts. |
| Internal `baseline_v1` (27 queries) | Repo fixture | Regression smoke | Fixture only, **never benchmark evidence** |

Freeze state: `experiments/results/freeze-manifest.json` generated clean-tree (`dirty:false`) at
commit `a8b0b49` with Qdrant schema pinned. Commits after that point require re-freeze before any
submission. Dataset freeze: `experiments/results/dataset-freeze-manifest.json` (2026-12-12) records
SHA-256 + size for all 33 files under `experiments/data/` (~979 MB) with per-dataset
licence/provenance status — regenerate via `experiments/scripts/freeze_datasets.py` after any change.

---

## 1. RAGTruth — sentence-level hallucination-detection proxy

- **Provenance/licence:** MIT (verified at source). Human span-level hallucination annotations
  (QA / summarization / data-to-text), 17,790 responses corpus-wide.
- **Design:** threshold tuned on first 1,500 train responses (8,863 sentences), frozen, applied to
  full test split (2,700 responses / 19,999 sentences). Score = EMB max-cosine(sentence, source
  sentences); positive class = hallucinated sentence. `experiments/results/ragtruth/ragtruth-detection.json`
- **Measured (as-run):**

  | Method | Threshold | Precision | Recall | F1 | AUROC |
  |---|---|---|---|---|---|
  | EMB | 0.6127 | 0.0697 | 0.7501 | 0.1276 | **0.2936** |
  | EMB+RERANK(top5) | −5.6554 | 0.0647 | 0.6496 | 0.1177 | 0.2910 |

  Recall at EMB threshold: conflict-type (n=607) 0.634; baseless-info (n=1,111) 0.809.
- **Critical caveat — polarity:** as-run AUROC 0.294 < 0.5 means the detector score is *inverted*
  relative to the label (higher cosine → *supported*). Exact negated-score AUROC recomputed
  2026-12-12 from the saved per-sentence test predictions (no rerun): EMB **0.7064**,
  EMB+RERANK **0.7090** (n=19,999, prevalence 0.0841). This is an exploratory post-hoc correction
  and must **not** be reported as the primary (pre-registered) result.
- **Other caveats:** regex sentence splitting mis-splits abbreviations/decimals; Data2txt sources
  are dicts flattened in key order; this is detection over *given* responses, not Span F1 of
  TrustRAG-generated answers, and not the NLI verifier.
- **Status:** DONE as a proxy. Pipeline-level RAGTruth evaluation remains Gate 5 work.

## 2. HaluEval-QA — pairwise discrimination proxy (negative result)

- **Provenance/licence:** MIT. 10,000 QA records with knowledge passage, right answer, fluent
  hallucinated answer.
- **Design:** every-5th record, n=2,000. For each pair, score(right) vs score(hallucinated) with
  LEX (TF-IDF), EMB (bge cosine to knowledge), RERANK (cross-encoder). Raw pairs saved
  (`halueval-pairs.csv`); numbers independently recalculated exact by prior audit.
- **Measured pairwise accuracy (chance 0.5):**

  | Method | Accuracy | 95% CI |
  |---|---|---|
  | LEX | 0.5477 | [0.5259, 0.5696] |
  | EMB | 0.3780 | [0.3567, 0.3993] |
  | RERANK | 0.3675 | [0.3464, 0.3886] |

  Paired: EMB-vs-LEX χ²-corrected p≈9.9e-46 (exact binomial recalculation 8.8e-49, same conclusion);
  RERANK-vs-EMB p=0.31 n.s.
- **Interpretation:** relevance proxies are *anti*-correlated with correctness here — hallucinated
  answers are fluent full sentences with more knowledge overlap than the short gold spans.
  A genuine negative result about relevance-based claim filtering.
- **Caveats:** synthetic negatives; length confound; TF-IDF fit transductively on scored text.
- **Status:** DONE. Recalculable end-to-end (raw pairs preserved).

## 3. RGB — within-pool ranking (refine / fact), rerun 2026-12-12

- **Provenance/licence:** AAAI 2024 benchmark; licence field "Other"/NOASSERTION via API
  (prior survey: CC BY-NC-SA 4.0 — unverified). English `en_refine` (300) + `en_fact` (100);
  `en.json` retained for provenance only.
- **Design:** candidate pool = benchmark positive+negative passages per query (no open corpus, no
  generator). LEX TF-IDF vs EMB (bge) vs EMB+RERANK (top-20 → cross-encoder). **Rerun 2026-12-12
  with the BGE query-instruction prefix actually applied** (prior run embedded queries via the
  document path — handicapped lower bounds) and per-query raw rankings saved; bootstrap B=10,000.
  MRR recomputed from `per_query_raw`: exact match, both subsets.
  `experiments/results/rgb/rgb-retrieval-{refine,fact}.json`
  **CE pair-order fix 2026-12-13:** offline harnesses fed the cross-encoder
  `(document, query)`; `ONNXCrossEncoder.predict` expects `(query, document)`
  (production code was always correct). Refine rerun 2026-12-13 with correct order
  + batched scoring REVERSES the rerank conclusion (below); fact reran same day,
  same reversal (pre-fix fact rerank −0.028 n.s. → post-fix +0.062, p=0.038).
- **Measured:**

  | Subset | Method | Recall@1 | MRR |
  |---|---|---|---|
  | refine (n=300) | LEX | 1.0000 | 1.0000 |
  | | EMB | 0.7800 | 0.8686 |
  | | EMB+RERANK | 0.9400 | 0.9646 |
  | fact (n=100) | LEX | 1.0000 | 1.0000 |
  | | EMB | 0.6300 | 0.7573 |
  | | EMB+RERANK | 0.7300 | 0.8191 |

  Paired ΔMRR: refine EMB−LEX −0.131 [−0.160, −0.103]; **RERANK−EMB +0.096 [+0.069, +0.123]
  (significant, post-fix)** — pre-fix was −0.073 [−0.104, −0.040], an artifact of reversed CE
  pairs. Answer@1 also rises 0.777 → 0.937 post-fix.
  Fact EMB−LEX −0.243 [−0.308, −0.181]; **RERANK−EMB +0.062 [+0.004, +0.121], p=0.038 (post-fix)**;
  pre-fix was −0.028 [−0.097, +0.042], p=0.45. (Fact answer@1 slightly down 0.880 → 0.840, n=100.)
- **Critical caveat — pool leakage:** positives were retrieved *for* the query by the benchmark
  builders, so LEX perfection measures pool construction, not retriever quality. Any citation of
  these numbers without this caveat is misleading. TF-IDF also fits transductively on the pools.
- **Status:** DONE as a within-pool proxy. Open-corpus RGB evaluation (re-pooled from a real index)
  remains undone; negative-rejection generation NOT RUN.

## 4. RAGBench — unsupported-sentence detection proxy, run 2026-12-12

- **Provenance/licence:** sampled rows only (covidqa, hotpotqa, msmarco, expertqa × 100 validation
  + 100 test, datasets-server API). Licence field empty via API — **unverified**.
- **Design:** score = EMB max-cosine(response sentence, `documents_sentences`); positive class =
  unsupported (`fully_supported=False`). Threshold tuned on validation samples, frozen, applied to
  test. Explicitly **not** TRACe LLM-judge metrics. Script bug fixed 2026-12-12: dataset sentences
  are `[key, text]` pairs; the original script treated them as strings and aligned 0 sentences.
  `experiments/results/ragbench/ragbench-support-detection.json`
- **Measured (as-run, direction-inverted):** validation 1,249 sentences → test 1,212 (prevalence
  of unsupported 52.1%). Overall P=0.5195 / R=0.9937 / F1=0.6823 at threshold 0.5785, but
  **AUROC 0.3068 with TN=1** — the raw max-cosine score points the wrong way (supported sentences
  are *more* similar to sources) and the F1-optimal threshold degenerates to predicting nearly
  everything unsupported. Per-config F1 (covidqa 0.253, hotpotqa 0.168, msmarco 0.164,
  expertqa 0.912) mostly reflects per-config prevalence (expertqa n=681, ~85% unsupported),
  not discrimination. Preserved verbatim as `ragbench-support-detection-asrun-inverted.json`.
- **Corrected rerun (exploratory, disclosed):** score negated (`-maxcos`, unsupported direction)
  after seeing the as-run AUROC — reported separately, never as the primary result.
  Test overall: P=0.6122 / R=0.8431 / F1=0.7093, AUROC 0.6932 (TP 532 / FP 337 / FN 99 / TN 244,
  threshold −0.8651 on negated score). Per-config F1: covidqa 0.336 (n=152), hotpotqa 0.213
  (n=109), msmarco 0.185 (n=270), expertqa 0.850 (n=681, prevalence-driven). Discrimination is
  modest (AUROC ≈0.69, mirroring the as-run inversion) and precision is poor outside expertqa.
- **Caveats:** first-100-rows convenience samples (file ordering unknown, not seeded-random);
  proxy detector, not TRACe; mirror/API provenance unaudited; same polarity lesson as RAGTruth §1.
- **Status:** DONE as sampled-rows proxy (as-run + disclosed exploratory correction).

## 5. ALCE — citation evaluation (PILOT RUN 2026-12-12, proxy scoring)

- **Provenance/licence:** MIT tar (451,297,280 B) downloaded+extracted. Per retrieval file:
  ASQA 948, QAMPARI 1,000, ELI5 1,000 (three retrievers + oracle variants).
- **Pilot run:** 20 deterministic ASQA items (sorted sample_id), top-10 gtr passages/item
  ingested per-item-KB, MLX Llama-3.2-3B via the real pipeline. Outcomes: 17 completed /
  3 abstained / 0 failed. Artifacts: `experiments/results/gate3-lite/alce-pilot-records.jsonl`,
  `alce-pilot-summary.json`; harness `experiments/scripts/gate3_alce_pilot.py`.
- **Proxy results (NOT official ALCE P/R):** mean unsupported-proxy (frozen negated-EMB
  detector) 0.629; mean short-answer alias hit-rate across qa_pairs 0.118. Answers are short
  (median 2 sentences) — a 3B-generator brevity effect dominates both numbers.
- **Status:** pilot only. Official ALCE Citation Precision/Recall with a non-generator NLI
  scorer at full scale remains Gate 5 work; do not cite proxy numbers as ALCE scores.

## 6. TimeQA — temporal QA (NOT RUN)

- **Provenance:** HF mirror `hugosousa/TimeQA`, unaudited. Sample = first 500 test rows, which are
  **500/500 `hard`** (file-ordering artifact, recount-verified) — any number on this sample would
  describe the hard slice only.
- **Status:** answering NOT RUN. Mirror must be diffed against the official release or replaced (P1).

## 7. FreshQA — temporal / false-premise QA (NOT RUN)

- **Data:** sheet-1 CSV, 600 rows (never-changing 225, slow-changing 220, fast-changing 155;
  header row 2, answers `answer_0..9`).
- **Caveat:** source README links several spreadsheets; sheet 1 was taken without confirming it is
  the canonical current version.
- **Status:** answering NOT RUN. Requires canonical-snapshot confirmation + generator cutoffs (P1/P2).

## 8. Auxiliary sanity sets — FEVER / HotpotQA / NQ-open (NOT RUN)

100-row samples via unaudited HF mirrors (`copenlu/fever_gold_evidence`,
`lucadiliello/hotpotqa`, NQ-open). Schemas recorded in `dataset-analysis.json`; no experiment run,
not frozen. Intended roles only: FEVER = isolated NLI calibration, HotpotQA = multi-hop sanity,
NQ = null/abstention sanity — none is end-to-end RAG evidence.

## 9. WikiContradict (source confirmed)

Paper verified via OpenAlex: *WikiContradict: A Benchmark for Evaluating LLMs on Real-World
Knowledge Conflicts from Wikipedia*, NeurIPS 2024 Datasets & Benchmarks Track,
arXiv:2406.13805, DOI 10.52202/079017-3481. 253 instances + 55 human-eval subset design.

**Correction (2026-12-13).** The initial search missed [IBM Research’s dataset](https://huggingface.co/datasets/ibm-research/Wikipedia_contradict_benchmark).
The [dataset manifest](../../../experiments/results/dataset-freeze-manifest.json) records the MIT licence and SHA-256 of the RAG-QA CSV.
The [E4-lite retrieval results](../../../experiments/results/wikicontradict/wikicontradict-retrieval.json) measure retrieval of both sides of a conflict across 253 questions.
The separate [live pilot](../../../experiments/results/e4/wikicontradict-live-records.jsonl) covers 30 questions.
Its lexical checks alone cannot establish whether an answer handles a conflict correctly.

> **Codex · R02 · 2026-12-16.** The raw pilot has 17 completions and 13 abstentions. The separate [paired summary](../../../experiments/results/e4-paired-local-20261214-continued/summary.json) reports B2 30/30 and T-Full 22/30 delivered, with identical lexical category counts across 22 shared completions. These are descriptive counts. Raw paired JSONL and the source CSV are unverified from this clone.

## 10. Internal fixture — `baseline_v1.jsonl` (27 queries) + Gate-3-lite pilot (2026-12-12)

Regression-smoke corpus under `apps/api/tests/eval/datasets/`. Internal unit/regression use only;
**never cite as benchmark evidence** (Gate 1 rule). The Gate-3-lite pilot below reuses this
fixture corpus with the REAL pipeline over HTTP — it is a systems pilot (identical budgets,
paired queries), explicitly not publication benchmark evidence.

**Design:** 27 fixture queries, identical corpus/budgets per leg, keyword-hit-any vs gold
answer keywords (23 scored queries), Wilson 95% CIs, exact McNemar paired tests, snippet-overlap
retrieval recall (identity-based recall@k is null on this corpus — gold document names do not
resolve to chunk IDs; labelled runner limitation). Artifacts:
`experiments/results/gate3-lite/` (+ `summary.json`, `auarc.json`).

| Leg | kw-hit-any (23) | Outcome-match | Completed/Abstained | Terminal p50/p95 |
|---|---|---|---|---|
| gemma3:1b (Ollama, historical) | 10/23 = 0.43 [0.26, 0.63] | 0.556 | 16/11 | 6.0s / 12.1s |
| LFM2.5-1.2B Q4_K_M (llama.cpp) | 15/23 = 0.65 [0.45, 0.81] | 0.741 | 17/10 | 6.0s / 6.1s |
| Llama-3.2-3B-4bit (MLX) | 20/23 = 0.87 [0.68, 0.95] | 0.889 | 21/6 | 6.1s / 12.1s |
| MLX + reranker ON (ablation) | 20/23 = 0.87 [0.68, 0.95] | 0.852 | 20/7 | 9.4s / 27.3s |

- **Paired:** MLX vs gemma3 discordant 2/12, exact p=0.013 (significant at pilot n);
  MLX vs llama.cpp 1/6, p=0.125 (n.s.); **reranker ON vs OFF: 0 discordant pairs, p=1.0** —
  keyword-hit identical per query, at +54% median latency. At pool level the corrected RGB
  refine rerun shows reranking helps ranking (§3, post-fix); on this saturated fixture
  retrieval is already perfect, so no end-to-end effect is measurable (different level:
  pipeline vs pool).
- **Retrieval saturates the fixture:** snippet-overlap recall 1.0 on every leg — the
  end-to-end differences above are generation/verification behaviour, not retrieval.
- **AUARC (risk area, lower better;** confidence = system-internal claims-with-evidence rate,
  citation tiebreak — self-referential caveat): MLX 0.016, llama.cpp 0.108, gemma3 0.453.
  Top-75% selective keyword accuracy is 1.0 for MLX (errors rank last), but n=23 and the
  confidence signal saturates (23/27 queries at evidence-rate 1.0).
- **Rejected evidence preserved:** qwen3:1.7b Ollama leg (all-422 deep-reasoning config) and
  the token-expired partial reranker leg (q001–q007 valid, then JWT expiry) are kept under
  `*-rejected*` directories and excluded from scoring.

## 11. RAGTruth-QA generation pilot (2026-12-12, MLX Llama-3.2-3B)

30 deterministic QA test sources (sorted source_id — convenience sample), per-item KBs,
TrustRAG answer vs original RAGTruth response scored by the frozen negated-EMB detector
(threshold tuned on train-QA; exploratory corrected direction, §1). Records:
`experiments/results/gate3-lite/ragtruth-qa-records.jsonl` + `ragtruth-qa-summary.json`.

- Outcomes: 12 completed / 18 abstained.
- All-items mean unsupported: ours 0.690 vs original 0.207 — **dominated by abstentions**:
  refusal texts (2 sentences) score unsupported=1.0 under the detector, an artifact of
  scoring "I cannot answer from the evidence" against passage support.
- **Completed-only (n=12): ours 0.224 vs original 0.144 unsupported; paired 3 wins / 8 losses
  / 1 tie.** Direction is negative at pilot scale: a 3B local generator + this pipeline does
  not beat the original (frontier-generated) responses under this detector. Reported as-run;
  no superiority claim survives.
- Gate-4 bridge set generated from these records: `annotation-sample.csv` (30 blinded items,
  A/B order randomised, seed 42) + separate `annotation-key.csv` (withhold from annotators;
  scoring via `experiments/scripts/score_annotations.py`).

---

## 12. E0 live smoke — B1 vs T-Full fixture arms (2026-12-12, post-audit implementation pass)

Identical-budget live runs on `baseline_v1` (n=27) via the new E0 arm runner
(`experiments/scripts/run_experiment.py`), MLX Llama-3.2-3B, temp 0.0. Artifacts:
`experiments/results/{B1,T-Full}/` + `experiments/results/e0-smoke/summary.json`.
First B1 leg preserved as rejected evidence (finalize-recompute bug, fixed in
`397ff39`: all-abstained artifact).

| Arm | Outcome-match | Citation (existence check) | Terminal p50 |
|---|---|---|---|
| B1 (no verification/rerank/recovery) | 25/27 = 0.926 | 0.804 | 5.1 s |
| T-Full (verification+rerank+recovery+temporal) | 23/27 = 0.852 | 0.767 | 10.2 s |

Paired T-Full−B1 outcome-match: Δ=−0.074, 95% CI [−0.222, +0.074] (bootstrap
B=10,000, seed 42), McNemar exact p=0.625. Per class: factual/conflicting/
missing identical; temporal T-Full 1/3 vs B1 3/3 (false abstentions drive the
gap). **Interpretation:** E0 harness smoke only — saturated fixture, pilot n,
existence-check citations. No evidence T-Full beats B1 here; formal E2
(n≥400, official ALCE + human labels) remains required. T-Full outcome-match
0.852 exactly reproduces the prior Gate-3 MLX+rerank leg (0.8519).

Also added this pass: **E4-lite WikiContradict** open-corpus retrieval
(253 items, 233 passages, MIT frozen): EMB pair@8 0.759 vs LEX 0.739
(Δ+0.020 [0.004, 0.040], p=0.013); top-1 is a gold side in 248/253 —
retrieval drops one conflicting side in ~24% of items before generation.
Artifact: `experiments/results/wikicontradict/wikicontradict-retrieval.json`.

## 13. E1 scoped open-corpus retrieval — MRQA HotpotQA validation (rerun 2026-12-13)

Seed 42, n=1,000 sampled queries over a deduplicated 5,860-context corpus
(validation split; licence untagged mirror — see provenance debt). Passage-level
(full context), **not** TrustRAG chunking; HYBRID = RRF proxy fusion, not Qdrant;
LEX TF-IDF fit transductively on the corpus. Artifact:
`experiments/results/e1/e1-hotpot-retrieval.json` (per-query ranks saved; Holm
over the EMB-vs-others family). First run's EMB+RERANK arm was INVALID (reversed
CE pair order) and is superseded; LEX/EMB/HYBRID reproduce the first run exactly.

| Arm | Hit@1 | Hit@3 | Hit@8 | Hit@20 | MRR | nDCG@8 |
|---|---|---|---|---|---|---|
| LEX | 0.796 | 0.903 | 0.953 | 0.973 | 0.857 | 0.880 |
| EMB | 0.918 | 0.974 | 0.984 | 0.992 | 0.948 | 0.956 |
| HYBRID (RRF proxy) | 0.907 | 0.966 | 0.986 | 0.998 | 0.940 | 0.951 |
| EMB+RERANK | 0.968 | 0.989 | 0.991 | 0.992 | 0.979 | 0.982 |

Paired (bootstrap B=10,000, Holm-adjusted): EMB−LEX hit@8 +0.031 [+0.017, +0.045]
and MRR +0.090 [+0.071, +0.109], both reject; EMB−HYBRID n.s. on both metrics;
RERANK−EMB MRR +0.031 [+0.022, +0.041] reject, hit@8 +0.007 [+0.002, +0.013]
(Holm p=0.050) not rejected. **Reading:** dense retrieval beats
lexical on open corpus (unlike leakage-saturated RGB pools, §3); RRF proxy adds
nothing over EMB alone here; cross-encoder rerank improves MRR/Hit@1 again —
consistent with corrected RGB, opposite the pre-fix artifact.

## Cross-cutting threats to validity

1. **Proxies ≠ pipeline (partially closed 2026-12-12).** Gate-3-lite pilots (§10–11) run the real
   pipeline end-to-end at identical budgets, but at pilot scale (n=27 fixture, n=30 RAGTruth-QA,
   n=20 ALCE). Formal B1–B5/T-Full systems (Gate 3 complete), blind human evaluation (Gate 4 —
   kit + blinded sample ready, annotators pending), and served k=3/k=8 metrics + remaining
   ablations (Gate 5; reranker ablation done §10) have not run.
2. **Sampling frames.** RAGBench/TimeQA samples are first-N file-order slices, not seeded random
   draws; HaluEval every-5th inherits file ordering.
3. **Statistics to spec.** Bootstrap now B=10,000 (RGB rerun, RAGBench). Holm–Bonferroni applied
   2026-12-12 to stored paired-comparison families (reanalysis): HaluEval EMB-vs-LEX adj-p≈2e-45
   (SIG), RERANK-vs-EMB 0.31 (n.s.); RGB refine both adj-p≈0 (SIG; rerank−EMB positive
   post pair-order fix, §3), RGB fact EMB−LEX SIG, RERANK−EMB raw p=0.038 post-fix.
   Full Gate 5 application on system outputs remains.
4. **Provenance debt.** TimeQA/FEVER/HotpotQA mirrors and RAGBench/RGB licences unverified;
   FreshQA canonical sheet unconfirmed; generator cutoffs undocumented (no generators run yet).
5. **Transductive fits.** TF-IDF vectorizers fit on evaluated pools/texts (RGB, HaluEval) — mild
   IDF leakage, disclosed here and in experiment notes.

## Claim → evidence map (current)

| Claim (H1–H3 family) | Evidence today |
|---|---|
| Claim-targeted verification improves factual precision | **None** (untested hypothesis) |
| Temporal/provenance constraints improve wrong-version detection | **None** (untested hypothesis) |
| Relevance proxies suffice for hallucination filtering | Unresolved in general. HaluEval paired accuracy and the as-run RAGTruth/RAGBench polarity are sample-specific. |
| Cross-encoder rerank after EMB helps ranking | **Supported within RGB pools post pair-order fix** (refine ΔMRR +0.096 [+0.069, +0.123] SIG; fact +0.062 [+0.004, +0.121], p=0.038) — pool-conditional |
| Dense EMB beats LEX on open corpus; RRF proxy fusion helps | EMB>LEX **supported** E1 (hit@8 +0.031 SIG); HYBRID≈EMB n.s. — RRF proxy adds nothing over EMB alone (§13) |
| Reranker improves end-to-end fixture answers | **No effect at pilot scale** (identical keyword-hit, 0 discordant pairs; +54% median latency) §10 |
| TrustRAG (3B local) beats original RAGTruth responses on support | **Not supported at pilot scale** (completed-only 0.224 vs 0.144 unsupported, n=12) §11 |

## Appendix — branch protection (APPLIED 2026-12-12)

Applied via `gh api -X PUT .../branches/feature/trustrag-refined/protection` with a typed JSON
payload (the `-f` form sends strings and is rejected with 422): strict up-to-date requirement,
required contexts `CI Gate`, `Backend — Lint`, `Backend — Tests`, `Frontend — Lint & Tests`
(em dashes literal, from `.github/workflows/ci.yml` job names), `enforce_admins=false`,
no PR-review requirement, force-pushes/deletions disallowed. Verified by re-GET. Because
`enforce_admins=false`, the repo owner can always bypass or remove it via the same API if a
check name ever drifts.
