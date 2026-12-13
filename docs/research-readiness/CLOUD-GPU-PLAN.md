# Cloud GPU plan — E2/E3 scoped (approved 2026-12-13, user-provisioned)

> **Scope decision (user):** datasets are large; evaluate a **small labelled
> subset** instead of the full pre-registered n. Subsets below are *scoped
> pilots* — the full n=400 (E2) / n=500 (E3) registrations in
> `benchmark-and-experiment-design.md` remain contingent and are NOT silently
> replaced. Detectable effects shrink accordingly (stated per phase).
> GPU prices fetched 2026-12-13 (RunPod/Lambda public pages via aggregators);
> re-check at provisioning time.

## Architecture (why only the scorer needs a GPU)

- **Generator (all arms identical):** Gemini API — already wired
  (`llm_provider=gemini`, model `gemini-4-hydrogen` in
  `apps/api/config/models.yaml`, IDs verified against official Google docs
  2026-12-12, P0-2). Temp/budgets from models.yaml, identical per arm.
- **Verifier:** local ONNX NLI (two-step path) — a *different model* from the
  generator, satisfying the design requirement. **Scoped deviation:**
  T-Full runs with `FUSED_DECOMPOSE_VERIFY=0` (fused LLM decompose+verify
  would reuse the generator as its own verifier); T-Full = B3 +
  claim-targeted retrieval + recovery(2) + temporal. Labelled in all outputs.
- **Scorer (rented GPU, hours not days):** official ALCE AutoAIS =
  `google/t5-xxl-true-nli-mixture` bf16 (~22 GB weights). Instance:
  **A100 40GB** — RunPod from ~$1.00/hr (community) / Lambda $1.99/GPU-hr
  (official page, 2026-12-13). RTX 4090 24GB ($0.34–0.89/hr) is too tight for
  22 GB weights + activations. Budget: **$20 cap** covers est. 1–3 h scoring
  for 480 items + download/egress slack (planning estimate, not a quote).

## E2-scoped — ASQA n=120 × {B1, B2, B3, T-Full}

- Seeded sample (seed 42) of ALCE ASQA; top-10 docs fixed per item (official
  retrieval file), ingested per item into a fresh KB (gate3 pattern) or one
  KB with per-item doc sets — freeze the choice in the run manifest before
  generation; identical chunker/index/budgets across arms (arm presets in
  `experiments/scripts/run_experiment.py`, server env per arm, restarted).
- Runner already persists answer/claims/segment provenance (`bbfa31a`).
  Convert per arm: `experiments/scripts/alce_adapter.py` → ALCE `{"data":[...]}`.
- Score on rented GPU: clone `princeton-nlp/ALCE`, install
  torch/transformers/nltk/rouge-score; run
  `eval.py --f <arm>.json --citations --qa --at_most_citations 3`.
  `--mauve` skipped in scoped run (extra gpt2-large download; labelled
  deviation, fluency not a primary endpoint here). Download `.score` files,
  terminate instance.
- Analysis: citation P/R/F1 per arm + completed% beside rates; paired
  bootstrap + Holm T-Full vs B2 (primary), AUARC matched-coverage.
  n=120/arm detects Δ≳0.13 (80% power, discordance-dependent) — smaller
  effects will read as inconclusive, which is itself reported honestly.

## E3-scoped — RAGTruth QA n=150, redefined (design catch)

The design doc's "generate then official Span-F1 vs human labels" is **not
directly executable**: RAGTruth gold spans index the *original* dataset
responses, not TrustRAG's new generations. Scoped replacement (labelled
proxy, pre-registered here):
- Generate B2 vs T-Full answers over RAGTruth QA source passages (n=150
  seeded test items; per-item KB).
- Gold sentence labels: TRUE entailment (same rented GPU) of each generated
  sentence vs its source sentences.
- Endpoint: pipeline-state vs TRUE agreement — sentence-level P/R/F1 for
  "unsupported" + AUROC of pipeline support score vs TRUE. Char-level
  Span-F1 vs human labels remains only for the *detector* harness on
  original responses (already run; `ragtruth_detection.py`).

## Provisioning checklist (user actions marked)

1. [USER] Create/fund RunPod (or Lambda) account; launch A100 40GB,
   PyTorch image, ≥50 GB disk (TRUE download ~22 GB + torch env).
2. [USER] Give the agent SSH/`runpodctl` access ONLY when ready to score;
   upload adapter outputs + ALCE data item file only (no `.env`, no repo
   secrets — scorer needs nothing else).
3. Score all arms, fetch `.score` JSONs, terminate instance same session.
4. Generation (local, Gemini API) runs before/parallel: est. 480 items ×
   ~20 s ≈ 2.5–3 h wall sequential; API spend is small (planning estimate).

## Risks / honest labels

- Scoped n underpowered for small effects — report CIs, not just p.
- TRUE on rented GPU is official-scorer-exact only if bf16 + official
  `eval.py` path; any quantization = labelled surrogate.
- Gemini generator ≠ local-MLX pilots: E2-scoped results do not transfer
  numerically to fixture/MLX numbers; arms compared within-run only.
