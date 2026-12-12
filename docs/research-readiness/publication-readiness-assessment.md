# TrustRAG — Publication Readiness Assessment

> **Date:** 2026-12-12 · **Current draft:** `docs/research-paper/main.tex`
> (8 pp. A4, LNCS-flavoured styling — styling ≠ venue fit).

## 1. Recommended framing

**Lead with the measurement paper** (package title #2):
*"When Relevance Is Not Support: Detector Proxies vs Entailment Verification in
Local RAG."* It is the only claim with large-n recalculable evidence
(RAGTruth 19,999 sentences AUROC 0.294 as-run; HaluEval below-chance;
RAGBench degenerate TN=1; RGB pool leakage) plus the abstention-scoring trap
(RAGTruth-QA all-items vs completed-only reversal). Novelty = audit/protocol
(as-run primacy, polarity/degeneracy checks) aligned with — not claiming to
discover — RAGAS-critique (arXiv:2407.12873) and LLM-judge-bias literature.

**System framing** (title #1: claim-targeted verification + temporal/provenance)
only if E2+E5 succeed. Against Ge et al. EMNLP-2026 (metadata-governed routing),
temporal/provenance alone is not a headline; the defensible system differentiators
are post-generation NLI + SHA-256 served-chunk audit + never-re-search-CONTRADICTED
+ hard-budget abstention — each needs its E6 ablation to be a claim.

## 2. Research questions & hypotheses (pre-register)

- **RQ1 (measurement, answerable now):** Do relevance proxies function as support
  detectors? → *Answered: no (inverted/degenerate/below-chance).* 
- **RQ2/H1:** Does claim-targeted verification improve factual/citation precision
  over hybrid+rerank (B2) at matched coverage? → *Untested. E2+E5.*
- **RQ3/H2:** Do temporal/provenance constraints reduce wrong-version answers? →
  *Untested. E4 (WikiContradict now runnable + TimeQA + internal corpus).*
- **RQ4/H3:** Does budgeted recovery recover initially-failing answers at
  acceptable cost? → *Untested (0-leg killed). E6f.*

## 3. Required structure, tables, figures

1. Intro (relevance≠support preview) · 2. Related work (RAGTruth/ALCE/Self-RAG/
CRAG-2026/RGB/WikiContradict/SAFE/FAVA/FIRE + Ge/Zhou/Fan TrustRAG collisions) ·
3. System (8-stage pipeline, decoupled-*invoked* verifier wording, SHA/temporal
audits with self-referential limits stated) · 4. Detector-proxy study (as-run
primary) · 5. Identical-budget results (E2/E3/E4 with CIs/Holm/effect sizes) ·
6. Human eval (E5, κ) · 7. Ablations+cost (E6/E7) · 8. Threats/limitations/ethics ·
9. Reproducibility (manifests, raw artifacts, seeds, prompt/weight hashes).

**Tables:** datasets+licences · B1–B5/T-Full definitions · E1 retrieval ·
E2 citation/atomic (completed% beside every rate) · E4 abstention/temporal ·
E5 human (κ per dimension) · E6 ablations · E7 cost.
**Figures:** pipeline diagram (exists) · AUARC curves with tie caveat (exists,
label self-referential confidence) · risk-coverage at matched coverage ·
cost-vs-quality scatter. No figure without artifact source.

## 4. Threats to validity (state, don't hide)

Pilot sizes · 1–3B local generators · convenience→seeded sampling transition ·
detector-as-judge limits (incl. own verifier circularity) · single-host 8 GB
measurement · mirror provenance/licences · transductive TF-IDF · abstention-artifact
scoring · same-model verifier default. Ethics: local-first privacy posture is a
strength; abstention behaviour + annotator welfare/compensation for E5 must be
documented; FEVER-mirror dual licence (CC-BY-SA/GPL) constrains redistribution.

## 5. Venue feasibility (honest, no prestige chasing)

| Route | Feasible when | Blockers today |
|---|---|---|
| **Workshop short / measurement / negative-results / demo** | After P0 claim fixes + E0/E1 + WikiContradict run (E4-lite) | Wrong WikiContradict/CRAG record, fictional IDs, cache claims — all P0-fixable in days |
| **Findings / main conference (ACL/EMNLP/NAACL)** | After E2 (Holm-sig. citation/atomic gain vs B2) + E5 (κ≥0.75, n≥200) + E4 temporal + full reproducibility | Months: compute decision (16 GB+/cloud) + annotators. Do not submit system framing before this exists. |
| **Journal** | Same evidence bar as main conf; current LNCS draft is a stylesheet, not a submission | Same as above |

CFP dates/deadlines are **not asserted here** (not verified this pass — check
venue sites at submission time; inventing dates would violate the evidence rule).

## 6. What would justify "publication-ready" (all required)

1. P0 fixes merged (claims, IDs, caches, integrity UNVERIFIED, literature record).
2. E0 exit: one-command arms, prompt+weight hashes, seeded splits, clean freeze.
3. E2 primary endpoint met or null honestly reported; E1/E4 tables complete.
4. E5 human eval n≥200, κ≥0.75/dimension, adjudication log released.
5. E6 ablations + E7 cost reported (nulls as nulls); Holm artifacts preserved.
6. Independent re-run: a second person/host reproduces headline numbers from
   manifests + raw predictions within tolerance.
7. Release package versioned at submission commit; licences/provenance clean.

**Current verdict: NOT READY for main-track submission; workshop/measurement
route reachable after P0 + E0/E1/E4-lite. See `implementation-sequence.md`.**
