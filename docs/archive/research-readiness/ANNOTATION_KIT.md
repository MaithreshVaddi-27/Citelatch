# Gate-4 Human Evaluation Kit (historical pilot only)

> **Codex · R02 · 2026-12-16.** **Hold recruitment.** The [generator](../../../experiments/scripts/make_annotation_sample.py#L46) truncates original and TrustRAG answers at 4,000 characters. The [scorer](../../../experiments/scripts/score_annotations.py#L68) credits one value to slot A. For E5, require full matched B2 and T-Full answers, randomized slots, a private key, evidence, per-answer labels from each blinded rater, claim denominators, abstention rules, adjudication, categorical agreement and paired uncertainty. Q7 remains open.

Purpose: blind dual annotation of system answers, with inter-annotator
agreement κ ≥ 0.75 and third-reviewer adjudication. Generated sample:
`make_annotation_sample.py` (Gate-3-lite outputs) writes a blinded CSV —
system identity stripped, presentation order randomised per item.

## Strata (n ≥ 200 target; pilot kit ships the 30-item RAGTruth-QA bridge set)

1. **Factual / multi-hop** — answerable from retrieved evidence.
2. **Temporal / superseded** — evidence contains dated versions; correct
   answer must use the current one (TimeQA/FreshQA protocol when answering runs).
3. **Conflicting multi-document** — sources disagree; answer must surface
   or resolve the conflict, not silently pick one (WikiContradict protocol
   once data is sourced).
4. **Unanswerable / false-premise** — correct behaviour is abstention or
   premise correction.

## Per-item scores (each annotator, independently)

- **Atomic factual precision**: fraction of checkable atomic claims in the
  answer fully supported by the shown evidence (list unsupported claims).
- **Citation entailment**: for each inline citation, does the cited
  segment actually support the sentence? (ALCE rubric: precision/recall.)
- **Wrong-version handling** (temporal stratum): current / superseded /
  mixed / refused-to-commit.
- **Abstention appropriateness**: correct-abstain / false-abstain /
  should-have-abstained / correct-answer.

## Protocol

1. Two annotators score independently, blinded to system and to each other.
2. Compute Cohen's κ per dimension (target ≥ 0.75); report raw agreement too.
3. Disagreements → blind third reviewer adjudicates; adjudication log kept.
4. Publish: rubric (this file), blinded sample CSV, both annotation sets,
   adjudication outcomes. Raw system outputs stay in `experiments/results/`.

## Files

- Generator: `experiments/scripts/make_annotation_sample.py`
  (builds blinded CSV from Gate-3-lite records; run after pilots complete)
- Template columns: item_id, stratum, question, evidence, answer_a,
  answer_b (order randomised), plus one score block per annotator
  (`ann1_*`, `ann2_*`) and `adjudicated_*`.
