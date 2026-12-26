# 03 — Research & publication assessment

## 1. What the paper actually claims

`docs/research-paper/main.tex` (272 lines) is a deliberately narrow **measurement paper**, not a
method-superiority paper. Its contribution (never stated as algorithmic novelty):

- Paired delivery endpoints $C_c, M_c, N_{ab}$ (`main.tex:130-136`) + per-question draft traces.
- Primary: does raising the retry cap (0/1/2) change *which* questions get delivered? (n=27 fixture)
- Pilots: how many questions vanish when scoring is restricted to jointly-delivered answers?
  (ASQA n=120; WikiContradict n=30)
- Diagnostics: RAGTruth embedding-similarity orientation (AUROC 0.294 as-run); FEVER verifier check.

System under study: MongoDB + Qdrant (BGE-small 384-d + sparse, RRF, optional MiniLM rerank),
SHA-256/validity pre-checks, LLM claim decomposition → supported/contradicted/neutral,
delivery iff ≥80% support, ≤20% contradiction (`main.tex:122-126`). **No AUARC in the paper** —
AUARC exists only in code (`statistics.py:54-110`, `gate3-lite/auarc.json`).

Baselines decoded from retained configs (paper never spells this out):
**B1** hybrid retrieval, verify OFF, rerank OFF, recovery 0 · **B2** B1+rerank · **B3** B2+verify ON,
claim-retrievals 0, recovery 0 · **T-Full** B3+claim-retrievals 3, recovery 2.
⚠ "T-Full" silently changes verifier identity across pilots (same Llama in ASQA; distinct SmolLM3 in Wiki paired).

## 2. Paper claim vs artifact (independently cross-checked)

| # | Claim (`main.tex`) | Artifact | Verdict |
|---|---|---|---|
| 1 | Retry 20/27 delivered, 23/27 matched all caps; drafts 27/34/41; p50 6.08/6.25/16.21s; p95 12.10/22.28/93.59s (`:166-178`) | `e6-fixture-v131-20261214/summary.json:8-46` exact | **VERIFIED** |
| 2 | 0 discordant; exact+Holm $p=1.0$; $h=0$; bootstrap $[0,0]$ (`:187`) | `summary.json:49-108` + `summary.holm.json`; stats code real (`statistics.py:113-157,206-231`) | **VERIFIED** |
| 3 | Mean time Δ +1.78s [0.77–2.96], +17.43s [9.63–26.63], +19.21s [10.59–29.38] (`:189`) | `summary.json:63-107` | **VERIFIED** |
| 4 | Non-retried median drift 6.08→6.21→14.55s (`:189`) | Recomputed directly from `e6-fixture-v131-20261214/` raw `observed_terminal_ms` across the 20 delivered queries (2026-12-26): **6.08 s → 6.21 s → 14.55 s** exact (cap2 non-retried max 53.79 s). | **VERIFIED** |
| 5 | Wilson 85.2% [67.5–94.1%], 74.1% [55.3–86.8%] (`:166`) | Recomputed ✓ | **VERIFIED** |
| 6 | ASQA B1 112 / B2 117 / B3 51 / Full 83; Both 83, B2-only 34, Full-only 0, Neither 3; criteria failed (`:193-204`) | `e2-local-p04-ec7311a/coverage.json` exact | **VERIFIED** |
| 7 | ASQA withheld diagnoses 24 low-cov (22+2) / 5 conflict / 4 unavailable / 1 failure (`:209`) | Archived diagnostics table; withheld drafts not archived | PARTIAL |
| 8 | WikiContradict Full 22/30 vs B2 30/30; shared mentions both1/one8/neither13 (`:211`) | `e4-paired…-continued/summary.json` exact | **VERIFIED** |
| 9 | RAGTruth AUROC 0.294 [0.277–0.311], 19,999 sents / 1,681 pos / 450 sources (`:217-221`) | `r05-ragtruth-20261216/summary.json`; bootstrap asserts hashes, PCG64 seed 42, half-credit ties — real | **VERIFIED** |
| 10 | FEVER 68/100 matched, 79 checked, 21 unchecked, 8 uncited (`:225`) | `verifier-fever-local-20261214/summary.json` | **VERIFIED** |
| 11 | Config 1.33 check 20/27, Recall@8 95.8% (`:233`) | Matches Llama-App v1.33 artifact; model unnamed in paper | PARTIAL |
| 12 | **"Through 1.36": Ollama 22/27 cit 0.7632; Llama 20/27 cit 1.0; MLX 17/27 unscored (`:235`)** | **These are v1.33 artifacts verbatim.** True v1.36: MLX 21/27 null 10.22s; Llama 16/27 cit 0.5 15.09s. Repeated in SoftwareX/IEEE tables | **DEFECTIVE — mislabeled version. Fix before upload.** |
| 13 | Wiki n=10 MLX echo 7/10→2/10, completions 2→6, leaks 0, median 18.19→11.17s (`:235`) | `wikicontradict-20261223/mlx_llama32_3b{,_v135}.json` exact (v135 file lacks `config_version` — weak provenance) | **VERIFIED** |
| 14 | RAGTruth gen pilot 12/30, proxy 0.224 vs 0.144 (`:241`) | Completed-only numbers exist only in archived report; tracked summary differs (all-items 0.6895 vs 0.2067) | UNVERIFIED (honestly flagged as proxy) |
| 15 | 15/15 URLs HTTP 200 | Riskiest two cites fetched live (below); all 14 titles resolve | **VERIFIED** (spot) |

