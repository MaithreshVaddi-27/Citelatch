# 04 — Prioritized roadmap & execution sequence

**AUDIT → REPORT → ROADMAP → WAIT FOR APPROVAL.** Nothing below is implemented.
Order matters: venue decision (Q1) precedes all manuscript work; human eval (Q7) precedes quality claims;
version freeze precedes final numbers.

## P0 — blocking (do first, in this order)

| # | Work | Why blocking | Done when (verification) |
|---|---|---|---|
| P0-1 | ✅ **DONE 2026-12-25 (Option A).** Relabelled `main.tex:235` to config 1.33 + IEEE Table III caption; PDFs rebuilt and text-verified via pymupdf. True v1.36/v1.39 number refresh deferred to P0-2. | ~~Factual defect in manuscript; reviewer-diffable today~~ | Paragraph cites v1.33 correctly; `grep "through configuration 1.36" main.tex` → 0 hits; PDF text contains "configuration 1.33" |
| P0-2 | 🔄 **MOSTLY DONE (2026-12-25 — P0-1=`f4baf46`, P0-4=`cf8aa61`, P0-2=`9fbcb8f` committed separately; complete 3-provider `v1.39` baseline captured).** Independent review in [06-p0-2-version-freeze-review.md](06-p0-2-version-freeze-review.md). `experiments/results/baseline-freeze-20261225/` now holds all 8 `baseline_v1` runs (`v1.33` ×3, `v1.36` ×2, `v1.39` ×3 — `ollama@1.39` `22/27` `0.7632 (19/19)`, `mlx@1.39` `22/27` `1.0000 (16/19)`, `llama_cpp@1.39` `20/27` `1.0000 (2/19)`) + 3 Wiki `n=10` runs + `MANIFEST.json` + 25-entry `SHA256SUMS` (all OK). Docs synced to `1.39`. **Remaining before tag:** verify green CI on release commit (`T-01`), rebuild venue PDFs after `Q1` venue choice, resolve/document 5 TimeQA hash mismatches & 6 missing data files, and qualify/back `models.yaml:34` (`0/10 -> 9/10`). | Five-way drift (1.30/1.31/1.32 pilots, 1.36 paper, 1.39 HEAD) makes every number ambiguous | `grep -rn "1.36" README.md docs/research-paper/submissions/` returns only historical/pilot-labelled hits; `models.yaml` version == README == paper methods == CITATION.cff (or axes explicitly distinguished); fresh-clone SHA256SUMS verifies |
| P0-3 | ✅ **RATIFIED 2026-12-26 (`Q1`).** Primary targets: **TMLR** for Paper B ($0, double-blind, negative/reproducibility welcome; confirm Scopus live at submit) and **JORS** for Paper A (distinct scope/text; awaiting Zenodo DOI). `JOSS` (non-Scopus, 2027-02-27 clock), `SoftwareX`, `PeerJ CS`, and `IEEE Access` parked (preserved, not deleted). See [VENUE_STRATEGY.md](../research-paper/submissions/VENUE_STRATEGY.md). | ~~Four stale PDF drafts coexist~~ | Decision logged (owner + date); publisher-page + Scopus Sources check noted; non-target drafts marked PARKED |
| P0-4 | ✅ **DONE 2026-12-25 (`cf8aa61`, `8900854`, `baseline-v1.39-freeze`).** Removed metadata-only `POST /internal/ingest/document` stub, updated `test_redteam.py` to test `enforce_service_tenant`, and verified **CI `11/11` green** (`51734054829`) + **Security `4/4` green** (`51734054872`) on tagged commit `e7f902d`. | ~~Endpoint returns "queued" and indexes nothing; red CI voids all quality claims~~ | Route removed, tests updated, CI + Security green, tag pushed |
| P0-5 | 🔄 **STAGED LOCALLY (2026-12-26):** [ZENODO_CHECKLIST.md](../research-paper/ZENODO_CHECKLIST.md) documents exact dataset license/manifest status (`24 OK / 5 MISMATCH timeqa/* / 6 MISSING`) and clean deposit payload. **No tag created, no Zenodo upload.** | Reviewers cannot replay from git clone (`experiments/data/` gitignored, raw JSONLs local-only) | Zenodo DOI resolves; manifest hashes recompute from deposited bytes; licence table per dataset complete |
| P0-6 | ✅ **DONE 2026-12-25 (`f6e3aca` + Gemini Helium adversarial audit).** Replaced untraceable `1.28`/`1.29` figures with committed clean `v1.39` Ollama `granite4.2:3b` run (`9fbcb8f`, `baseline-20261225-v139/`). Fixed all 5 defects caught by independent Gemini Helium audit + screenshot check: `q010` claim 2 citation (`limits-2026.txt · chunk 0`, `citation correctness 0%`), `HeroSection.jsx` (`1 unchecked`, single `v1.39` run), `hero.js` unversioned `gemma3-1b` probe (`96.3%` recall, `37.0%` answer accuracy, `16` abstentions + `1` wrong completed answer = `21/33` total abstentions — percentage format), chunk-level SHA-256 + post-RRF temporal filtering, and per-KB Qdrant / app-enforced MongoDB tenant copy. Pinned URLs to tag `baseline-v1.39-freeze`, rendered `Raw run JSON` as link, added 5 s poll disclosure, verified `vitest`, `eslint`, `vite build`, `check_token_drift.py`, and Playwright screenshots. | Public page currently unverifiable and self-contradicting ("caption names that run", `LandingPage.jsx:69`); reviewers will find this in minutes | Every landing figure resolves to a committed artifact whose inputs recompute it; `grep` shows no citation to a nonexistent path |

