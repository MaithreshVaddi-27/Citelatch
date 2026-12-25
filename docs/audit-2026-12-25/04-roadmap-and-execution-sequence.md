# 04 — Prioritized roadmap & execution sequence

**AUDIT → REPORT → ROADMAP → WAIT FOR APPROVAL.** Nothing below is implemented.
Order matters: venue decision (Q1) precedes all manuscript work; human eval (Q7) precedes quality claims;
version freeze precedes final numbers.

## P0 — blocking (do first, in this order)

| # | Work | Why blocking | Done when (verification) |
|---|---|---|---|
| P0-1 | ✅ **DONE 2026-12-25 (Option A).** Relabelled `main.tex:235` to config 1.33 + IEEE Table III caption; PDFs rebuilt and text-verified via pymupdf. True v1.36/v1.39 number refresh deferred to P0-2. | ~~Factual defect in manuscript; reviewer-diffable today~~ | Paragraph cites v1.33 correctly; `grep "through configuration 1.36" main.tex` → 0 hits; PDF text contains "configuration 1.33" |
| P0-2 | 🔄 **MOSTLY DONE (2026-12-25 — P0-1=`f4baf46`, P0-4=`cf8aa61`, P0-2=`9fbcb8f` committed separately; complete 3-provider `v1.39` baseline captured).** Independent review in [06-p0-2-version-freeze-review.md](06-p0-2-version-freeze-review.md). `experiments/results/baseline-freeze-20261225/` now holds all 8 `baseline_v1` runs (`v1.33` ×3, `v1.36` ×2, `v1.39` ×3 — `ollama@1.39` `22/27` `0.7632 (19/19)`, `mlx@1.39` `22/27` `1.0000 (16/19)`, `llama_cpp@1.39` `20/27` `1.0000 (2/19)`) + 3 Wiki `n=10` runs + `MANIFEST.json` + 25-entry `SHA256SUMS` (all OK). Docs synced to `1.39`. **Remaining before tag:** verify green CI on release commit (`T-01`), rebuild venue PDFs after `Q1` venue choice, resolve/document 5 TimeQA hash mismatches & 6 missing data files, and qualify/back `models.yaml:34` (`0/10 -> 9/10`). | Five-way drift (1.30/1.31/1.32 pilots, 1.36 paper, 1.39 HEAD) makes every number ambiguous | `grep -rn "1.36" README.md docs/research-paper/submissions/` returns only historical/pilot-labelled hits; `models.yaml` version == README == paper methods == CITATION.cff (or axes explicitly distinguished); fresh-clone SHA256SUMS verifies |
| P0-3 | **Q1: ratify ONE target venue** (recommendation in file 03 §5: JOSS after 2027-02-27, or PeerJ CS now). Park other three drafts. Record decision + verified scope/APC/template/indexing from publisher site + Scopus Sources. | Four stale drafts maintained in parallel violates single-submission rules and wastes effort; JOSS 6-month clock + AI-disclosure rule change the plan | Decision logged (owner + date); publisher-page evidence saved; non-target drafts marked PARKED |
| P0-4 | 🔄 **Stub removed (`cf8aa61`); CI check in progress (`T-01`).** Removed metadata-only `POST /internal/ingest/document` (`test_internal.py` 2 passed, `ruff check` clean). Waiting for green CI run on `feature/citelatch-rebrand`. | Endpoint returns "queued" and indexes nothing; red CI voids all quality claims | `/internal` ingest schedules indexing (test: upload→indexed→searchable) or endpoint removed; CI on release commit green incl. macOS leg (re-run, not cancelled) |
| P0-5 | **Zenodo archive + licence-cleared data package.** Deposit snapshot (code+manifests+per-question traces+scoring code) for DOI; resolve/verify licences for FEVER/TimeQA/HotpotQA/RAGBench/RGB mirrors; regenerate or exclude uncleared bytes with explicit statement. | Reviewers cannot replay from git clone (`experiments/data/` gitignored, raw JSONLs local-only) | Zenodo DOI resolves; manifest hashes recompute from deposited bytes; licence table per dataset complete |
| P0-6 | ✅ **DONE 2026-12-25 (file 05 F1/F2/F3/F4).** Replaced untraceable `1.28`/`1.29` figures in `benchmarks.js`, `scenarios.js`, and `hero.js` verbatim with the committed clean `v1.39` Ollama `granite4.2:3b` run (`9fbcb8f`, `baseline-20261225-v139/`). Fixed recovery trigger/bound (`verdict_status != PASS`, `max_recovery_attempts: 1`) in `capabilities.js`, `pipeline.js`, `comparison.js`. Added `answer accuracy 0.3704` context to `hero.js`. Verified `vitest` (26 files), `eslint`, `vite build`, and `check_token_drift.py` (14 match). | Public page currently unverifiable and self-contradicting ("caption names that run", `LandingPage.jsx:69`); reviewers will find this in minutes | Every landing figure resolves to a committed artifact whose inputs recompute it; `grep` shows no citation to a nonexistent path |

