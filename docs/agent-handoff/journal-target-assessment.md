# Journal target assessment — 2026-12-13

## Recommendation

- **Primary: *Knowledge-Based Systems* (Elsevier, ISSN 0950-7051 / 1872-7409).** Scope explicitly covers knowledge-based/AI systems incl. RAG reliability; fits a measurement+systems hybrid paper. Verified via ScienceDirect Insights (fetched this pass): Impact Factor 8.0, CiteScore 13.7, Scopus + SCIE indexed, **APC USD 3,240 (excl. taxes)** for open access (subscription route: no author fee), median timelines ~3d to first decision / 56d to post-review decision / 158d to acceptance (publisher-reported medians, not guarantees). Article type: full research article. Requires: E2+E5 evidence (or honest null + measurement framing), Ge-differentiation, reproducibility package.
- **Alternative 1: *Expert Systems with Applications* (Elsevier, ISSN 0957-4174).** Scope: expert/intelligent systems applied in industry/government/universities — fits the workbench/systems angle (C6) better than pure NLP method. Q1 (JCR). APC not re-verified this pass (publisher page snippet only) — **verify on ScienceDirect before budgeting (P11)**; do not cite a number from memory.
- **Alternative 2: workshop / demo track first** (e.g. ACL/EMNLP workshop or systems demo), then journal extension. Realistic **immediate** route given Gate 4/3 incompleteness: measurement paper (C7) + demo (C6) needs no superiority claim. Main-track conference (ACL/EMNLP/NAACL) only after E2+E5 with κ≥0.75 — months of compute + annotators, not a formatting pass.

> Do not pick by prestige. KBS is primary because scope match (knowledge-based systems + reliability) is strongest for a measurement+systems contribution; ESWA is the fallback if reviewers want applied-systems framing. LNCS styling of the current draft is **not** venue fit.

## What each venue demands from this repo

| Requirement | KBS/ESWA journal | Workshop/demo (immediate) |
|---|---|---|
| Primary claim | C7 measurement ± conditional C1/C4 with E2 Holm-significant Δ + E5 human confirmation (or reported null) | C7 + C6 demo; pilots labelled |
| Human eval | n≥200, κ≥0.75, adjudication published | n≥30 pilot labelled, or explicitly future work |
| Stats | Bootstrap B=10k + Holm artifacts + effect sizes + power | Paired CIs + discordant counts |
| Reproducibility | Submission-commit freeze (code+data+prompt/weight hashes), raw predictions, run manifests | Repo + artifact inventory |
| Related work | Must engage Ge-2026, Self-RAG, CRAG-2026, SAFE/FAVA/FIRE, RAGTruth/ALCE/RGB | Same (shorter) |
| Figures/tables | Pipeline + AUARC (with saturation caveat) + detector table (as-run primary) + E1/E2 tables | Pipeline + detector table |

## Paper outline (measurement+system hybrid; detail in PUBLICATION_PACKAGE)

Intro (relevance≠support preview) → Related work (incl. name-collision differentiation) → System (8-stage, honest verifier wording) → Detector-proxy study (primary evidence) → Identical-budget pilot → Threats to validity → Limitations/ethics → Reproducibility. Explicit non-claims: no superiority over Self-RAG/CRAG; no Span-F1/official-ALCE numbers until run; negated scores exploratory.

## Indexing/APC honesty

KBS indexing (Scopus/SCIE) and APC above are publisher-page verified 2026-12-13 (TinyFish fetch of ScienceDirect Insights). ESWA APC/indexing details beyond scope/Q1 snippet are **UNVERIFIED** this pass — P11 must fetch `sciencedirect.com/journal/expert-systems-with-applications/about/insights` directly. Review timelines are publisher medians. No acceptance probability is asserted for any venue.
