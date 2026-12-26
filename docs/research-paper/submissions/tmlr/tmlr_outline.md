# Transactions on Machine Learning Research (TMLR) — Reproducibility & Negative-Result Paper Blueprint

**Why TMLR is a strong fit for Paper B:** TMLR ($0 APC, OpenReview, diamond OA) explicitly evaluates submissions on **technical correctness and evidence**, not subjective hype — and welcomes **negative, corrective, and reproducibility studies**.  
**Status:** **ACTIVE PRIMARY TARGET (`Q1` ratified 2026-12-26 for Paper B) — NOT YET READY TO SUBMIT.** Outline + pre-submission gate checklist only. Do **not** submit the current `n=27` pilot alone; TMLR reviewers expect statistically defensible, properly controlled empirical evidence.

---

## Proposed Distinct Framing (Paper B — separate from Software Paper A)

**Working title:** *When Verification Retries Fail to Change Decisions: Paired Delivery Accounting and Small-Model Citation Failures in Local RAG*

### Core Empirical Contributions (strictly honest, zero algorithmic-novelty overclaim)
1. **Retry null under paired tracing:** Allowing 0 → 1 → 2 recovery retries increased drafts (`27 → 34 → 41`) while producing zero discordant delivery decisions (`N_ab = 0`, exact/Holm `p = 1.0`, `h = 0`), with all 21 extra drafts spent on the same 7 withheld questions. *(Requires counterbalanced rerun before TMLR!)*
2. **Selection bias under joint-completion scoring:** Verification + recovery reduced delivery by **`−28.3 pp`** on ASQA (`83/120` vs `117/120`) and **`−26.7 pp`** on WikiContradict (`22/30` vs `30/30`), causing eligibility gates to fail.
3. **Metric-reporting pitfall — `citation_correctness` denominator trap:** Across independent clean runs (`v1.33` and `v1.39`), `SmolLM3-3B` printed literal `[Segment N]` placeholders on completed answers (`7` exact / `10` prefix of `19` completed in both `v1.33` and `v1.39`; `4` exact in `v1.36`), leaving `citation_correctness = 1.0000` computed over **only `2/19` answers** — demonstrating why aggregate citation scores must report `(scored / completed)` denominators.
4. **Embedding-similarity polarity diagnostic (RAGTruth):** Preserving as-run similarity polarity across 19,999 test sentences (450 sources, 10,000-draw cluster bootstrap, seed 42) yields `AUROC = 0.294` (95% CI `[0.277, 0.311]`), documenting why sign orientation must be locked pre-evaluation.

### Positioning vs Closest Prior Art (must expand significantly for TMLR)
- **Ge et al., *TrustRAG* (EMNLP 2026, `2026.emnlp-main.1533`):** Metadata-governed routing pre-generation on frontier models with human audits.
- **Setiawan, *GRAB-RAG* (AACL-IJCNLP 2026, `2026.aacl-long.153`):** Paired missing/misleading-context benchmark with small frozen models and NLI verifier failure modes.
- **Differentiation:** CiteLatch isolates **in-application retry accounting, delivery-set attrition, and citation-score denominator collapse** under hash-verified paired traces.

---

## Mandatory Experiments Before Submitting to TMLR

- [ ] **Counterbalanced cap-order rerun** (eliminate ascending `0→1→2` latency drift confound).
- [ ] **Independent verifier model** (`verifier ≠ generator` across all arms, not self-verification).
- [ ] **Scaled external paired evaluation** (`D-028`: ≥320 joint answers on ASQA + WikiContradict `n=253`, plus >1 model family beyond 3B).
- [ ] **`Q7` paired blinded human evaluation** (≥2 independent annotators + adjudicator on both delivered and withheld drafts; report Cohen's/Fleiss's κ).
- [ ] **Full public reproducibility bundle** (Zenodo DOI, license-cleared dataset instructions, TimeQA hash discrepancy resolved, raw JSONLs archived or re-run cleanly).
- [ ] **TMLR author submission quota check** & official TMLR LaTeX style (`tmlr.sty`, double-blind vs deanonymized rules verified on `jmlr.org/tmlr/`).
- [ ] **Verify `models.yaml:34` comment** (`0/10 -> 9/10 cited` — either regenerate artifact or omit claim from manuscript).

## Declarations Checklist
- `[AUTHOR TO CONFIRM]` Broader impact statement (required by TMLR where relevant).
- `[AUTHOR TO CONFIRM]` Funding, conflicts, ethics/IRB for `Q7`, and AI-usage disclosure.
