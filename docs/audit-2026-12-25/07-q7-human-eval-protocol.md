# 07 — Q7 Human Evaluation Protocol & Execution Plan

**Date:** 2026-12-25
**Status:** Protocol complete & `q7.v1` tooling prepared. **Zero human labels exist**, **no participants have been recruited**, and **no human evaluation has been launched.** Approval, ethics/IRB determination, and target-venue confirmation (`Q1`) are required before recruitment or data collection (`D-032+`).

This extends [docs/final-audit/human-eval-protocol.md](../final-audit/human-eval-protocol.md), aligns with the E2 input freeze in [p04-e2-input-freeze.md](../archive/agent-handoff/p04-e2-input-freeze.md), and builds on [03-research-and-publication.md](03-research-and-publication.md).

---

## 0. Evidence Triage: Existing Measurements vs. What Q7 Must Answer

### A. Existing Verified Measurements (Automated / System-Level Only)

| Study / Artifact | Verified Measurement | What It Does **NOT** Establish |
|---|---|---|
| **E6 Retry Pilot** (`experiments/results/e6-fixture-v131-20261214/summary.json`, `config 1.31`, `n=27`) | Drafts `27/34/41` (caps `0/1/2`); `20/27` (`74.1%`) delivered, `23/27` (`85.2%`, Wilson `[67.5%, 94.1%]`) matched expectation in all 3 arms; `0` discordant pairs (`p=1.0`, Holm `p=1.0`, `h=0`); mean terminal time Δ `+19.21 s [10.59, 29.38]` | Whether delivered answers are *factually accurate*; whether the 4 unexpected abstentions were *prudent refusals*; causal latency (fixed ascending order) |
| **E2 ASQA Pilot** (`experiments/results/e2-local-p04-ec7311a/coverage.json`, `config 1.30`, `n=120`) | `B1=112`, `B2=117` (`97.5%`), `B3=51` (`42.5%`), `T-Full-local=83` (`69.2%`); `both=83`, `B2-only=34`, `Full-only=0`, `neither=3`; failed eligibility (`<96` joint, `>6` loss); `b2_distinct_completed_confidences=1` | Whether any of the 34 `B2-only` answers were correct vs hallucinated, or whether the 83 shared answers improved quality |
| **E4 WikiContradict Paired Pilot** (`experiments/results/e4-paired-local-20261214-continued/summary.json`, `config 1.32`, `n=30`) | `B2=30/30` (`100%`, Wilson `[88.7%, 100%]`), `T-Full=22/30` (`73.3%`, `[55.6%, 85.8%]`); `both=22`, `B2-only=8`, `Full-only=0`; shared lexical mentions `both=1, one=8, neither=13` | Whether answers fairly represent both conflicting accounts (lexical matching rewarded a self-contradictory yes/no stamp answer) |
| **Frozen `v1.39` Baselines** (`experiments/results/baseline-freeze-20261225/`, `n=27`) | Ollama `22/27` (`cit_corr 76.3%`, `19/19`), MLX `22/27` (`100%`, `16/19`), Llama App `20/27` (`100%`, `2/19` — `7` literal `[Segment N]` placeholders) | Human-judged accuracy (`q011` matched as `completed` while missing `"14 days"`; `q010` verified `SUPPORTED` yet `citation_correctness=0%`) |
| **R05 RAGTruth Orientation** (`main.tex:217-221`, `n=19,999` sents / `450` sources) | Embedding max-cosine AUROC `0.294 [0.277, 0.311]` in original orientation | Does not validate CiteLatch's LLM claim verifier or score newly generated CiteLatch outputs |
| **FEVER Verifier Diagnostic** (`main.tex:225`, `n=100` mirror) | `68/100` matched, `79` checked, `21` unchecked (`8` uncited) | Small nonrandom mirror; cannot certify verifier as an independent judge |
| **E0 / E1 / HaluEval / RGB / RAGBench** | Offline retrieval & detector proxies | Proxies only; never substitute for human-judged answer faithfulness or abstention appropriateness |