Stats code is real: exact McNemar, Holm step-down, κ, cluster bootstrap with hash assertions,
manifest validation before scoring (`e6_recovery_scoring.py`, `_common.py:169-208` refuses incomplete
Holm families). **No fabricated CIs found.** Paper is mostly *under*-claiming vs artifacts
(unreported: E0/E1/HaluEval/RGB/RAGBench proxies, Gate-3-lite AUARC, v1.36/v1.39 baselines).

**Config drift:** pilots correctly separated (1.30 ASQA / 1.31 retry / 1.32 Wiki-paired), but HEAD is
**1.39**: 1.37 reverts llama_cpp to XML, 1.38 recovery default 2→1, 1.39 MLX `[Segment 1]` rule.
Paper + all venue drafts freeze at `490021a`/1.36 (`main.tex:251`); JOSS `paper.md:53` ("MLX and
llama.cpp use plain at 1.36") is now false twice over. Snapshot is 5 commits stale incl. behaviour changes.

## 3. Novelty vs related work — blunt assessment

**No defensible algorithmic novelty, and the paper wisely claims none.** 80/20 thresholds, RRF+rerank,
decompose-verify-retry, abstention: all standard. Self-RAG/CRAG comparisons were never implemented
(`experiments/README.md:70-78`: "Novelty: NOT ESTABLISHED", H1–H3 NOT TESTED).

Two competing works verified **live on ACL Anthology during this audit**:

- **Ge et al., TrustRAG, EMNLP 2026** (`2026.emnlp-main.1533`, DOI 10.18653/2026.emnlp-main.1533):
  metadata-governed routing, filters stale/unauthorised/conflicting evidence *before* generation,
  deterministic refusal, AeroTrustBench, frontier models + human audits. Overlaps CiteLatch's validity/
  conflict/refusal territory. CiteLatch differentiates in one sentence (`main.tex:116`) — accurate but thin.
- **Setiawan, GRAB-RAG, AACL-IJCNLP 2026** (`2026.aacl-long.153`): paired missing/misleading-context
  benchmark, 3 small frozen models, NLI verifier "recovers coverage but fails when memory+passage agree
  on the wrong answer", 41.6% answer misleading questions. This is CiteLatch's closest neighbour on
  method *and* thesis. A reviewer will ask what remains beyond it.

Defensible contribution, narrowly: **a reproducibility/measurement artifact** — hash-frozen paired traces
showing (i) retries burned exclusively on never-delivered questions, (ii) −28.3pp/−26.7pp delivery gaps
that vanish under joint-completion scoring. That fits a **software/measurement venue** (JOSS/SoftwareX,
or PeerJ CS as an empirical negative result). It does not support an IEEE Access superiority framing
without new evidence. Never guarantee acceptance; novelty must not be invented.

References are **not hallucinated** (14/14 titles resolve; both 2026 cites real). Minor defects:
JOSS bib uses "and others" incomplete authorship (`paper.bib:27,51,59,91,99`); Wen truncated throughout.

## 4. Experiment inventory

| ID | Status | n | Artifact |
|---|---|---|---|
| E0 smoke | ✅ pilot (explicitly "NOT Gate-3") | 27 | `e0-smoke/summary.json` |
| E1 HotpotQA retrieval | ✅ offline proxy | 1,000/5,860, MRQA mirror | `e1/e1-hotpot-retrieval.json` (licence unverified) |
| E2 ASQA formal (400×2, independent scorer) | ❌ pilot only | pilot 120; formal 0 | `e2-local-p04…/coverage.json`; prep done, collection deferred (D-028) |
| E3 RAGTruth fresh-gen (500 sources, blind) | ❌ pilot only | 30 QA sources | `gate3-lite/ragtruth-qa-summary.json` (12 completed) |
| E4 WikiContradict | ⚠️ pilots | retrieval 253 ✅; paired 30 (22 vs 30) | Formal E4a (253, blind rubric): not started |
| E5 human atomic precision (200 pairs) | ❌ not started | **0 labels** | Protocol only (`human-eval-protocol.md`) |
| E6 ablations + formal recovery | ❌ except recovery pilot | pilot n=27 caps 0/1/2 ✅; ablations 0 runs | `e6-fixture-v131/summary.json` (D-017 hold) |
| Gate 3-lite | ✅ lite pilots | 27×4 configs; ALCE 20; RAGTruth-QA 30 | `gate3-lite/*.json` |
| Offline detectors | ✅ | RAGTruth 19,999 sents; HaluEval 2,000; RGB; RAGBench 4×100 | `ragtruth/ halueval/ rgb/ ragbench/` |

Methodological blockers (all disclosed in paper, fatal to causal claims): fixed ascending cap order +
latency drift on never-retried items; same-weight self-verification; Wiki pilot changes
verifier+recovery+fused-mode together, reuses exposed seed-42 30Q, timeout exclusions (38 dropped,
11 resubmitted) + late-response reassignment; ASQA artificial top-10-doc→≤3-chunks construction.
Power: retry conclusion rests on **7 retried questions, 3 sharing one token-lifetime source**.
Generalizability: single 8 GB Apple M2, 3B quantized, English-only, one fixture corpus (Recall@8 0.958 saturated).

Reproducibility package: raw ASQA + paired-Wiki JSONLs local-only (admitted, `main.tex:251`);
`experiments/data/` gitignored so a fresh clone cannot replay (430 MB ALCE tar local-only);
FEVER/HotpotQA/TimeQA/RAGBench/RGB licences unverified mirrors; 5 TimeQA files now mismatch freeze
manifest. Hashes themselves are real (spot-recomputed ✓) — bytes aren't available to reviewers.

## 5. Venue assessment (requirements verified live where stated)

| Venue | Fit for THIS manuscript | Verified requirements (fetched 2026-12-25) | Cost | Blockers |
|---|---|---|---|---|
| **JOSS** (diamond OA, ISSN 2475-9066) | **Best structural fit** — software paper, $0; manuscript already in JOSS format | **VERIFIED live** (joss.theoj.org/about): OSI license ✓ (MIT); feature-complete; core-library-or-rigorous-webapp rule (CiteLatch webapp = borderline, needs modularity argument); **≥6 months public history required** — repo first commit 2026-08-27 ⇒ ~4 months ⇒ **ineligible until ~2027-02-27**; research-impact evidence expected (external adopters/citations — currently none); **AI usage disclosure mandatory** (tools, scope, human-review confirmation) — draft has `[AUTHOR TO CONFIRM]` placeholder at `paper.md:61` | **$0 VERIFIED** | 6-month clock; placeholder ORCIDs (`0000-…`); AI disclosure; Zenodo DOI; stale 1.36 claims |
| **SoftwareX** (Elsevier) | **Good fit** — artifact-first software journal | UNVERIFIED live (ScienceDirect blocked fetch); draft in repo is still `\documentclass{article}` stub (`softwarex_draft.tex:6`), needs Elsevier CAS class. Confirm scope/APC/licence on publisher site before committing. | UNVERIFIED — confirm | Stub template; Zenodo placeholder (`:40`); CRediT/funding/AI placeholders (`:151-161`) |
| **PeerJ Computer Science** | **Good fit for the measurement paper** — welcomes null/negative results; `p=1.0` is a feature here | UNVERIFIED live (page fetch failed); repo draft is a checklist, declarations all `[AUTHOR TO CONFIRM]` (`peerj_cs_guide…md:18-23`). Confirm APC, review model, data/code policy on peerj.com. | UNVERIFIED — confirm | Q7 human eval or explicit negative-result framing; counterbalanced rerun |
| **IEEE Access** | **Weak fit as-is** — broad journal, but novelty bar + $2,160 APC demand a stronger empirical claim than n=27 null | **VERIFIED live** (ieeeaccess.ieee.org APC page): **$2,160/article + tax**, no page limit (<20pp recommended), member/low-income discounts. Multidisciplinary gold OA, 4–6 wk submission-to-publication claim. | **$2,160 VERIFIED** | Needs `ieeeaccess.cls`+bios; draft mixes product metrics (1,176 tests/CI) into research claims (`:22`); Q7 + scaled eval; funding decision |

**Indexing honesty:** IEEE Access is IEEE-published and Scopus-indexed (verify current coverage in
Scopus Sources at submission — do not rely on this audit). JOSS is DOAJ-indexed with Crossref DOIs,
*not* Scopus — do not claim Scopus for JOSS. SoftwareX/PeerJ CS Scopus status must be confirmed on
Scopus Sources + publisher pages at decision time. Indexing ≠ quality; neither guarantees acceptance.

**Recommendation (updated 2026-12-26, live-checked `jmlr.org` & `joss.theoj.org`):**
- **Paper B (Empirical / Measurement / Negative Result) — Primary recommendation: TMLR** (OpenReview, **$0 APC verified live**, double-blind, CC BY 4.0; explicitly accepts negative/reproducibility studies and prohibits rejecting for "low novelty"; Scopus acceptance reported Jan 2025 — confirm live in Scopus Sources). Requires counterbalanced rerun (`verifier ≠ generator`), `Q7` human eval, and anonymized supplementary bundle.
- **Paper A (Software, distinct text/scope) — Fastest Scopus-reported option: JORS** (~£350–400 / ~$490 USD, confirm live) or **SoftwareX** (if Elsevier waiver/funding available). **JOSS is NOT Scopus-indexed** (DOAJ/DBLP/Crossref only), ineligible until **~2027-02-27**, and requires external research-impact evidence.
- Stop maintaining four stale PDF drafts (`CiteLatch_{IEEE_Access,JOSS,PeerJ_CS,SoftwareX}_Draft.pdf` are all stale: `has_1.39=False`, `has_1.36=True`). Park non-target drafts until `Q1` is formally ratified.

## 6. Bottom line

Unusually honest repo: nulls retained, failed eligibility reported, polarity errors preserved not flipped.
The fix list is execution (Q7 + counterbalanced formal runs + Zenodo + version sync), not fabrication
cleanup — **except** the v1.33-as-v1.36 paragraph, which must be corrected before any upload.
