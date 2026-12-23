# TrustRAG — Research Novelty Assessment

> **Date:** 2026-12-12 · **Branch:** `feature/trustrag-refined` @ `22c0211`
> **Method:** code-verified claims (`deep-technical-audit.md`) vs established literature.
> Citations below were verified 2026-12-12 via OpenAlex/arXiv (see `PUBLICATION_PACKAGE_2026-12-12.md`);
> this pass spot-checked RAGTruth DOI `10.18653/v1/2024.acl-long.585` live (ACL 2024, Niu et al.).
> Web search was unavailable in this env (HTTP 402) — no citation is asserted beyond
> previously verified records. **No novelty claim below is marked VERIFIED unless its
> experiment ran.** That bar is the point of this document.

## 1. Contribution matrix

| # | Claimed contribution | Closest prior art | TrustRAG implementation (verified) | Actual difference | Evidence today | Gap |
|---|---|---|---|---|---|---|
| C1 | Claim-decomposed post-hoc verification (SUPPORTED/CONTRADICTED/NEUTRAL) | ALCE citation entailment (EMNLP 2023); FActScore-style atomic verification; Self-RAG self-critique (ICLR 2024, arXiv:2310.11511) | LLM-structured NLI, fused or two-step, batch+fallback+`UNCHECKED` honesty (`verdict.py`, `orchestrator.py`) | External verifier (no fine-tuning) + UNCHECKED≠NEUTRAL convention + targeted NEUTRAL re-retrieval | **None at pipeline level.** Proxies measure relevance detectors, not this verifier. Internal coverage numbers are self-judged (circular). | E2/E5 in `benchmark-and-experiment-design.md`: identical-budget B3 vs T-Full + blind human atomic precision. Until then: **hypothesis, not contribution.** |
| C2 | SHA-256 evidence-integrity audit gating support | Provenance/versioning in RAG systems; prior "TrustRAG" metadata-governed variant (EMNLP-source 2026) | Hash served chunk vs Mongo ingest hash; CORRUPTED blocks trust (`integrity.py`) | Cheap drift/tamper detection of the *store* | Mechanically verified; **zero experiments** inject tamper/drift to measure detection | Tamper-injection study (flip N chunk texts post-ingest, measure audit catch rate + false positives). Without it, C2 is engineering hygiene, not a research result. Also self-referential: cannot detect poisoned ingest. |
| C3 | Temporal-validity filtering + conflict exposure (no arbitrary pick) | WikiContradict (NeurIPS 2024 D&B, arXiv:2406.13805) conflicts; CRAG corrective retrieval (arXiv:2401.15884) | `effective_from/until` drop + router reference_time (`retriever.py:326-415`) | Precedence-by-metadata + abstain-on-unresolved-conflict | **None.** WikiContradict data unlocated; TimeQA/FreshQA not run; fixture temporal queries n=3 saturated | E4 multi-version corpus (wrong-version rate vs B2). Metadata must exist in corpus — ecological validity limited to well-governed KBs; state that scope. |
| C4 | Budgeted diagnosis-driven recovery (rewrite→re-retrieve→regenerate, ≤2) terminating in abstention | Self-RAG reflection tokens; CRAG trigger; generic agentic-RAG loops | Diagnosis taxonomy → strategy map, triple budgets, verdict snapshot/restore (`recovery.py`) | Per-claim-diagnosis (not single retrieval-quality score) + hard wall-clock/call caps | Pilot only: fixture n=27, recovery-off leg killed at 9/27 (excluded). No recovery success-rate at scale. | E6(f) recovery 0/1/2 sweep + E2. Report recovery success *and* wasted-call cost; a recovery that rarely fires or rarely succeeds is a negative result — publishable if honestly measured. |
| C5 | Hybrid retrieval (dense+sparse/IDF+RRF) + optional rerank | Standard hybrid RAG; RGB benchmark (AAAI 2024) | BGE-ONNX + Qdrant sparse IDF + RRF k=60 (`retriever.py`) | Torch-free ONNX deployment; deterministic router fan-out | RGB within-pool rerun: LEX perfect (pool leakage), EMB 0.78/0.63 R@1, rerank *harms* refine. Fixture recall saturated 1.0. | E1 open-corpus retrieval. **Do not claim retriever quality from RGB pools.** Router fan-out benefit unmeasured — needs comparison-query slice in E1. |
| C6 | Local-first reliability workbench (MLX/llama.cpp/Ollama, torch-free) | Local RAG stacks generally | Single-server tiering, lean/balanced caps (`models.yaml`) | Systems integration quality; honest 8 GB constraint reporting | Fixture pilot across 4 legs (MLX 3B best, but n=23, p=0.013 only vs weakest leg) | This is a **systems/demo contribution**, defensible at workshop/demo venues without superiority claims. |
| C7 | Detector-proxy measurement study (relevance ≠ support) | RAGTruth (ACL 2024), HaluEval, RAGBench/TRACe | Frozen-threshold proxies, as-run polarity preserved (`EVAL_REPORT...§1-4`) | — | **Strongest evidenced result in the repo.** RAGTruth as-run AUROC 0.294 (n=19,999), RAGBench 0.307 (TN=1), HaluEval EMB 0.378 < chance. Recalculable from raw artifacts. | This is currently the paper. Frame as measurement/methodology cautionary result; exploratory negated scores (0.706/0.693) must stay labelled exploratory. |

