# TrustRAG — Product Improvement Roadmap (prioritized, dependency-aware)

> **Codex · R02 · 2026-12-16.** Historical planning record. The [verified inventory](../agent-handoff/codex-initial-review.md) counts 35 dataset files. WikiContradict has [253 questions](../../../experiments/results/wikicontradict/wikicontradict-retrieval.json), superseding the 506-row estimate. Any recruitment or execution instructions below are superseded by the [paired protocol hold](ANNOTATION_KIT.md) and [decision log](../agent-handoff/decision-log.md).

> **Constraints honored:** no rewrites, no new dependencies for a few lines,
> preserve functionality/experimental history. **Defects (broken/misleading) are
> separated from enhancements.** Each item: problem+evidence → files → solution →
> deps → risk → acceptance → verification. Research items cross-ref E0–E7.

## P0 — Critical correctness & research validity (do first)

| ID | Problem (evidence) | Files | Solution | Deps | Risk | Acceptance |
|---|---|---|---|---|---|---|
| P0-1 | "Decoupled verifier" defaults to same model as generator (`models.yaml:60-73` vs `111-117`; `model_registry.py:210-284`). Paper claim invalid as stated. | `models.yaml`, paper §System | Narrow claim to "separately invoked"; add different-model verifier leg config (E2/E6e). No code change needed for wording; leg needs compute (E0). | E0 switches | Med (compute) | Paper/docs say same-model-by-default; E6e coupled-vs-decoupled arm exists |
| P0-2 | ~~Fictional IDs~~ — **CORRECTED:** `gemini-4-*` IDs verified real vs official Google docs 2026-12-12 (incl. Argon deprecation). Only the free-tier-availability assertion was unverified. | `models.yaml` | DONE: softened comment to verified-citation + "verify for your key"; IDs retained. | None | Low | Comment no longer asserts tier availability |
| P0-3 | Documented features don't exist: semantic response cache (`rag-architecture.md:28`), reranker result cache (spec §10; `reranker.py:102-104` none), DuckDuckGo (`pipeline.py:846`; code hardcodes Tavily `nodes/retrieval.py:434-443`). | docs + `pipeline.py` docstring | Delete claims (smallest fix) — do not implement caches to match docs. Tavily-only stated honestly. | None | Low | Grep finds no cache/DuckDuckGo claims; docs match code |
| P0-4 | Integrity audit silent pass: chunk with no ref hash → no flag (`integrity.py:72`). | `integrity.py`, trace/UI | Explicit `UNVERIFIED` status + audited-% in trace; never silent. Keep VERIFIED/CORRUPTED/EXTERNAL semantics. | None | Low | Unit test: missing-ref chunk surfaces UNVERIFIED; trace shows % audited |
| P0-5 | Literature record wrong in draft: WikiContradict "blocked" (data public MIT 506 rows), CRAG pre-2026 description, Ge-2026 under-differentiated, SAFE/FAVA/FIRE uncited. | `main.tex` related work | Correct citations (novelty §1b bibliography); mechanism title; run WikiContradict (E4). | E4 | Low | Paper cites Ge-2026/CRAG-2026/SAFE/FAVA/FIRE with verified DOIs; no "unlocated" claim |
| P0-6 | Temporal fail-open for null `document_id` KB points (`retriever.py:384-387`). | `retriever.py` | Fail closed for KB points (drop+count in trace); keep labelled fail-open only for web/external. | None | Low | Test: orphan/null-doc KB chunk dropped & counted; web chunk labelled EXTERNAL |
| P0-7 | Freeze manifest stale vs HEAD (`91b09a4` vs `22c0211`). | `experiments/results/` | Re-freeze at each research milestone/submission commit only (not every commit). | E0 prompt/weight hashes | Low | Manifest commit == cited commit, `dirty:false` |

## P1 — Core research improvements (= E0–E7, see benchmark design)

E0 harness switches + pinning → E1 retrieval → E4 (WikiContradict/TimeQA/internal)
→ E2/E3 generation (compute decision) → E6 ablations (+E6g tamper) → E7 cost →
E5 human eval (recruit annotators immediately, longest lead). Details, n, and
acceptance criteria in `benchmark-and-experiment-design.md`; infra in
`research-infrastructure-blueprint.md`. No P1 item starts before E0 exits.

## P2 — Product engineering (after P0; parallelizable small items)

| ID | Item | Evidence | Acceptance |
|---|---|---|---|
| P2-1 | Align coverage numbers: gate 78% vs claimed 80% | `pyproject.toml` vs AGENTS/CONTRIBUTING | One number, documented ratchet; CI gate matches docs |
| P2-2 | Spec drift cleanup: Gemini-era §7/§35, `onnx_path`→`onnx_model_path`, spec §36 checkboxes | `specifications.md:379,387,1571` | Spec annotated historical or updated; `apply_ports --check` still green |
| P2-3 | ClaimInspector UNCHECKED filter tab | `ClaimInspector.jsx:19-21` vs banner `:98` | UNCHECKED filterable; frontend tests pass |
| P2-4 | Document SSE single-worker + BackgroundTasks restart fragility; ingestion `Semaphore(1)` ceiling | `analyses.py:182-185`, `ingestion/pipeline.py:53` | Deployment docs state constraints plainly; no implied horizontal scale |
| P2-5 | Conflict-detection precision measurement before UX claims | `claims_evidence.py:304-401` heuristic | Precision measured on labelled pairs; UI copy matches measured precision |
| P2-6 | God-file splits ONLY with test-shim migration (pipeline.py 1206L, model_config.py 972L) | audit §4 | Deferred until shim plan exists; do not churn patch targets opportunistically |
| P2-7 | Compose Qdrant dev-key fail-closed outside loopback | `docker-compose.yml:28,83` | Dev key rejected when bound non-loopback; loopback dev unchanged |
| P2-8 | Frontend a11y/responsive pass on workbench (claim rows, trace) | Manual review needed (not run live this pass) | Axe/keyboard check recorded; don't claim WCAG without evidence |
| P2-9 | Observability: surface %audited (P0-4), recovery-budget-fired reason (estimate vs ledger), stage-ms (exists) | `recovery.py:444`, `llm_ledger.py` | Trace distinguishes estimated vs provider-reported tokens |

## P3 — Publication preparation

Final E-runs at frozen commit → statistics (Holm artifacts preserved, effect
sizes) → paper rewrite (measurement-led, system conditional) → figures from
artifacts → reproducibility release (code+data manifests, raw JSONLs, rubric,
annotator logs) → venue formatting (workshop first). See
`publication-readiness-assessment.md`.

## Explicitly NOT doing (ponytail guardrails)

No new eval framework (reuse `statistics.py` + existing runners) · no cache
implementation to match stale docs · no B4/B5 unless resourced to run fairly ·
no RAGAS promotion without human-agreement evidence · no god-file refactor
without shim migration · no new dependencies without demonstrated need.
