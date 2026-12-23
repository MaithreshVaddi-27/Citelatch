# TrustRAG — Benchmark & Experiment Design (E0–E7)

> **Codex · R02 · 2026-12-16.** E3 correction applies throughout. Gold character offsets index the original RAGTruth response only. New B2 and T-Full outputs require fresh labels for each answer or [explicit proxies](../../../experiments/scripts/e3_scoped_scoring.py#L12). Missing B2 verdicts cannot count as zero errors. Proposed sample sizes need source-level checks. [D-017 and D-028](../agent-handoff/decision-log.md) remain in force.

> **Rule:** pre-register hypotheses, primary metric per experiment, Holm families,
> and dev-only threshold tuning **before** runs. Freeze splits/prompts/weights first.
> Claim scope decides the system set: **B1/B2/B3/T-Full is the minimum for H1**;
> B4 (Self-RAG)/B5 (CRAG) only if the paper claims empirical comparison to them —
> otherwise cite as related work. Do not run B4/B5 badly to tick boxes.
> Baselines (identical chunker `sliding_window 512/64`, `bge-small-en-v1.5` 384-d,
> Qdrant hybrid, temperature 0.0): **B1** vanilla hybrid k=3/k=8 · **B2** +reranker ·
> **B3** single-pass NLI, no re-retrieval/recovery · **B4** Self-RAG · **B5** CRAG ·
> **T-Full** full pipeline. (Definitions: `research-publication-checklist.md:38-47`.)

## E0 — Harness prerequisites (blocking; no n)

- **Build:** per-arm config switches (verification off/single-pass/claim-targeted;
  temporal off; recovery budget 0/1/2; verifier model) — none exist today;
  one-command runner emitting raw predictions JSONL + manifest.
- **Pin:** prompt SHA-256/version (`generation/prompt.py`, `verification/prompts.py`)
  + generator-weight hashes (MLX/GGUF/Ollama; today only ONNX pinned) + seed field
  in `config_snapshot`/freeze manifest. Temperature 0 mitigates but batching nondeterminism remains.
- **Splits:** replace first-N/sorted/every-5th with seeded-random draws (record seed).
  Confirm FreshQA canonical sheet; diff TimeQA/FEVER/HotpotQA mirrors vs official
  releases or replace; verify RAGBench/RGB licences (FEVER mirror dual CC-BY-SA/GPL
  constrains redistribution; HotpotQA mirror untagged) or formally exclude.
- **Acceptance:** any arm runs end-to-end from one command at a clean commit;
  manifest `dirty:false` with prompt+weight hashes; rejected legs preserved.

## E1 — Open-corpus retrieval (replaces RGB pools) · LOCAL-feasible

- **Data:** seeded n=1,000 (500 HotpotQA-dev + 500 MS MARCO/NQ-dev held-out),
  real BGE+Qdrant index. Arms: dense / hybrid / hybrid+rerank @k=3,8.
  Add a comparison-query slice to test router fan-out benefit.
- **Metrics:** Recall@k, Precision@k, Hit@k, MRR, nDCG@k from uncompressed ranks.
- **Acceptance:** positives from real index (no pool leakage); paired bootstrap
  B=10,000 ΔCIs + Holm per metric family; effect sizes reported.
  n=1,000 → ±~0.03 CI @p=0.5, detects ΔMRR≈0.02–0.03 paired.
- **Compute:** offline indexing+scoring only — runs on 8 GB M2 in hours.

## E2 — Generation factuality + citation, PRIMARY · needs compute decision

- **Data:** ALCE ASQA n=400 seeded + ELI5 n=400 seeded (Wilson ±0.05 @p=0.7;
  McNemar-powered for ≥65/35 splits @25% discordance). Top-10 docs fixed per item.
- **Systems:** B1/B2/B3/T-Full (+B4/B5 only if claimed), **same generator ≥3B**
  (local MLX or cloud), T-Full verifier **different model**, temp 0, identical
  chunker/index/budgets.
- **Metrics:** official ALCE Citation Precision/Recall with **non-generator** NLI
  scorer; short-answer accuracy; FActScore-style atomic precision. Score delivered
  answers **and** withheld drafts. Report completed% alongside (AUARC matched-coverage mandatory).
- **Acceptance (pre-registered):** T-Full vs B2 citation-F1 Δ>0, Holm-adj p<0.05,
  bootstrap CI excludes 0; atomic-precision Δ≥0.05; no coverage collapse.
- **Compute:** ~5+ h serial per 400×6 sweep locally *plus* per-item ingest.
  8 GB: one LLM server at a time; concurrent 3B gen + 3B verifier swaps.
  **Recommendation:** 16 GB+ Apple Silicon *or* cloud generator (Gemini path wired;
  verify model IDs first — see audit §5b fictional-ID finding) + local decoupled
  verifier; sequential unload/reload fallback. Pilot timings: MLX-3B terminal
  p50 6.1 s / p95 12.1 s (fixture); reranker p95 27.3 s.

## E3 — RAGTruth generation Span-F1 · needs compute decision

- **Data:** n=500 seeded test items stratified QA/Summ/Data2txt (~167 ea.).
- **Design:** generate B2 vs T-Full over source passages; span-overlap F1
  only with new human labels for each generated response; threshold from train only. No polarity post-hoc fixes as primary.
- **Acceptance:** Span-F1 + sentence AUROC/P/R with CIs per task type; direction
  correct by construction.

## E4 — Abstention / temporal / conflict / adversarial · mostly LOCAL

- **Data:** [WikiContradict](EVAL_REPORT_PER_DATASET_2026-12-12.md#9-wikicontradict-source-confirmed) (MIT, 253 questions, correcting the earlier 506-row figure); TimeQA seeded n=500 stratified
  easy/hard (official release); FreshQA canonical n=600; internal multi-version
  corpus n=200 (50 current/50 superseded/50 conflicting/50 unanswerable-false-premise,
  gold = verbatim evidence); security set n=200 (100 benign/100 injection across
  user/ingest/retrieved boundaries × en/hi/mixed).
- **Metrics:** unanswerable TPR, false-abstention FPR, answerable coverage, AUARC,
  wrong-version rate, attack success rate (injection obeyed / prompt leaked).
- **Acceptance (pre-register):** e.g. TPR≥0.80 (lower 95% CI ≥0.70), FPR≤0.20,
  wrong-version < B2 (Holm-adj paired p<0.05). WikiContradict: report conflict
  handling vs arbitrary-pick baseline; differentiate from Ge-2026 metadata routing.
- **Compute:** TimeQA/FreshQA answering needs generator (see E2); internal corpus
  + security scoring local-feasible once E0 switches land.

## E5 — Human evaluation (Gate 4) · pending Q7 and paired protocol

- **Design:** n=200 stratified (50 factual/multi-hop, 50 temporal, 50 conflicting,
  50 unanswerable) × B2 vs T-Full paired (400 judgments/set), blinded, randomised,
  2 independent annotators + blind adjudicator. Rubric: `ANNOTATION_KIT.md`
  (atomic precision, citation entailment, wrong-version handling, abstention appropriateness).
- **Acceptance:** Proposed Cohen's κ≥0.75 for categorical labels, numeric agreement for precision (+raw agreement); adjudication log
  published. **Human atomic-precision Δ = primary H1 endpoint.** LLM judges
  (incl. RAGAS) = secondary agreement analyses vs these labels only.
- **Note:** The [legacy kit](ANNOTATION_KIT.md) cannot estimate the paired difference. Redesign before recruitment.

## E6 — Ablations (single-factor, on E2-ASQA n=400 or frozen n≥300 subset)

(a) w/o decomposition · (b) w/o claim-targeted retrieval · (c) temporal off ·
(d) reranker off (pilot-negative; confirm at scale) · (e) coupled vs decoupled
verifier · (f) recovery 0/1/2.
**Acceptance:** each arm differs by exactly one factor; paired bootstrap + Holm
across family; nulls reported as nulls. (Tamper-injection for C2 integrity:
flip N chunk texts post-ingest, measure catch rate + FP — add as E6g.)

## E7 — Systems cost

n≥100 analyses/arm from E2 on idle host: accept/server/retrieval/generation/
verification ms (p50/p95), LLM calls/query, prompt+completion tokens/query, peak RSS.
**Acceptance:** I-08 stage split reported; T-Full overhead vs B2 quantified;
AUARC-vs-latency trade-off stated. No "free reliability" claim without it.

## Run order & compute summary

```
E0 (blocker) → E1 + E4-internal (local, cheap) → E2/E3/E6/E7 (16GB+ or cloud gen)
             → E5 only after Q7 protocol and recruitment approval
8GB M2 local:  E0, E1, proxies, fixture-scale pilots (~6s/query MLX-3B), offline scoring
External:      E2/E3 formal sweeps at n≥400, concurrent decoupled verifier, B4/B5 if claimed
```

Statistical protocol (all experiments): paired bootstrap B=10,000 seeded;
McNemar exact (<25 discordant) / χ²-corrected; Holm–Bonferroni per pre-registered
family **with output artifact preserved**; Wilson CIs for proportions; effect
sizes (Δ + odds ratio/Cohen's h); report n, discordant counts, and completed%
with every rate. Library exists: `apps/api/tests/eval/statistics.py` (unit-tested).
