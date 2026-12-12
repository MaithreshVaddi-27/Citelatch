# TrustRAG — Publication Package (2026-12-12)

> Working toward 80–90% publication-ready. This document is the single
> launchpad: gate status, paper outline, verified references, experiment
> inventory, and the exact remaining blockers. Numbers live in
> `EVAL_REPORT_PER_DATASET_2026-12-12.md` and `experiments/results/` — this
> file never restates a number it does not cite to an artifact.

## Title / naming (collision warning)

"TrustRAG" is already published (verified via OpenAlex 2026-12-12):
arXiv 2025 *TrustRAG: Enhancing Robustness and Trustworthiness in
Retrieval-Augmented Generation*; arXiv 2025 *TrustRAG: An Information
Assistant with Retrieval Augmented Generation*; EMNLP-source 2026
*TrustRAG: Metadata-Governed RAG for Compliance-Oriented Question
Answering*. A submission must cite and differentiate from all three, or
rename the contribution. Working title candidates (system keeps the repo
name; paper differentiates):

1. "Claim-Targeted Verification with Temporal and Provenance Constraints
   for Local-First RAG" (recommended — names the mechanism, not the brand)
2. "When Relevance Is Not Support: Detector Proxies vs Entailment
   Verification in Local RAG" (measurement-paper framing — currently the
   strongest evidenced angle)

## Gate status (honest, 2026-12-12)

| Gate | Status | Evidence / remaining |
|---|---|---|
| 1 Engineering & evaluator integrity | **Complete** | 1009 backend + 112 frontend tests, lint/mypy gates green; provenance/decoupled-verifier wiring |
| 2 Benchmarks, splits & leakage | **Partial→advanced** | Dataset freeze manifest (33 files SHA-256); mirror licences identified via HF metadata 2026-12-12 — `hugosousa/TimeQA` bsd-3-clause-clear, `copenlu/fever_gold_evidence` cc-by-sa-3.0+gpl-3.0 (dual — redistribution constraint), `lucadiliello/hotpotqa` **no licence tag**; content provenance vs official releases still unaudited. WikiContradict identity verified, data unlocated |
| 3 Identical-budget baselines | **Pilot complete, full NOT RUN** | Gate-3-lite: 27-query fixture pilot ×4 legs (gemma3:1b historical, llama.cpp LFM2.5, MLX Llama-3.2-3B, MLX+reranker ablation) + RAGTruth-QA n=30 + ALCE ASQA n=20 generation pilots. Still missing: formal B1–B5/T-Full systems at scale, ≥3B decoupled verifier at scale, frontier generator leg |
| 4 Human evaluation | **Kit + sample ready, NOT RUN** | `ANNOTATION_KIT.md`, blinded 30-item sample generated from RAGTruth-QA records, κ scorer (`score_annotations.py`). Needs 2 annotators + adjudicator (human task, cannot be faked) |
| 5 Metrics/ablations/stats | **Partial→advanced** | Holm–Bonferroni; bootstrap B=10,000; AUARC on pilot outputs (MLX risk 0.016); reranker ablation (null effect, +54% latency); served-k hit@3=hit@8=1.0 all legs (fixture saturated, `served-k.json`). Missing: recovery sweep 0/1 (0-leg killed 9/27 at teardown, excluded; toggle ready), Span F1, official ALCE P/R at scale |
| 6 Reproducibility package | **Partial→advanced** | Clean-tree freeze manifest + dataset freeze manifest; raw predictions preserved per experiment. Remaining: re-freeze at submission commit, versioned release directory |

## Paper outline (measurement + system hybrid)

1. **Intro**: RAG answers fail silently; relevance ≠ support (preview the
   HaluEval anti-correlation + RAGTruth/RAGBench polarity findings — our
   strongest, fully-recalculable results).
2. **Related work**: RAG hallucination detection (RAGTruth), citation
   generation (ALCE), self-critique (Self-RAG), corrective retrieval
   (CRAG), robustness benchmarks (RGB, WikiContradict), prior TrustRAG
   systems (name collision, differentiation).
3. **System**: 8-stage pipeline (route → hybrid retrieve → generate →
   decompose → NLI verify → SHA-256/temporal audit → bounded recovery →
   answer/abstain); local-first providers (MLX/llama.cpp/Ollama);
   decoupled verifier; provenance accounting.
