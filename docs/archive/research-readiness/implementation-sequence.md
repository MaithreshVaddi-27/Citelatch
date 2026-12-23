# TrustRAG — Implementation Sequence (dependency-aware, gated)

> **Codex · R02 · 2026-12-16.** Historical planning record. The [verified inventory](../agent-handoff/codex-initial-review.md) counts 35 dataset files. WikiContradict has [253 questions](../../../experiments/results/wikicontradict/wikicontradict-retrieval.json), superseding the 506-row estimate. Any recruitment or execution instructions below are superseded by the [paired protocol hold](ANNOTATION_KIT.md) and [decision log](../agent-handoff/decision-log.md).

> **Gate rule:** each phase exits only on its acceptance evidence. No phase
> starts major code/experiment work before the prior gate passes.
> **This document is the approval gate — STOP here pending explicit user approval.**

## Phase P0 — Correctness & claim fixes (days, no new compute)

```
P0-2 fictional IDs → P0-3 cache/DuckDuckGo doc fixes → P0-1 verifier wording
→ P0-4 integrity UNVERIFIED (+test) → P0-6 temporal fail-closed (+test)
→ P0-5 literature corrections (WikiContradict sourced, CRAG-2026, Ge-2026, SAFE/FAVA/FIRE)
→ P0-7 re-freeze (record commit; full freeze again at submission)
```
**Validate:** backend+frontend tests green; grep-proof (no cache/DuckDuckGo/future-ID
claims); integrity/temporal unit tests; `apply_ports --check`; ruff/lint clean.
**Exit:** docs/code agree; no false feature claims remain.

## Phase E0 — Harness (blocks all formal experiments)

```
Arm switches (verification/temporal/recovery/verifier-model) 
→ prompt-hash + generator-weight-hash + seed in snapshot/manifest
→ seeded-random split tooling → run_experiment.py entrypoint
→ mirror/licence audits (TimeQA/FEVER/HotpotQA diffs, FreshQA canonical, RAGBench/RGB licences)
```
**Validate:** one command runs B1 and T-Full end-to-end on fixture + one E1 slice;
manifests carry prompt/weight hashes; raw JSONL contract (`research-infrastructure-blueprint.md`).
**Exit:** E0 acceptance in benchmark design met. *Risk: switches touch graph/config — keep diffs single-factor, tests per switch.*

## Phase E1+E4-lite — Cheap local evidence (parallel, 8 GB OK)

```
E1 open-corpus retrieval (n=1,000)  ┐
WikiContradict run (506 rows)       ├─ offline scoring, statistics.py
Internal multi-version corpus (n=200)┘
```
**Validate:** paired bootstrap B=10,000 + Holm artifacts preserved; effect sizes;
no pool leakage (E1). **Exit:** retrieval + conflict tables publishable as workshop evidence.

## Phase E2/E3/E6/E7 — Formal generation (compute decision REQUIRED)

Decision first: **16 GB+ Apple Silicon OR verified cloud generator + local
decoupled verifier** (verify model IDs — P0-2). Sequential unload/reload is fallback.
```
E2 ALCE n=400+400 (B1/B2/B3/T-Full, official scorer) → E3 RAGTruth Span-F1 n=500
→ E6 ablations (a–f + tamper g) on frozen subset → E7 cost n≥100/arm
```
**Validate:** pre-registered endpoints (benchmark design); completed% beside rates;
AUARC matched-coverage; rejected legs preserved. **Exit:** H1/H3 answered (positive or null — both publishable if honest).

## Phase E5 — Human evaluation (parallel from first E2 outputs; recruit NOW)

```
Scale blinded sample to n=200 stratified → 2 annotators + adjudicator
→ κ per dimension (target ≥0.75) → adjudication log → human Δ = primary H1 endpoint
```
**Validate:** `score_annotations.py` output + raw agreement + rubric released.
**Exit:** Gate 4 complete. *Longest lead time — staffing, not compute, is the constraint.*

## Phase P2 — Product polish (parallel small items, after P0)

Coverage-number alignment · spec drift · UNCHECKED filter tab · SSE/ingestion
constraints documented · conflict-precision measurement · compose dev-key
fail-closed · a11y check · observability labels. God-file splits only with shim plan.
**Validate:** per-item acceptance in `product-improvement-roadmap.md`.

## Phase P3 — Publication package

```
Re-freeze at submission commit → final tables/figures from artifacts
→ paper rewrite (measurement-led) → independent re-run check → versioned release
```
**Validate:** §6 checklist in `publication-readiness-assessment.md` all green.
**Exit:** workshop submission → (evidence permitting) Findings/main-track.