## 1b. Literature corrections (verified 2026-12-12, primary records)

These overturn statements in the current draft/package — fix before submission:

1. **WikiContradict data EXISTS.** arXiv:2406.13805 abstract links
   `https://ibm.biz/wikicontradict` → `huggingface.co/datasets/ibm/Wikipedia_contradict_benchmark`
   (IBM Research, MIT, 506 train rows). Prior "unlocated/BLOCKED" claim is false
   (HF name search missed it). Running it is a one-afternoon evaluation and the
   cheapest direct test of C3 — reviewers will ask why it wasn't run. Add to E4.
2. **CRAG 2026 is a different, stronger system.** Yan et al., *Findings of
   IJCNLP-AACL 2026*, DOI `10.18653/2026.findings-aacl.151` (pp.2991–3003):
   agent core orchestrating internal retrieval/web/keyword/semantic/LLM evaluators
   over 5 datasets — not the arXiv-v3 lightweight evaluator the draft describes.
   Related work must engage the 2026 version.
3. **Ge et al. EMNLP-2026 TrustRAG is the primary differentiation target**
   (DOI `10.18653/2026.emnlp-main.1533`, pp.35002–35020): metadata-governed
   admissibility (access/superseded/conflict) + deterministic refusal +
   conflict-preserving generation + AeroTrustBench + frontier eval. TrustRAG-this-repo's
   temporal-filter/conflict-expose/refuse moves are a subset of Ge's design space
   (pre-generation metadata routing vs this repo's post-generation NLI+SHA+recovery).
   "Temporal/provenance constraints" as headline novelty is **not defensible** against Ge.
4. **Uncited closest prior art (reviewers will cite these):** SAFE (Wei et al.,
   NeurIPS 2024, DOI `10.52202/079017-2567`, arXiv:2403.18802 — decompose+Search-verify);
   FAVA (Mishra et al., COLM 2024, arXiv:2401.06855 — detect-then-*edit*, trained);
   FIRE (Xie et al., Findings-NAACL 2025, DOI `10.18653/2025.findings-naacl.158` —
   iterative retrieval+verification; TrustRAG's never-re-search-CONTRADICTED rule is
   the defensible differentiator here); Verify-and-Edit (ACL 2023). Claim decomposition
   itself (FActScore, EMNLP 2023) is **not novel** — control-vs-measurement use differs.
5. **RAGAS critique is not new:** Roychowdhury et al. arXiv:2407.12873 (2024) +
   Zheng et al. MT-Bench biases (arXiv:2306.05685). Position as alignment with that
   literature, not discovery. Selective prediction/AUARC likewise established
   (Xin et al. ACL 2021) — AUARC-on-n=23-saturated-confidence evidences nothing
   methodological; present the caveat as the point.
6. **Zhou et al. 2025 TrustRAG** (arXiv:2501.00879): pre-generation corpus-poisoning
   defence (K-means + self-assessment) — different threat model, same branding.

## 2. Name collision (material)

"TrustRAG" is already published: Zhou et al. arXiv:2501.00879 (2025, poisoning defence);
Fan et al. arXiv:2502.13719 (2025); **Ge et al. EMNLP 2026 main**
(DOI `10.18653/2026.emnlp-main.1533` — metadata-governed RAG, see §1b; this is the
collision that matters, not a footnote). The current paper cites and differentiates —
necessary but not sufficient for a main-track submission: reviewers will ask why
the name was retained. Recommended: mechanism-named title (already drafted:
"Claim-Targeted Verification with Temporal and Provenance Constraints for
Local-First RAG" or measurement framing "When Relevance Is Not Support…"),
repo keeps the name, paper differentiates in §2 and abstract.

## 3. Claims to narrow or remove now (before any submission)

1. "Decoupled verifier" → "separately invoked verifier; same-model by default on
   single-server hosts" until a different-model leg runs (`deep-technical-audit.md §3`).
2. Any unconditional "improves factual precision / citation alignment" (H1–H3) →
   hypotheses pending E2/E4/E5. Current claim→evidence map: **no pipeline evidence**.
3. RGB rankings as retriever-quality evidence → delete; pool-leakage caveat mandatory.
4. RAGTruth/RAGBench negated AUROCs as primary results → exploratory only.
5. Reliability score / AUARC confidence as calibrated probability → heuristic only;
   AUARC confidence is system-internal (saturates 23/27 at 1.0).
6. RAGAS faithfulness as ground truth → secondary diagnostic only (see eval audit §8;
   no RAGAS artifact exists in repo).

## 4. Strongest defensible direction (recommendation)

**Narrow to one primary claim + one systems claim:**

- **Primary (measurement):** *Relevance scores are inverted/degenerate as support
  detectors in local RAG* — fully evidenced, recalculable, surprising enough to
  interest reviewers, and honest about negative results. This survives even if
  T-Full never beats B2.
- **Secondary (systems, conditional):** *Claim-targeted verification with integrity/
  temporal gating + budgeted recovery* — publishable **only if** E2 shows a
  Holm-significant citation-F1/atomic-precision gain over B2 at matched coverage,
  confirmed by E5 human labels. If E2 is null, report the null (verification cost
  without benefit at 1–3B scale is itself a finding) and pivot fully to the
  measurement paper + demo.

Do not pursue "beat Self-RAG/CRAG" as a headline: B4/B5 are multi-call systems;
running them badly to tick boxes weakens credibility (eval audit E2 note). Cite
them as related work; compare empirically only if resourced to do so fairly.

## 5. Venue realism (see `publication-readiness-assessment.md` for detail)

- **Now → workshop / demo / measurement track:** feasible after E0+E1 and claim
  narrowing, even with pilot-scale generation clearly labelled.
- **Main conference (ACL/EMNLP/NAACL-class):** requires E2+E5 (+E4 for temporal
  claims) with effect sizes, κ≥0.75 human eval, and reproducibility package.
  Timeline is months of compute + annotator recruitment, not a formatting pass.
- **JOURNAL (LNCS-style manuscript exists, 8–10 pp):** the current draft format
  fits a workshop/journal-workshop route; do not mistake LNCS styling for venue fit.

---
*Next:* `research-evaluation-gap-analysis.md`