## P1 — essential (before submission)

| # | Work | Done when |
|---|---|---|
| P1-1 | **Q7 paired blinded human evaluation.** Full protocol, sample-size justification, `q7.v1` JSONL schema, and tooling saved in [07-q7-human-eval-protocol.md](07-q7-human-eval-protocol.md) (`experiments/scripts/q7_{build_sample,score_annotations}.py`). **0 human labels collected** — pending `Q1` venue choice, KMIT ethics/exempt check (`D-032+`), and annotator recruitment (`R1`, `R2`, `ADJ`). | κ reported; both-slot labels archived; paper gains a quality result or explicit limitation |
| P1-2 | **Counterbalanced formal rerun.** Randomize/counterbalance cap order, independent verifier model (≠ generator), ≥320 joint answers for E2 (D-028), frozen commit + model/input hashes, separate service failures from abstentions, archive rejected attempts. | Pre-registered plan + frozen artifacts; Wilson/McNemar recomputed by reviewer script |
| P1-3 | **Docker path repairs (F-01/F-02/I-01/I-02).** Compose Mongo service (or fix URI precedence + `is_local` hostnames), digest-pin images, prod web image (non-root, built assets). | `docker compose up` fresh-clone → login → upload → query works; `docker scout`/trivy clean |
| P1-4 | **Cold-start + config traps (F-04/F-05/I-04/I-05).** Trigger discovery on demand in schema validation; validate emitted embedding width vs collection; pin embedding HF revision; document all eval switches in `.env.example` (incl. `VERIFICATION_ENABLED` warning). | First-query-after-boot test passes; dim-mismatch fails fast at startup; `.env.example` ⊇ Settings keys (script-checked) |
| P1-5 | **Venue package completion.** JOSS: real ORCIDs, AI disclosure (tools/scope/human-review per live policy), impact statement with evidence. PeerJ: declarations. SoftwareX: CAS template. IEEE (only if chosen+funded $2,160): `ieeeaccess.cls`, bios, remove product-metric mixing. | Template compiles clean; zero `[AUTHOR TO CONFIRM]`/`[PENDING]`/`0000-…` placeholders |
| P1-6 | ✅ **DONE (2026-12-26, `14feb35`).** `apps/api/tests/test_live_stores_integration.py` (`RUN_LIVE_INTEGRATION=1`) tests real Mongo `w='majority'` CRUD + Qdrant `kb_id`-filtered dense/sparse query + stale delete. Passed in CI run `51913857297` (`E2E + Load — Playwright & k6` job against live `mongo:7` service container + embedded Qdrant). | Test green in CI `e2e` job |