4. **Detector-proxy study** (the evidence we have): relevance proxies are
   inverted/degenerate detectors (RAGTruth AUROC 0.294 as-run; RAGBench
   AUROC 0.307 as-run; HaluEval below chance) — methodology cautionary tale.
5. **Identical-budget pilot**: fixture-corpus systems comparison across
   four local provider/model legs; retrieval vs end-to-end gap;
   abstention behaviour by query class; latency/cost.
6. **RAGTruth-QA generation pilot**: TrustRAG answers vs original model
   responses under a frozen external detector (paired, exploratory direction).
7. **Threats to validity**: pilot sizes, 1–3B local models, convenience
   samples, detector-as-judge limits, single-host measurement.
8. **Limitations & ethics**: local-first privacy posture; abstention
   behaviour; no human evaluation yet (explicit).
9. **Reproducibility**: freeze manifests (code + datasets), raw artifacts
   inventory, seeds/config snapshots per run.

Explicit non-claims: no unconditional superiority over Self-RAG/CRAG;
no Span-F1/ALCE numbers until run; inverted-score results labelled
exploratory everywhere.

## Verified references (checked 2026-12-12 via OpenAlex/arXiv APIs)

- Niu et al., *RAGTruth: A Hallucination Corpus for Developing
  Trustworthy Retrieval-Augmented Generation*, ACL 2024.
  DOI 10.18653/v1/2024.acl-long.585
- Gao et al., *Enabling Large Language Models to Generate Text with
  Citations* (ALCE), EMNLP 2023. DOI 10.18653/v1/2023.emnlp-main.398
- Asai et al., *Self-RAG: Learning to Retrieve, Generate, and Critique
  through Self-Reflection*, ICLR 2024. arXiv:2310.11511
- Yan et al., *Corrective Retrieval Augmented Generation*, 2024.
  arXiv:2401.15884
- Chen et al., *Benchmarking Large Language Models in
  Retrieval-Augmented Generation* (RGB), AAAI 2024.
  DOI 10.1609/aaai.v38i16.29728
- *WikiContradict: A Benchmark for Evaluating LLMs on Real-World
  Knowledge Conflicts from Wikipedia*, NeurIPS 2024 Datasets &
  Benchmarks Track. arXiv:2406.13805, DOI 10.52202/079017-3481
- Prior "TrustRAG" systems (name collision — cite & differentiate):
  arXiv 2025 *TrustRAG: Enhancing Robustness and Trustworthiness in
  Retrieval-Augmented Generation*; arXiv 2025 *TrustRAG: An Information
  Assistant with Retrieval Augmented Generation*; EMNLP-source 2026
  *TrustRAG: Metadata-Governed RAG for Compliance-Oriented Question
  Answering* (all via OpenAlex, 2026-12-12)

## Artifact inventory (reproducibility)

- Code freeze: `experiments/results/freeze-manifest.json` (re-freeze at submission)
- Dataset freeze: `experiments/results/dataset-freeze-manifest.json`
- Proxies: `experiments/results/{ragtruth,halueval,rgb,ragbench}/`
- Gate-3 pilots: `experiments/results/gate3-lite/` (per-config runner artifacts,
  `summary.json`, `served-k.json`, `ragtruth-qa-summary.json` + records JSONL)
- Paper: `docs/research-paper/main.tex` → `TrustRAG_Research_Paper.pdf`
  (10 pp. LNCS journal format, updated 2026-12-12; Dec-8 version preserved
  locally as `..._2026-12-08_superseded.pdf`, untracked);
  remaining work: `docs/research-paper/REMAINING_WORK.md`
- Eval report: `docs/research-readiness/EVAL_REPORT_PER_DATASET_2026-12-12.md`

## Remaining blockers to submission (in order)

1. Gate 4 human annotation (needs people; kit + blinded sample + κ scorer ready).
2. Full Gate 3: formal B1–B5 + T-Full at identical budgets with ≥3B generator.
3. Official ALCE P/R at scale (pilot proxy done); WikiContradict data sourcing (author contact).
4. Mirror content-provenance audits vs official releases (licences now identified; FEVER mirror dual GPL/CC-BY-SA constrains redistribution; HotpotQA mirror untagged).
5. Submission-commit re-freeze + versioned release directory.
