# E2/E3 runbook — official scoring protocols (verified 2026-12-13)

> **Codex · R02 · 2026-12-16.** E3 correction applies throughout. Gold character offsets index the original RAGTruth response only. New B2 and T-Full outputs require fresh labels for each answer or [explicit proxies](../../../experiments/scripts/e3_scoped_scoring.py#L12). Missing B2 verdicts cannot count as zero errors. Proposed sample sizes need source-level checks. [D-017 and D-028](../agent-handoff/decision-log.md) remain in force.

> **SUPERSEDED 2026-12-13 (user decision): no cloud execution.** Official
> T5-XXL AutoAIS scoring is not run; evaluation is local-only on scoped
> subsets with labelled proxies (`LOCAL-SCOPED-EVAL-PLAN.md`). This file is
> retained as the protocol reference explaining why official P/R is future
> work, not a scoped result.

> **Status:** preparation only. E2/E3 remain blocked on the compute decision
> (16 GB+ Apple Silicon OR verified cloud generator + decoupled verifier).
> Sources fetched 2026-12-13: `princeton-nlp/ALCE` repo (`eval.py`, README),
> RAGTruth paper (arXiv:2401.00396) span-level definition. Numbers below are
> protocol facts, not TrustRAG results.

## E2 — ALCE official citation precision/recall

Official scorer: `princeton-nlp/ALCE/eval.py` (EMNLP 2023). Citation quality =
**AutoAIS** (`compute_autoais`): each output sentence (NLTK tokenized) checked
against the **joint cited passages** (`[n]` citations parsed from text) with the
TRUE entailment model; precision additionally checks each cited passage is
necessary (leave-one-out). Reported as `citation_rec` / `citation_prec` (×100).

- Entailment model: **`google/t5-xxl-true-nli-mixture`**, loaded
  `torch_dtype=bfloat16, device_map="auto"` — an 11B-parameter T5-XXL.
  **Compute implication: ~22 GB+ bf16 weights alone; does not fit this 8 GB
  host or a 16 GB machine alongside a generator.** Running it quantized or via
  a smaller NLI surrogate is a *deviation* and must be labelled as a proxy,
  never as official ALCE P/R (the pilot proxy in EVAL_REPORT §9 already did
  this correctly).
- QA correctness (ASQA `--qa`): `gaotianyu1350/roberta-large-squad`,
  `device=0` hardcoded — GPU assumed. MAUVE featurizer `gpt2-large`, `device_id=0`.
- Input contract: JSON `{"data": [ {question, output, answer | annotations[2],
  docs: [{title, text}], qa_pairs, claims} ]}`. Commands:
  ASQA `eval.py --f F --citations --qa --mauve`; QAMPARI `--citations`
  (filename must contain `qampari`); ELI5 `--citations --claims_nli --mauve`.
- Output text is truncated at first newline and citations stripped for
  non-AutoAIS metrics; `--at_most_citations` (default none in code path;
  paper uses 3) caps precision checks.

### TrustRAG → ALCE adapter (to build when compute is approved)

Map each frozen arm output (raw JSONL from `run_experiment.py`) to an ALCE
item: `question` = query; `output` = delivered answer **with `[n]` citations**
(TrustRAG claim/evidence structure must be rendered to bracket citations over
the served-context list, evidence order frozen); `docs` = served contexts in
citation order as `{title, text}`; ASQA `qa_pairs`/`annotations` from the
dataset record. Any arm whose output cannot be citation-rendered identically
(B1 raw LLM text) gets post-hoc citation or is scored with AutoAIS recall-only
— pre-register which, before running.

## E3 — RAGTruth span-level scoring (official definition)

Paper (arXiv:2401.00396, ACL 2024): span-level detection = char-level overlap
between predicted hallucinated span and human-labelled span; report
**precision / recall / F1 at character level** (per task: QA / data-to-text /
summarization). Response-level binary (non-empty gold spans = hallucinated)
is the secondary view.

### Historical mapping withdrawn for new generations

- Predicted spans: character ranges of sentences our pipeline flags
  unsupported (claim-verdict spans from the frozen arm outputs), offsets from
  the same sentence splitter used in `experiments/scripts/_common.py`.
- Gold spans: RAGTruth `labels` char ranges with `label_type` kept;
  conflict-vs-baseless recall reported separately (as in detector harness).
- n=500 QA test items, identical budgets; completed% reported beside rates;
  paired bootstrap on per-item char-F1.

## Decision needed from user

E2 official scorer needs a ≥24 GB-class GPU (cloud) or a labelled quantized
surrogate on 16 GB+. E3 needs only the generator/verifier compute. Recommended
order once approved: E3 first (cheaper, no 11B scorer), E2 with cloud TRUE
scoring or declared surrogate.