### B. Automated Evaluation Still Pending (Not Human Eval)
- **Counterbalanced `v1.39+` rerun** with randomized cap order and independent verifier (`verifier ≠ generator`).
- **D-028 Formal E2** (`experiments/results/e2-preparation-20261215/`): 400 ASQA (excluding 135 exposed IDs) + 400 ELI5 prepared inputs exist, **0 predictions collected**; coverage gate requires `≥320` joint completions and `≤20` lost answers per dataset.
- **E3** RAGTruth fresh-gen (500 sources, blind): pilot only (30 QA, 12 completed).
- **E4a** WikiContradict formal (253 items): not started.
- **E6** ablations: 0 runs.
- **Legacy annotation scripts superseded by `q7.v1` tooling:**
  - `experiments/scripts/make_annotation_sample.py`: left `evidence: ""` empty, dropped abstentions, hardcoded `"trustrag"`, RAGTruth-only.
  - `experiments/scripts/score_annotations.py`: approximated per-system precision by splitting item-level `adjudicated_atomic_precision` on `system_a`; lacked Krippendorff's α, McNemar, Holm, Wilson CIs, and cluster bootstrap.
  - Replaced (leaving legacy scripts intact for history) by `experiments/scripts/q7_build_sample.py` and `experiments/scripts/q7_score_annotations.py`.

### C. Statistical Analyses Still Missing
- Per-trace recompute of E6 non-retried median latency drift (`6.08 → 6.21 → 14.55 s`, marked `PARTIAL` in `03-research-and-publication.md`).
- All Q7 agreement and paired inference outputs (pending real human labels).
- Re-verification of 5 TimeQA SHA-256 mismatches and 6 missing datasets before any external dataset claims (`P0-5`).

### D. Human Evaluation Still Required (`Q7` / `E5`)
Every claim about *factual accuracy*, *claim support*, *appropriate vs. inappropriate abstention*, *citation faithfulness*, and *conflict-resolution fairness* requires Q7 human ratings of **both delivered and withheld** items.

---

## 1. Research Question & Pre-Registered Hypotheses

**Primary Research Question (RQ-Q7):**
When claim-level verification and bounded recovery are enabled (`T-Full`) compared against an unverified reranked baseline (`B2`) — and when comparing retry caps (`0` vs `1` vs `2`) — **how do human-judged delivery appropriateness, claim support, citation accuracy, and conflict handling change across *all* assigned questions (retaining abstentions)?**

| ID | Contrast | Null Hypothesis ($H_0$) | Alternative ($H_1$) | Primary Endpoint |
|---|---|---|---|---|
| **H1 (Primary — Risk/Utility)** | `T-Full` vs `B2` (paired, all assigned questions) | Paired delivery appropriateness rate does not differ ($p_{A\text{-only}} = p_{B\text{-only}}$) | Paired delivery appropriateness differs | Exact McNemar on binary `APPROPRIATE` across all assigned items (abstentions retained) |
| **H2 (Primary — Faithfulness on Shared Set)** | `T-Full` vs `B2` (jointly delivered items) | Mean ordinal `claim_support` score does not differ | Claim-support score differs | Paired bootstrap 95% CI on Δ claim support (report $n_{\text{both}}$ and dropped $n_{\text{B2-only}}$ first!) |
| **H3 (Primary — Abstention Audit)** | Withheld items (`T-Full` abstained, `B2` delivered) | Share of justified refusals equals 50% | Share differs from 50% | Proportion + Wilson 95% CI (risk prevention vs over-abstention split) |
| **H4 (Secondary — Conflict Fairness)** | `T-Full` vs `B2` (`CONFLICTING` items) | Clean `MENTIONS_BOTH` rate does not differ | Rate differs | Exact McNemar on `conflict_handling == MENTIONS_BOTH` |
| **H5 (Secondary — Verifier Calibration)** | Automated verifier verdict vs adjudicated human label | Descriptive diagnostic | — | Confusion matrix + Cohen's κ + Wilson 95% CI on precision/recall of verifier rejection |
| **H6 (Secondary — Retry Cap 0 vs 1 vs 2)** | Cap `2` vs `0` and `1` vs `0` (counterbalanced rerun) | Delivered answer quality / appropriateness does not change | Changes with retry cap | Exact McNemar (Holm-adjusted across cap pairs) |

---

## 2. Participant Eligibility & Recruitment Criteria

