# TrustRAG — Complete Evaluation Report Per Dataset (2026-12-12)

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
| FEVER / HotpotQA / NQ-open | 100-row mirror samples | — | **NOT RUN** (sanity only) |
| WikiContradict | Identity verified (NeurIPS 2024); data not located | — | **BLOCKED** — formally excluded until sourced |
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
- **Measured:**

  | Subset | Method | Recall@1 | MRR |
  |---|---|---|---|
  | refine (n=300) | LEX | 1.0000 | 1.0000 |
  | | EMB | 0.7800 | 0.8686 |
  | | EMB+RERANK | 0.6700 | 0.7960 |
  | fact (n=100) | LEX | 1.0000 | 1.0000 |
  | | EMB | 0.6300 | 0.7573 |
  | | EMB+RERANK | 0.5900 | 0.7298 |

  Paired ΔMRR: refine EMB−LEX −0.131 [−0.160, −0.103]; RERANK−EMB −0.073 [−0.104, −0.040] (significant).
  Fact EMB−LEX −0.243 [−0.308, −0.181]; RERANK−EMB −0.028 [−0.097, +0.042], p=0.45 n.s.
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

## 5. ALCE — citation evaluation (NOT RUN)

- **Provenance/licence:** MIT tar (451,297,280 B) downloaded+extracted. Per retrieval file:
  ASQA 948, QAMPARI 1,000, ELI5 1,000 (three retrievers + oracle variants).
- **Design (planned):** generation + citation entailment judged by a non-generator model;
  Citation Precision/Recall per ALCE rubric.
- **Status:** data frozen, experiment NOT RUN — no generator stack executed for it. Gate 2/5 item.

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

## 9. WikiContradict (BLOCKED / excluded — identity verified 2026-12-12)

Paper verified via OpenAlex: *WikiContradict: A Benchmark for Evaluating LLMs on Real-World
Knowledge Conflicts from Wikipedia*, NeurIPS 2024 Datasets & Benchmarks Track,
arXiv:2406.13805, DOI 10.52202/079017-3481. 253 instances + 55 human-eval subset design.
Data still unlocated after: GitHub repository search (0 repos), Hugging Face datasets API
(empty), arXiv abs page (no data links), NeurIPS proceedings fetch (timed out in audit env).
Formally excluded from current claims; next step is the paper's data-availability statement /
author contact (P1). Conflict-detection claims must not cite it until sourced.

## 10. Internal fixture — `baseline_v1.jsonl` (27 queries)

Regression-smoke corpus under `apps/api/tests/eval/datasets/`. Internal unit/regression use only;
**never cite as benchmark evidence** (Gate 1 rule).

---

## Cross-cutting threats to validity

1. **Proxies ≠ pipeline.** Every DONE item measures a relevance/detector proxy over given texts.
   B1–B5/T-Full identical-budget generation (Gate 3), blind human evaluation (Gate 4), and served
   k=3/k=8 metrics + 5 remaining ablations (Gate 5) have not run.
2. **Sampling frames.** RAGBench/TimeQA samples are first-N file-order slices, not seeded random
   draws; HaluEval every-5th inherits file ordering.
3. **Statistics to spec.** Bootstrap now B=10,000 (RGB rerun, RAGBench). Holm–Bonferroni applied
   2026-12-12 to stored paired-comparison families (reanalysis): HaluEval EMB-vs-LEX adj-p≈2e-45
   (SIG), RERANK-vs-EMB 0.31 (n.s.); RGB refine both adj-p≈0 (SIG), RGB fact EMB−LEX SIG,
   RERANK−EMB 0.45 (n.s.). No conclusion changes. Full Gate 5 application on system outputs remains.
4. **Provenance debt.** TimeQA/FEVER/HotpotQA mirrors and RAGBench/RGB licences unverified;
   FreshQA canonical sheet unconfirmed; generator cutoffs undocumented (no generators run yet).
5. **Transductive fits.** TF-IDF vectorizers fit on evaluated pools/texts (RGB, HaluEval) — mild
   IDF leakage, disclosed here and in experiment notes.

## Claim → evidence map (current)

| Claim (H1–H3 family) | Evidence today |
|---|---|
| Claim-targeted verification improves factual precision | **None** (untested hypothesis) |
| Temporal/provenance constraints improve wrong-version detection | **None** (untested hypothesis) |
| Relevance proxies suffice for hallucination filtering | **Refuted** (HaluEval anti-correlation; RAGTruth polarity) |
| Cross-encoder rerank after EMB helps ranking | Refuted within RGB pools (refine significant harm; fact n.s.) — pool-conditional |

## Appendix — branch protection (APPLIED 2026-12-12)

Applied via `gh api -X PUT .../branches/feature/trustrag-refined/protection` with a typed JSON
payload (the `-f` form sends strings and is rejected with 422): strict up-to-date requirement,
required contexts `CI Gate`, `Backend — Lint`, `Backend — Tests`, `Frontend — Lint & Tests`
(em dashes literal, from `.github/workflows/ci.yml` job names), `enforce_admins=false`,
no PR-review requirement, force-pushes/deletions disallowed. Verified by re-GET. Because
`enforce_admins=false`, the repo owner can always bypass or remove it via the same API if a
check name ever drifts.