## Dependency graph (summary)

```
P0 ──► E0 ──► E1 ──► E2 ──► E6/E7 ──► P3
 │      │      └─► E4 ─┘      ▲
 │      └────────────────► E5 (parallel, people-bound)
 └─► P2 (parallel, independent small items)
```

## Status — implementation pass 2026-12-12 (approved)

- **P0 done** (except re-freeze at commit): Gemini-ID correction (IDs verified real
  vs official Google docs; free-tier assertion removed), cache/DuckDuckGo claims
  deleted, verifier wording narrowed (paper + docs), integrity `UNVERIFIED`
  status + test, temporal fail-closed for null-doc KB points + test, literature
  record corrected (WikiContradict sourced, CRAG-2026, Ge-2026, SAFE/FAVA/FIRE),
  paper recompiles (9 pp, no undefined cites). P2 quick wins: UNCHECKED filter
  tab + test, spec key/checklist fixes, coverage-ratchet note. Compose dev-key
  verified already fail-closed (empty default + loopback binds) — no change.
- **E0 done:** `VERIFICATION_ENABLED` / `TEMPORAL_FILTER_ENABLED` /
  `MAX_CLAIM_RETRIEVALS` env switches (config + snapshot + tier caps),
  verification-node bypass, temporal-off path, prompt hashes in freeze manifest,
  `experiments/scripts/run_experiment.py` arm presets (B1/B2/B3/T-Full +
  single-factor ablations) with tests. Server restart per arm still required
  (documented in runner; presets stamped to arm-manifest.json).
- **Verified:** backend 1019 passed, frontend 113 passed, ruff clean,
  ESLint clean, paper compiles. Changes uncommitted for review.
- **E0 smoke + E4-lite done (2026-12-12):** live B1 vs T-Full fixture arms
  (Δ outcome-match −0.074 [−0.222,+0.074], p=0.625 n.s. — see
  `experiments/results/e0-smoke/summary.json`); WikiContradict retrieval
  pair@8 EMB 0.759 vs LEX 0.739. Commits 48942b0/ff18f38/64f4248/397ff39+.
- **Next (needs approval/compute decision):** formal E1 (seeded n=1,000
  open-corpus), E2/E3/E6/E7 (16 GB+ or verified cloud generator), E5
  annotator recruitment. E4-full (live conflict behaviour) after E1.
- **2026-12-13 (approved restart):** CE pair-order bug fallout clearing —
  RGB refine+fact rerun corrected (rerank HELPS pools: refine ΔMRR +0.096
  SIG, fact +0.062 p=0.038; paper §RGB + EVAL report corrected, `4c73d6c`);
  E1 rerank rerun + RAGTruth/RAGBench detector reruns chained (thread-capped
  CPU ONNX; CoreML EP measured pathological: 295/606 nodes, dynamic-shape
  recompiles — Metal stays MLX-only). E2/E3 runbook written from official
  protocols (`E2-E3-RUNBOOK.md`): official ALCE AutoAIS needs T5-XXL bf16
  (~22 GB+) → cloud GPU or labelled surrogate; E3 = char-level span P/R/F1.
  Queued after chain: EVAL §2/§4 + paper detector-table update, `_common`
  embedding cache, E4-full live, E6 recovery sweep.
- **2026-12-13 (later still): detector chain stopped by user direction**
  (`don't wait... if not stop and continue`). RAGTruth/RAGBench CE reruns are
  NOT on the live-phase critical path; restart after live phases with the
  `_common` embedding cache (chunk-cached, resumable):
  `ONNX_INTRA_OP_THREADS=2 ... python -u ragtruth_detection.py && ... ragbench_support.py`.
  Sunk cost: ~1h embedding/CE progress in the killed leg (old code, no cache
  writes). E1/RGB artifacts unaffected (committed).
- **2026-12-13 (later, user decision): cloud path DECLINED.** No rented GPU;
  E2/E3 run locally on scoped subsets with labelled proxies per
  `LOCAL-SCOPED-EVAL-PLAN.md` (cloud plan deleted; runbook bannered
  superseded). Official AutoAIS/full-n/E5 remain stated future work.

## Approval gate

**Executive verdict: CONDITIONAL** — proceed to P0+E0 implementation on approval;
do not start E2-scale compute or paper submission until P0/E0 gates pass and the
compute decision (16 GB+/cloud) is made. No application code was changed in this
audit phase. Awaiting explicit approval to begin P0.
