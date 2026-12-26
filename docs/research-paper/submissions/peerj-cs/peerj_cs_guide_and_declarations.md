# PeerJ Computer Science — Submission Package & Declarations *(PARKED — 2026-12-26)*

> **Status:** **PARKED** after `Q1` ratified **TMLR** for Paper B (2026-12-26). Preserved for reference only; do not upload or maintain separately unless `Q1` changes.

**Base manuscript:** [../../main.tex](../../main.tex) (`CiteLatch_Research_Paper.pdf`, 8 pages post-P0-1)  
**Reference repository snapshot:** `https://github.com/MaithreshVaddi-27/Citelatch/tree/e7f902d` (`config_version: 1.39` baseline freeze; no GitHub release/tag)  
**Why PeerJ CS fits:** Explicitly welcomes methodologically sound **null, negative, and replication findings** (fits the retry pilot `p = 1.0`, `0` discordant pairs, and honest execution-order confound disclosure).

## Status Before Uploading to PeerJ CS

- [x] Core manuscript quantitative values match retained JSON artifacts verbatim.
- [x] All 15/15 URLs in `main.tex` returned `HTTP 200 OK` (2026-12-23).
- [x] Product & code reproducible (`CI 11/11`, `Security 4/4` green @ `4de1553`, `pytest` 78% coverage floor).
- [ ] **`Q7` Paired blinded human evaluation** *(recommended before empirical submission)* — use [../../../final-audit/human-eval-protocol.md](../../../final-audit/human-eval-protocol.md) with 2+ independent annotators and report Cohen's/Fleiss's $\kappa$.
- [ ] **Counterbalanced `v1.39` evaluation** (`n=30+` WikiContradict + ASQA across Ollama `granite4.2:3b`, MLX `Llama-3.2-3B-Instruct-4bit`, and Gemini `gemini-3.5-flash-lite` with an independent verifier).
- [x] Snapshot URL updated to permanent commit `e7f902d` (`feature/citelatch-rebrand`, zero bot co-author trailers).

## Required PeerJ Computer Science Declarations (Copy into Submission Portal)

- **Funding:** `[AUTHOR TO CONFIRM — e.g., "The authors received no funding for this work."]`
- **Competing Interests:** `[AUTHOR TO CONFIRM — e.g., "The authors declare there are no competing interests."]`
- **Author Contributions (CRediT):** `[AUTHOR TO CONFIRM individual roles for Vaddi Maithresh, Pandem Varun Sai, Sutrave Aakash, Sriramula Srishanth, Challa Sundeep Babu, and P. Kirankumar.]`
- **Data Availability Statement:** Code, fixtures, evaluation scripts, and summary JSONs are available at `https://github.com/MaithreshVaddi-27/Citelatch/tree/e7f902d`. Raw ASQA and paired WikiContradict response files remain local-only on the originating workstation and are excluded from the repository. External datasets remain governed by their upstream licenses.
- **Ethics / Human Participants:** Existing pilots contain no human-subject annotations. Before executing `Q7` human evaluation, confirm institutional IRB/exemption and annotator consent.
- **AI-Assistance Disclosure:** `[AUTHOR TO CONFIRM per PeerJ editorial policy.]`

## Manuscript Sections Checklist

1. **Title & Abstract** — Plain, no superiority claims; states `n=27` retry finding and `n=120`/`n=30` delivery gaps.
2. **Introduction & Related Work** — Distinguishes CiteLatch from Ge et al. *TrustRAG* (EMNLP 2026).
3. **Materials & Methods** — Separate software version (`0.1.0`) from config versions (`1.30` ASQA, `1.31` retry study, `1.32` Wiki paired, `1.33` Dec 23 baseline, `1.39` current `HEAD`), hardware (`8 GB Apple M2`), model hashes, prompt routing (`llama_cpp` XML since `1.37`; `max_recovery_attempts: 1` since `1.38`; MLX `[Segment 1]` since `1.39`), decoding (`temperature = 0.0`), and exclusion rules.
4. **Results** — Delivery counts, Wilson 95% CIs, exact McNemar `p = 1.0`, latency drift disclosure, RAGTruth source bootstrap (`AUROC = 0.2936`, 95% CI `0.277–0.311`), citation-correctness `(scored/completed)` denominators (`llama_cpp` `1.33`: `2/19`), and clearly separated historical `v1.34`–`v1.36` vs `v1.39` checks.
5. **Discussion & Limitations** — Execution-order confound, same-weight self-verification, missing `Q7` human labels, mirror provenance notes.
6. **Conclusions** — Scoped strictly to selection effects and reproducible instrumentation.