## P1 — essential (before submission)

| # | Work | Done when |
|---|---|---|
| P1-1 | **Q7 paired blinded human evaluation.** Recruit ≥2 annotators (+adjudicator), two-slot blinded randomized protocol (`human-eval-protocol.md`), rate delivered AND withheld drafts; report κ. Without this, keep every quality sentence scoped to delivery only. | κ reported; both-slot labels archived; paper gains a quality result or explicit limitation |
| P1-2 | **Counterbalanced formal rerun.** Randomize/counterbalance cap order, independent verifier model (≠ generator), ≥320 joint answers for E2 (D-028), frozen commit + model/input hashes, separate service failures from abstentions, archive rejected attempts. | Pre-registered plan + frozen artifacts; Wilson/McNemar recomputed by reviewer script |
| P1-3 | **Docker path repairs (F-01/F-02/I-01/I-02).** Compose Mongo service (or fix URI precedence + `is_local` hostnames), digest-pin images, prod web image (non-root, built assets). | `docker compose up` fresh-clone → login → upload → query works; `docker scout`/trivy clean |
| P1-4 | **Cold-start + config traps (F-04/F-05/I-04/I-05).** Trigger discovery on demand in schema validation; validate emitted embedding width vs collection; pin embedding HF revision; document all eval switches in `.env.example` (incl. `VERIFICATION_ENABLED` warning). | First-query-after-boot test passes; dim-mismatch fails fast at startup; `.env.example` ⊇ Settings keys (script-checked) |
| P1-5 | **Venue package completion.** JOSS: real ORCIDs, AI disclosure (tools/scope/human-review per live policy), impact statement with evidence. PeerJ: declarations. SoftwareX: CAS template. IEEE (only if chosen+funded $2,160): `ieeeaccess.cls`, bios, remove product-metric mixing. | Template compiles clean; zero `[AUTHOR TO CONFIRM]`/`[PENDING]`/`0000-…` placeholders |
| P1-6 | **One live-integration test.** Real Mongo+Qdrant+ONNX round-trip in CI (service containers), incl. Docker write-concern path. | Test green in CI; F-01 resolved empirically |

## P2 — important

- Recovery mapping completeness (F-09); context-compression: implement or delete config (F-07); fused-verify docs honesty (F-08 — label Gemini-only in yaml/README).
- Chunking reload (F-10); stale-point deletion on re-ingest (F-11); self-heal status check (F-12); Tavily trace events (F-13); query-time payload filters (F-14, defence-in-depth).
- Staging JWT placeholder reject (F-15); proxy-aware lockout identity (F-16); reranker caching (F-17); dense-leg token-cap disclosure/fix (F-18); reranker-status honesty (F-19); MCP revocation-when-down policy (F-20 — fail closed); de-mock production paths (F-21).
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
