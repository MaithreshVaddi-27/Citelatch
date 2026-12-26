# CiteLatch — Multi-Journal Venue Strategy (Updated 2026-12-26)

**Decision (`Q1` ratified 2026-12-26, owner-approved):**
- **Paper B (Empirical / Negative-Result Paper — Primary Target): `TMLR`** ($0 APC, OpenReview, double-blind, CC BY 4.0; Scopus acceptance reported Jan 2025 — confirm live in Scopus Sources at submission). Gated on `P1-2` counterbalanced rerun (`verifier ≠ generator`), `Q7` human evaluation, and anonymized supplementary bundle.
- **Paper A (Software / Artifact Paper — Distinct Scope/Text): `JORS`** (low-APC Scopus-reported fallback; awaiting Zenodo DOI + Ubiquity template + declarations). **`JOSS`** deferred (not Scopus-indexed; ineligible until `~2027-02-27`; lacks external impact evidence).
- **Parked (preserved, not deleted):** `PeerJ CS`, `IEEE Access`, `SoftwareX`, `JOSS` — do not maintain stale PDFs until/unless `Q1` changes.

**Current repository state:** `feature/citelatch-rebrand`, `config_version: "1.39"`, `app 0.1.0`, clean 3-provider `v1.39` baseline recorded in `experiments/results/baseline-freeze-20261225/` (commits `f4baf46` P0-1, `cf8aa61` P0-4, `9fbcb8f` / `af97067` P0-2, `f6e3aca` P0-6).

> **Critical publication-ethics rule:** **Never submit the same manuscript simultaneously to multiple journals.** Run **one** submission per paper at a time. To legitimately target multiple journal *types*, split the work into **two distinct manuscripts** with genuinely different scope, framing, and text:
> - **Paper A — Software / Artifact Paper** (architecture, local-first engineering, API/MCP, reproducibility harness): target **JOSS** → or **JORS** / **SoftwareX**.
> - **Paper B — Empirical Measurement / Negative-Result Paper** (retry null `p=1.0`, −28.3/−26.7 pp delivery selection bias, `citation_correctness` denominator trap, RAGTruth orientation diagnostic): target **TMLR** → or **PeerJ CS** / **IEEE Access** (only if scaled + funded).

All APCs, eligibility windows, and indexing notes below must be **re-verified directly on the publisher's site and Scopus Sources** on submission day (web summaries are dated snapshots, not guarantees).

---

## Suitable Journal Matrix (All Relevant Categories)