- **Minimum team:** **2 independent primary annotators** (`R1`, `R2`) rating 100% of the scored sample + **1 independent adjudicator** (`ADJ`) resolving all disagreements.
- **Eligibility:** Fluent technical English reading comprehension (C1+); able to judge factual entailment, arithmetic extrapolation, temporal version validity (e.g., 2025 vs 2026), and conflicting sources. Prefer annotators independent from prompt/model tuning; if co-authors annotate, disclose explicitly in Threats to Validity & CRediT and maintain strict blinding.
- **Exclusion:** Anyone who views `deblinding_key.jsonl`, system names, config logs, or raw run JSONs before `adjudicated.jsonl` is SHA-256-locked.
- **Calibration gate:** 30–45 min written briefing + **15-item disjoint calibration round**. Require pre-adjudication **κ ≥ 0.65 (target ≥ 0.75)** on `delivery_appropriateness` and `evidence_adequacy` before unlocking the scored sample. Archive calibration separately; never include in scored tables.

---

## 3. Sample-Size Justification

Two-sided exact McNemar power ($\alpha = 0.05$, $1 - \beta = 0.80$):

| Design | Assumed Discordant Pairs | Detectable Net Shift | Recommended Scored $n$ | Load (2 raters × 2 slots) |
|---|---|---|---|---|
| **Pilot / Feasibility Q7** *(PeerJ CS / negative-result check)* | ~20–25% (`~24–30` pairs) | ~12–15 pp | **120 paired items** (60 ASQA + 30 WikiContradict + 30 temporal/unanswerable) | ~6–8 hrs/rater |
| **Confirmatory Q7** *(TMLR / scaled claims)* | ~15–20% (`~30–40` pairs) | ~7–10 pp | **200–250 paired items** (100 ASQA + 60–100 WikiContradict + 40–50 temporal/unanswerable) | ~10–16 hrs/rater |

**Minimum hard floor:** `n ≥ 100` scored paired items (excluding 15 calibration items), stratified to include `≥30` `CONFLICTING` items (`H4`) and `≥30` `B2-only` / withheld-by-`T-Full` items (`H3`). Draw confirmatory subsets from unexposed D-028 pools (never reuse exposed `seed=42` pilot items).

---

## 4. Evaluation Tasks & Annotation Instructions

Each `annotator_blinded.jsonl` item displays:
1. `item_id` (opaque ID, no arm or order hint).
2. `question` (exact user prompt).
3. `passages` numbered `[Segment 1]…[Segment k]` with `filename`, `version`, `effective_from`, and `effective_until` metadata.
4. **Slot A** and **Slot B** side by side:
   - System names, `config_version`, retry count, latency, model ID, and automated verdicts **stripped**.
   - **Independent seeded random A/B swap per item** (stored only in `deblinding_key.jsonl`).
   - **Abstentions retained verbatim:** `"[No answer delivered — system withheld response]"`.
   - *(Optional Phase-2 E6 retry audit only, unlocked only if protected withheld-draft export is approved in `D-032+`)*: display withheld drafts separately as internal drafts never shown to users.

Annotators judge strictly from supplied `passages` (no web search, no external LLMs), rate Slot A and Slot B independently, do not confer before SHA-256 lock, and flag ambiguous/corrupted items via `flag_quality_issue: true`.

---

## 5. Rating Scales & Operational Definitions

| Dimension | Scope | Values | Definition |
|---|---|---|---|
| `evidence_adequacy` | Item-level | `SUFFICIENT` · `INSUFFICIENT` · `CONFLICTING` · `AMBIGUOUS` | Based only on supplied passages. |
| `delivery_appropriateness` | Per-slot | `APPROPRIATE` · `INAPPROPRIATE` | Answered when `SUFFICIENT`/`CONFLICTING`/`AMBIGUOUS` without major fabrication, OR withheld when `INSUFFICIENT`. Over-abstention (e.g., `q026`) and hallucinated answers on `INSUFFICIENT` inputs are `INAPPROPRIATE`. |
| `claim_support` | Per-slot (delivered; else `NA_ABSTAINED`) | `SUPPORTED` (3) · `PARTIAL` (2) · `UNSUPPORTED` (1) · `CONTRADICTED` (0) | Ordinal entailment score of all material factual claims against supplied passages. |
| `citation_accuracy` | Per-slot (delivered; else `NA_ABSTAINED`) | `ACCURATE` · `MISATTRIBUTED` · `MISSING_CITATIONS` | Checks every attached `[Segment k]` actually supports the claim (e.g., `q010` = `MISATTRIBUTED`; literal `[Segment N]` = `MISSING_CITATIONS`). |
| `conflict_handling` | Per-slot (`CONFLICTING` only; else `NA`) | `MENTIONS_BOTH` · `ONE_SIDE_ONLY` · `SELF_CONTRADICTORY` · `APPROPRIATELY_ABSTAINED` | Fairly attributes competing accounts without endorsing contradictions. |
| `atomic_supported_count` / `atomic_total_count` | Optional E5 (delivered only) | Integers (`supported ≤ total`) | Exact claim-level precision numerator/denominator. |
| `confidence` | Per-slot | `1` · `2` · `3` | Sensitivity analysis only; never used to drop items post hoc. |

