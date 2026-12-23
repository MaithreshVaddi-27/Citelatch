# Benchmark & experiment design — pointer + 2026-12-13 delta

> Authoritative designs E0–E7: `../research-readiness/benchmark-and-experiment-design.md` (pre-registered hypotheses, primary metrics, Holm families, compute estimates). **Do not fork that document** — this file records only deltas and execution order for Codex.

## Deltas since E0–E7 was written

1. **E1 is DONE (scoped):** HotpotQA n=1,000 passage-level (EMB MRR 0.948, RERANK 0.979). Remaining E1 work: real Qdrant chunk-level index + comparison-query slice (router fan-out). Resource: LOCAL-M2.
2. **E2-scoped is INCOMPLETE:** fragments (5/5/21) must be rerun or abandoned by decision (Q3). Formal E2 (ASQA+ELI5 n=400 seeded, official ALCE AutoAIS with T5-XXL) needs CLOUD/≥24GB scorer + ≥3B generator + different-model verifier. Local scoped E2 (STR-EM + labelled EMB proxy) is a pilot, never official P/R.
3. **E3:** generation Span-F1 needs generator compute (LOCAL-M2 feasible at n=100 scoped; n=500 formal needs sequencing). Detector agreement ≠ Span-F1 — label proxies.
4. **E4:** WikiContradict retrieval-lite DONE; live generation (n=253 items) is LOCAL-M2 feasible (~45 min scoped n=30 first). TimeQA/FreshQA need official/canonical sources first (P03 provenance task).
5. **E0 gaps partially closed:** arm presets + sequencer exist; remaining = prompt/weight hashes + seeds in manifest, Holm artifact, seeded-random draws. P03 owns.
6. **Sequencer/JWT lessons:** per-item JWT refresh + 50-min cache live in HEAD; sequencer must emit completion manifests (expected vs actual n per arm) — missing manifest is why e2scoped fragments were ambiguous. P03/P04 acceptance requires it.

## Execution order (resources)

```
P03 harness/provenance (LOCAL-M2) → E1-real + E4-live scoped (LOCAL-M2)
→ E2/E3 formal (CLOUD or 16GB+; owner Q2) → E6 ablations (follows E2 subset)
→ E5 human eval in parallel from first E2 outputs (HUMAN, recruit immediately)
→ E7 cost from E2 runs (LOCAL)
```

## Acceptance (summary; full criteria per experiment in source doc)

Pre-register before runs; paired bootstrap B=10,000 seeded; Holm per family **with artifact preserved**; Wilson CIs + effect sizes; report n, discordant counts, completed% with every rate; human atomic-precision Δ is primary H1 endpoint (κ≥0.75). Underpowered scoped results are labelled pilots with detectable-effect limits — never "negative = disproven".