## P2 — important

- Recovery mapping completeness (**F-09 FIXED**); context-compression: implement or delete config (F-07); fused-verify docs honesty (F-08 — label Gemini-only in yaml/README).
- Chunking reload (**F-10 FIXED**); stale-point deletion on re-ingest (**F-11 FIXED**); self-heal status check + raw sparse BM25 (**F-12 FIXED 2026-12-26**); Tavily trace events (**F-13 FIXED**, `traceEvents.js` +7 events); query-time payload filters + `list_analysis_claims` owner check (**F-14 FIXED 2026-12-26**).
- Staging JWT placeholder reject (**F-15 FIXED**); proxy-aware lockout identity (**F-16 FIXED**); reranker caching (**F-17 FIXED**); dense-leg token-cap disclosure (**F-18 FIXED 2026-12-26**); reranker-status honesty (**F-19 FIXED 2026-12-26**); MCP revocation-when-down + unscoped `local_llm_status` denied (**F-20 FIXED 2026-12-26**); de-mock `runtime.py` (**F-21 FIXED 2026-12-26**).
- Staging CORS regex narrowing (S-01); rate-limit Redis-backed if scaling beyond 1 worker (S-02); AV deps honesty (F-30: bundle ClamAV or label EICAR-only in UI).
- `experiments/scripts/` Ruff debt (99 errors); unify setup docs (`setup.sh` vs README).

## P3 — optional

- Dead-code removal (F-22 cluster, F-23 dup infra, F-24 vacuous budgets); RRF tie-break unification (F-25);
  refusal/responsiveness heuristic tuning (F-26); truncation flags in read APIs (F-28); `gemini-4-hydrogen`
  allowlist verification; CITATION.cff version/email hygiene; withheld-answer retention policy decision (F-33);
  legacy `figs/` AUARC assets either enter paper (with Gate-3 framing) or are archived as superseded.

## Execution sequence (dependencies & verification)

```text
1. P0-1 manuscript correction ──────────────┐ (independent, do today)
2. P0-2 version freeze/tag ─────────────────┤ (needs P0-1 numbers decision)
3. P0-3 venue ratification (Q1) ────────────┤ (informs 4–6 scope; JOSS ⇒ wait until 2027-02-27)
4. P0-4 stub+CI fixes ──▶ P1-6 live test ───┤ (code track, parallel to 5)
5. P0-5 Zenodo+licences ────────────────────┤ (needs 2's frozen tag)
6. P1-2 counterbalanced rerun ──▶ P1-1 Q7 ──┤ (Q7 rates rerun outputs; D-017/D-028 lift)
7. P1-3/P1-4/P2 hardening (parallel batches, each with test)
8. P1-5 venue package from frozen artifacts (LAST — numbers must stop moving)
9. Final verification: fresh-clone replay + PDF-vs-artifact diff + link/DOI check
```

**Stop conditions:** if Q1 chooses JOSS → do not submit before 2027-02-27 and do not promise impact
evidence that doesn't exist. If Q7 annotators cannot be recruited → reframe explicitly as
measurement/negative-result paper (PeerJ-shaped) and delete all quality-superiority language.
If $2,160 cannot be funded → IEEE Access is out regardless of fit.

**Expected outcomes:** P0 ≈ days (mostly docs/decisions) · P1-2+P1-1 ≈ weeks of runs + annotation ·
P1-3/P1-4 ≈ days with tests · P2/P3 continuous. No step requires new novelty claims.

---

*End of audit. Awaiting owner approval before any implementation.*