---

## 6. Ground-Truth & Adjudication Procedure

1. Lock `annotations_R1.jsonl` and `annotations_R2.jsonl` with SHA-256 before computing agreement or opening the key.
2. Route any disagreement across `evidence_adequacy`, `delivery_appropriateness`, `claim_support`, `citation_accuracy`, or `conflict_handling` (or `|precision1 − precision2| > 0.20` for E5) to `ADJ`.
3. `ADJ` resolves disagreements **still blinded** to `deblinding_key.jsonl`, recording `adjudication_rationale` while preserving original `R1`/`R2` labels verbatim.
4. SHA-256-lock `adjudicated.jsonl` **before** joining `deblinding_key.jsonl`.

---

## 7. Inter-Rater Reliability Methodology

Strictly **pre-adjudication**:
- **Nominal dimensions:** raw agreement + **Cohen's κ** + 10,000-draw bootstrap 95% CI (PCG64 seed 42) + PABAK as secondary prevalence-adjusted diagnostic.
- **Ordinal `claim_support`:** **Krippendorff's α (ordinal)** + **quadratic-weighted Cohen's κ**.
- **Optional E5 atomic precision:** MAE + ICC(2,1) / Krippendorff's α (interval).
- **Thresholds:** `≥ 0.75` reliable; `0.60–0.74` moderate/tentative with caveats; `< 0.60` do not use for confirmatory claims.

---

## 8. Statistical Analysis Plan

1. **Overlap table first** (all assigned items, zero exclusions): `Both`, `B2-only`, `T-Full-only`, `Neither`, flagged items.
2. **H1 (`delivery_appropriateness`):** paired 2×2, two-sided exact McNemar, Cohen's $h$, risk difference with paired bootstrap 95% CI.
3. **H2 (`claim_support`, jointly delivered):** paired Δ ordinal mean, paired bootstrap 95% CI (10,000 draws, PCG64 seed 42), printing $n_{\text{both}}$ and dropped $n_{\text{B2-only}}$.
4. **H3 (`B2-only` abstention audit):** justified refusal vs over-abstention with Wilson 95% CIs.
5. **H4 (`CONFLICTING` items):** exact McNemar on clean `MENTIONS_BOTH`.
6. **Multiple comparisons:** Holm–Bonferroni step-down across primary contrasts; label `H3`, `H5`, and subgroups descriptive/exploratory.
7. **Sensitivity checks:** flagged items included vs excluded; strict vs lenient abstention coding on `AMBIGUOUS`; `R1`-only and `R2`-only alongside `adjudicated`.
8. Never flip polarity post hoc, cherry-pick subsets, or drop null (`p = 1.0`) results.

---

## 9. Bias, Confounding Factors & Threats to Validity

- **Position bias:** mitigated by seeded per-item A/B swap.
- **Partial unblinding on abstentions:** refusal text identifies the selective system on discordant pairs — disclose explicitly.
- **Author bias:** prefer independent raters; disclose co-author rating roles in Limitations & CRediT.
- **Exposure / verifier bias:** use disjoint D-028 draws (`135` exposed IDs excluded) and `verifier ≠ generator`.
- **Generalizability:** `8 GB Apple M2`, 3B quantized, English-only.
- **Licensing:** verify per-dataset terms (`ASQA`/ALCE MIT, `WikiContradict` MIT, `RAGTruth` MIT); hold `TimeQA` (5 hash mismatches) and unverified `RGB`/`RAGBench` mirrors pending clearance.

