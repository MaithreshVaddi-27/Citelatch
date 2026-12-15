# Research novelty & publication audit — 2026-12-13

> Full matrix: `../research-readiness/research-novelty-assessment.md` (C1–C7). This file adds fresh 2026-12-13 verification and the defensible-claim decision. **No novelty claim is VERIFIED until its experiment runs.**

## Fresh literature verification (TinyFish, this pass)

| Record | Verified |
|---|---|
| Ge et al., *TrustRAG: Metadata-Governed RAG for Compliance-Oriented QA*, EMNLP 2026 main, DOI 10.18653/2026.emnlp-main.1533, pp.35002–35020 (ACL Anthology fetched) | **YES** — metadata routing between retriever/generator; filters inadmissible (unauthorized/superseded/conflict) pre-generation; deterministic refusal; AeroTrustBench. This repo's temporal/conflict/refuse moves are a subset of Ge's design space (pre-gen metadata vs post-gen NLI+SHA+recovery). Headline "temporal/provenance novelty" is **not defensible**. |
| Self-RAG (Asai et al., arXiv:2310.11511, ICLR 2024) | YES — trained self-critique tokens (ISREL/ISSUP/ISUSE). Prior art, cite; do not claim to beat without fair run. |
| CRAG (Yan et al., arXiv:2401.15884, 2024; stronger 2026 IJCNLP-AACL version per prior audit) | YES (2024 record verified; engage 2026 version in related work — prior audit DOI 10.18653/2026.findings-aacl.151 retained, not re-fetched this pass → mark UNRESOLVED-verify in P11). |
| SAFE (Wei et al., NeurIPS 2024, arXiv:2403.18802) | YES — decompose + search-verify long-form factuality. Closest uncited prior art; must cite. |
| WikiContradict (Hou et al., NeurIPS 2024 D&B, arXiv:2406.13805) | YES — data at `ibm.biz/wikicontradict` → HF `ibm/Wikipedia_contradict_benchmark`. Prior "unlocated" is INVALID. |
| RAGBench (Friel et al., arXiv:2407.11005) / RAGTruth / ALCE / RGB benchmarks | YES (records exist; licences per EVAL report — RAGBench/RGB unverified, treat restricted). |

Additional prior art reviewers will cite (from prior audit, retained): FAVA (COLM 2024, detect-then-edit), FIRE (NAACL-Findings 2025, iterative retrieval+verification), Verify-and-Edit (ACL 2023), FActScore (EMNLP 2023 — decomposition itself is **not novel**). RAGAS critique (arXiv:2407.12873) and selective-prediction/AUARC (Xin ACL 2021) are established — align, don't claim discovery.

## Contribution matrix (condensed; full C1–C7 in source doc)

- **C1 claim-level NLI verification** — engineering integration; pipeline-level evidence **none**. Hypothesis until E2+E5.
- **C2 SHA-256 integrity gating** — mechanically verified; **zero tamper experiments**. Hygiene, not result, until E6g.
- **C3 temporal/conflict** — implemented narrowly; H2 untested; subsumed by Ge framing — differentiate on post-gen NLI+recovery, not metadata filtering alone.
- **C4 budgeted recovery→abstention** — pilot only (n=27). Needs E6(f) 0/1/2 sweep; report nulls honestly.
- **C5 hybrid retrieval** — standard; E1 (HotpotQA scoped) shows EMB>LEX SIG, RRF-proxy ≈ EMB n.s., rerank improves MRR. RGB pools must never be cited as retriever quality (leakage).
- **C6 local-first workbench** — defensible systems/demo contribution now, without superiority claims.
- **C7 relevance≠support measurement** — **strongest evidenced result** (RAGTruth/RAGBench polarity + HaluEval anti-correlation, recalculable). This is the paper's primary claim.

## Defensible direction (decision)

**Primary (measurement):** relevance scores are inverted/degenerate as support detectors in local RAG. **Secondary (conditional systems):** claim-targeted verification + integrity/temporal gating + budgeted recovery — publishable only if E2 shows Holm-significant gain over B2 at matched coverage confirmed by E5 human labels. If E2 is null, publish the null + measurement paper. Do not headline "beat Self-RAG/CRAG".

## Claims to narrow/remove now (already in paper abstract — keep)

"Decoupled" → "separately invoked, same-model by default"; unconditional "improves factual precision" → hypotheses; RGB rankings → pool-conditional only; negated AUROCs → exploratory; reliability score → heuristic, never probability; RAGAS → secondary diagnostic only (no artifact exists).

## Naming

Repo keeps *TrustRAG*; paper must use a mechanism-named title (e.g. measurement framing) and differentiate from Ge/Zhou/Fan variants in abstract + §2. Reviewers will ask why the name was retained — answer: local-first post-generation verification/recovery vs pre-generation metadata governance + poisoning defence. See journal doc for venue fit.
