# Local scoped evaluation plan (user decision 2026-12-13: no cloud)

> **Codex · R02 · 2026-12-16.** Historical schedule only. The detector chain remains stopped. See the [execution log](../agent-handoff/execution-log.md) for the separate E2, E4 and fixture recovery pilots. No row authorizes a restart.

> Everything runs on this host (M2, 8 GB): MLX Llama-3.2-3B-4bit generator
> (Metal), local ONNX embedding/reranker/NLI at capped threads. Datasets are
> large, so each phase evaluates a **seeded subset**; every subset result is
> labelled a scoped pilot with its detectable-effect limits. The full-size
> pre-registered designs remain in `benchmark-and-experiment-design.md` as
> future work, not silently replaced.

## Scoped phases (execution order)

| Phase | Subset | Arms / design | Scoring (all local, labelled) | Est. wall |
|---|---|---|---|---|
| Detector reruns (running) | RAGTruth full test (2,700 resp.), RAGBench 800 rows | EMB/CE detectors, frozen thresholds | AUROC/P-R/F1 vs gold labels | in progress |
| E4-full live | WikiContradict seeded n=30 | T-Full live, per-item KB | lexical both/one/neither (weak proxy, labelled) | ~45 min |
| E6 recovery | fixture n=27 | T-Full recovery 0/1/2 (presets ready) | outcome-match paired, latency | ~40 min |
| E2-scoped | ASQA seeded n=120, top-10 docs/item | B1/B2/B3/T-Full, MLX gen, NLI verifier (two-step; fused deviation irrelevant locally — same 3B would be its own verifier, so two-step is the honest local T-Full) | STR-EM/HIT exact from `qa_pairs` (computable, official component) + EMB-detector unsupported sentence rate (labelled proxy) + citation existence; completed% beside rates | ~3 h generation |
| E3-scoped | RAGTruth QA seeded n=100 | B2 vs T-Full, per-item KB (gate3 pattern) | pipeline unsupported rate + EMB/CE detector agreement (proxies); char Span-F1 only on original responses (detector harness, done) | ~1.5 h |

## Honesty constraints (journal-clean)

- Official ALCE P/R (T5-XXL AutoAIS) is **future work**, stated in paper
  limitations — scoped E2 reports STR-EM/HIT + labelled proxies only.
- E3 generation Span-F1 vs human spans is not executable on new text
  (gold spans index original responses); scoped E3 reports detector
  agreement proxies. `ragtruth_scope_scoring.py` (TRUE-gold variant) is
  kept for if a local TRUE-feasible scorer ever becomes available; its
  contract is documented, not used.
- All scoped n with Wilson/bootstrap CIs; underpowered ≠ negative.
- Server-restart-per-arm and identical budgets via `run_experiment.py`
  presets; records persist answer/claims/provenance (`bbfa31a`).

## Clean-publish checklist (after scoped runs)

1. Detector numbers synced: EVAL §2/§4, paper table + abstract.
2. E2/E3-scoped sections added (EVAL §14/§15), claim map updated.
3. Full suites: backend pytest, frontend tests+lint, ruff, ports check.
4. Paper numbers sweep: every number traced to an artifact; recompile.
5. Re-freeze dataset+code manifest at submission commit.
6. `REMAINING_WORK.md` refreshed; limitations state E5/E2-official/full-n
   as future work. Branch pushed only on user request.