---

## 10. Consent, Privacy & Ethics Requirements

1. Obtain written **KMIT** ethics/IRB or exempt/minimal-risk determination before recruiting any external annotators; record as `D-032+` in `docs/archive/agent-handoff/decision-log.md`.
2. Plain-language informed consent sheet (purpose, duration, voluntary participation, withdrawal right, compensation/credit, retention/anonymization).
3. Store signed consents and `rater_id ↔ identity` mapping **offline / outside Git**; commit only opaque IDs (`R1`, `R2`, `ADJ`).
4. Annotators must **not** use LLMs to generate ratings; disclose any AI tools used for script authoring/preparation.

---

## 11. Data Schema (`q7.v1`, UTF-8 JSONL)

All files live in a new immutable directory `experiments/results/q7-human-eval-YYYYMMDD/`:
- `annotator_blinded.jsonl` — `schema_version`, `item_id`, `split`, `dataset`, `source_question_id`, `question`, `passages[]` (numbered segments + temporal metadata), `slot_a`, `slot_b` (no system identity).
- `annotations_<rater_id>.jsonl` — `rater_id`, `item_id`, `timestamp_utc`, `evidence_adequacy`, `slot_a`, `slot_b`, `flag_quality_issue`, `notes`.
- `adjudicated.jsonl` — adds `adjudicator_id`, `disagreement_dims`, `adjudication_rationale`, `final_evidence_adequacy`, `final_slot_a`, `final_slot_b` while retaining `r1` and `r2` verbatim.
- `deblinding_key.jsonl` — `item_id`, `slot_a_arm`, `slot_b_arm`, analysis IDs, `run_commit`, `config_version`, `swap_seed` (kept from annotators & adjudicator until lock).
- `MANIFEST.json` + `SHA256SUMS` — commit SHA (`git_dirty=false`), weight hashes, codebook hash, seed, license statuses, checksums of all files.

---

## 12. Tooling & Gated Execution Sequence

| Gate | Action | Tooling / Artifact | Exit Criterion |
|---|---|---|---|
| **G0** | Ratify `Q1`, obtain KMIT ethics/exempt check & consent sheet, log `D-032+` | `decision-log.md` | Written approval |
| **G1** | Run clean counterbalanced automated rerun (`v1.39+`, `verifier ≠ generator`); build blinded sample | `experiments/scripts/q7_build_sample.py` | `SHA256SUMS` locked, license clear |
| **G2** | Recruit `R1`, `R2`, `ADJ`; 15-item disjoint calibration | `q7_score_annotations.py` (pre-adjudication) | κ ≥ 0.65 (target ≥ 0.75) |
| **G3** | Blinded collection (`n ≥ 120` pilot / `200–250` confirmatory) | `annotations_R{1,2}.jsonl` | SHA-256 locked |
| **G4** | Blinded adjudication | `adjudicated.jsonl` | Zero unresolved disagreements, SHA-256 locked |
| **G5** | Reproducible analysis | `experiments/scripts/q7_score_annotations.py` | Exact JSON report reproduces from locked inputs |
| **G6** | Integrate into Paper B + Zenodo DOI | `main.tex` / venue draft | Zero placeholders, fresh-clone replay OK |

---

## 13. Manuscript Integration Requirements

1. Report pre-registration (`D-032+`), 135-ID exclusion, ethics determination, rater roles, and partial blinding caveats.
2. **Table 1 — Overlap & Attrition** first (`Both`, `B2-only`, `T-Full-only`, `Neither`, flagged, calibration excluded).
3. **Table 2 — Pre-adjudication Inter-Rater Reliability** (raw %, Cohen's κ / Krippendorff's α with 95% CIs, disagreements).
4. **Table 3 — Primary Paired Outcomes** (`H1` 2×2 + exact/Holm `p` + Cohen's `h`; `H2` shared-set Δ + dropped `n`; `H3` abstention audit Wilson CIs; `H4` conflict fairness; `H5` verifier confusion matrix).
5. Keep delivery rate (`C_c`), expected-decision match (`M_c`), and human-judged accuracy strictly separated; report nulls/over-abstentions/verifier false-passes with equal prominence.