| Category | Venue | Folder | Cost / OA Model | Why CiteLatch Fits | Hard Blockers Today | Recommended Order |
|---|---|---|---|---|---|---|
| **Software (Diamond OA)** | **JOSS** *(Open Journals)* | [joss/](joss/) | **$0 APC** (verified live 2026-12-25) | Strongest structural fit for Paper A; already in JOSS format | ≥6 mo public history (first commit `2026-08-27` ⇒ eligible **~2027-02-27**); real ORCIDs; mandatory AI disclosure; Zenodo DOI; external research-impact evidence | **#1 for Paper A** (after `2027-02-27`) |
| **Software (Low-APC Gold OA)** | **JORS** *(Ubiquity Press)* | [jors/](jors/) | ~$330–$490 USD *(confirm on Ubiquity site; waivers exist)* | Meta-paper focused on reuse, architecture, QC, and persistence rather than novelty | Zenodo DOI; permanent tag; maintainer/reuse plan; `[AUTHOR TO CONFIRM]` declarations | **#2 for Paper A** (fast fallback if JOSS ineligible/rejected) |
| **Software (Elsevier Gold OA)** | **SoftwareX** *(Elsevier)* | [softwarex/](softwarex/) | ~$1,920 USD list *(confirm on Elsevier; R4L/institutional waivers exist)* | Artifact-first journal; strong Elsevier visibility | Needs official `elsarticle`/`cas-sc` class; Zenodo DOI; CRediT/funding/AI statements; funding/waiver check | **#3 for Paper A** (only with funding/waiver) |
| **Reproducibility / Negative Results (Diamond OA)** | **TMLR** *(OpenReview)* | [tmlr/](tmlr/) | **$0 APC** (author submission quotas apply) | Explicitly accepts **negative, corrective, and reproducibility studies** judged on technical correctness | **Highest rigor bar:** needs counterbalanced multi-model rerun (`D-017`/`D-028`), independent verifier (≠ generator), `Q7` paired blinded human eval (κ), public reproducible data/code package | **#1 for Paper B** (if `Q7` + counterbalanced rerun completed) |
| **Empirical CS / Null Results (Gold OA)** | **PeerJ Computer Science** | [peerj-cs/](peerj-cs/) | ~$2,370 USD standard *(confirm on peerj.com; AIM/waivers exist)* | Explicitly welcomes sound **negative/inconclusive** findings (`p=1.0`, honest drift disclosure) | `Q7` human eval (or explicit measurement-only scope); counterbalanced `v1.39` rerun; declarations; funding/waiver check | **#2 for Paper B** (if funded/waived) |
| **Broad Systems / AI (Gold OA)** | **IEEE Access** | [ieee-access/](ieee-access/) | **$2,160 USD + tax** (verified live 2026-12-25; discounts exist) | Broad IEEE venue, Scopus-indexed *(re-verify at submit)* | Needs `ieeeaccess.cls` + author bios/photos; `Q7` + scaled eval (current `n=27` pilot is weak for IEEE Access); funding decision | **#3 for Paper B** (only with stronger eval + $2,160 budget) |

### Venues Deliberately *Not* Recommended Right Now

- **Top ML/NLP conferences (ACL/EMNLP/NeurIPS main):** Adjacent work (**TrustRAG**, Ge et al. EMNLP 2026; **GRAB-RAG**, Setiawan AACL 2026) already covers validity-governed routing and paired small-model abstention benchmarks. Without algorithmic novelty or large-scale human evaluation, desk/reject risk is very high.
- **ReScience C:** Designed specifically for replicating a **previously published paper's** core experiment; CiteLatch currently evaluates its own pipeline rather than reproducing an external paper end-to-end.

---

## Indexing Honesty Rules

- **JOSS** is DOAJ-indexed with Crossref DOIs, **not** Scopus — never claim Scopus indexing for JOSS.
- **IEEE Access** is IEEE-published and Scopus-indexed — verify current status in Scopus Sources before submitting.
- **JORS / SoftwareX / PeerJ CS / TMLR:** confirm exact Scopus/SCIE/DOAJ/DBLP status directly on publisher pages and Scopus Sources at submission time.

---

## Shared Execution Sequence (Zero Wasted Work)

1. **Reference snapshot (no GitHub release/tag per owner decision):** Use permanent commit SHA `e7f902d` for the frozen `v1.39` baseline artifacts (deposit snapshot on **Zenodo** for a persistent DOI when ready for JOSS/JORS/SoftwareX).
2. **Resolve data provenance (P0-5):** Audit the 5 TimeQA hash mismatches (`mtime = 2026-12-23`, identical byte sizes) and document/exclude the 6 missing datasets; supply license table per dataset.
3. **Track A — Software Paper (can move earliest):** Finalize real ORCIDs, CRediT, funding, competing interests, and AI-usage disclosure → submit **one** of `JOSS` (wait until `2027-02-27` + impact note) *or* `JORS` *or* `SoftwareX`.
4. **Track B — Empirical Paper (requires new experiments):** Run counterbalanced `v1.39+` evaluation (randomized cap order, independent verifier ≠ generator, `D-028` ≥320 joint answers) + `Q7` paired blinded human evaluation (≥2 annotators + adjudicator, report κ) → submit **one** of `TMLR` ($0) *or* `PeerJ CS` *or* `IEEE Access`.
5. **Rebuild PDFs only from the final chosen venue's official template** after `Q1` ratification (never upload placeholder templates or `[AUTHOR TO CONFIRM]` text).
