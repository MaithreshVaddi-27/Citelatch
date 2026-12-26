# Journal Submission Readiness

> **Superseded snapshot (2026-12-23/24):** See [docs/audit-2026-12-25/03-research-and-publication.md](../audit-2026-12-25/03-research-and-publication.md) and [VENUE_STRATEGY.md](../research-paper/submissions/VENUE_STRATEGY.md) for current `2026-12-26` status (`Q1` ratified **TMLR** Paper B / **JORS** Paper A; `Q7` protocol & `q7.v1` tooling complete with `0` human labels; `main.tex` snapshot at `e7f902d`).

**Verdict: NOT READY**

This draft is transparent, statistically careful with the data it has, and free of unsupported superiority claims. It is **not** ready for journal submission because key empirical evidence and owner decisions are still missing.

## Readiness Checklist

| Requirement | Status | Notes |
|---|---|---|
| Accurate reporting of existing artifacts | **PASS** | All core numbers in `main.tex` match retained JSON summaries verbatim. |
| Honest limitations & threats to validity | **PASS** | Discloses order/latency confound, same-weight verifier, small `n`, and excluded/missing records. |
| Prior-work differentiation (*TrustRAG* EMNLP 2026) | **PASS** | Explicitly distinguishes Ge et al. (metadata-governed RAG) from CiteLatch. |
| Target journal confirmed (`Q1`) | **FAIL** | Undecided; venue scope, formatting template, and anonymization rules unconfirmed. |
| Paired blinded human evaluation (`Q7`) | **FAIL** | Not designed/executed; no annotators or κ yet. |
| Sufficient experimental power & controls | **FAIL** | Retry pilot is `n=27` (7 retried); formal `E2`/`E3`/`E6` collection on hold (`D-017`/`D-028`). |
| Complete reproducible data package | **PARTIAL** | Summaries and bootstrap code exist; raw `experiments/data/` and pilot JSONLs are local-only. |
| Live URL reachability (all 15 links in `main.tex`) | **PASS** | Verified `HTTP 200 OK` on 2026-12-23 (14 references + GitHub snapshot link). Check venue-specific DOI formatting after `Q1`. |
| Author metadata, ethics, funding, AI disclosure | **PENDING** | Author sign-off required per `docs/research-paper/REMAINING_WORK.md`. |
| Clean submission release commit | **PENDING** | Update `main.tex` snapshot URL once a clean release revision is frozen. |

## Required Before Changing Verdict

1. Confirm target journal and apply its template/reference style.
2. Execute a blinded, paired human annotation protocol with independent adjudication.
3. Run counterbalanced, multi-model, independent-verifier evaluation under a clean frozen commit with complete artifact hashes.
4. Complete live reference/DOI verification and author declarations (contributions, funding, conflicts, data availability, AI-assistance disclosure).
