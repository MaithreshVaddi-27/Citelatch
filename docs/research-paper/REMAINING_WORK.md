# Remaining work to publication (2026-12-12)

Paper updated: `main.tex` → `TrustRAG_Research_Paper.pdf` (10 pp. LNCS
journal/conference format with TikZ architecture figure, full system
sections, 3 tables). Previous Dec-8 PDF preserved as
`TrustRAG_Research_Paper_2026-12-08_superseded.pdf` (also in git history).
All pilot servers stopped at user request (Mongo/MLX/API/Vite/runner down,
verified); the recovery-off ablation was killed at 9/27 and is excluded.

## Blockers, in order

1. **Gate 4 — human evaluation (needs people, cannot be automated).**
   Kit + blinded 30-item sample + Cohen-κ scorer ready
   (`docs/research-readiness/ANNOTATION_KIT.md`,
   `experiments/scripts/score_annotations.py`). Needs 2 annotators +
   adjudicator; target n≥200, κ≥0.75.
2. **Gate 3 full — formal B1–B5/T-Full identical-budget systems at scale**
   with ≥3B generator, decoupled verifier, and a frontier leg. Pilots only:
   fixture n=27 ×4 legs, RAGTruth-QA n=30, ALCE n=20.
3. **Recovery ablation rerun** — 0 and 1 attempts vs default 2
   (`RECOVERY_MAX_ATTEMPTS` toggle ready; ~10 min/leg with servers up).
   0-attempt leg killed at 9/27 on teardown 2026-12-12; no results claimed.
4. **Official ALCE P/R at scale** — entailment scorer; pilot used a labelled
   proxy (unsupported 0.629, alias hit 0.118), not official scores.
5. **Span-F1-style scoring** (Gate 5) on system outputs.
6. **WikiContradict data** — identity verified (NeurIPS 2024, arXiv:2406.13805);
   data unlocated (GitHub/HF/arXiv checked). Next: author contact.
7. **Mirror provenance audits** — licences identified (TimeQA bsd-3-clause-clear;
   FEVER mirror cc-by-sa-3.0+gpl-3.0 dual; HotpotQA mirror untagged);
   content diffs vs official releases unaudited. FreshQA canonical sheet
   unconfirmed.
8. **Submission mechanics** — re-freeze manifests at submission commit,
   versioned release directory, venue template (workshop first; main
   conference realistic only after 1–4), name-collision differentiation
   (three prior "TrustRAG" systems — already cited in paper).

## Done today (this update)

- Served-k metrics computed offline from saved contexts
  (`experiments/scripts/served_k_metrics.py` → `served-k.json`):
  hit@3 = hit@8 = 1.0 on all legs (fixture retrieval saturated).
- Paper rewritten with artifact-backed numbers only; as-run inverted
  detector results primary, corrections labelled exploratory; negative
  pilot results (reranker null, RAGTruth-QA completed-subset) reported.
