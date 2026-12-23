# Local recovery pilot results · 2026-12-14

**Retries changed none of the 27 answer-or-abstain decisions.** The same seven questions triggered all 21 extra generations. The pilot confirms that v1.31 exercised both retry levels. It provides no evidence of a delivery benefit on this fixture. The [analysis plan](p05-recovery-pilot.md) measures whether the system delivered or withheld an answer as expected. It gives no credit or penalty for the factual content of a delivered answer.

## What ran

Under D-020, the local runner used one fresh knowledge base with [seven verified documents](../../../experiments/results/e6-fixture-v131-20261214/corpus.json) and all 27 [fixture questions](../../../apps/api/tests/eval/datasets/baseline_v1.jsonl) in file order. Each arm used a fresh API process and 27 unique analyses. All 81 records passed the ID, terminal status, configuration, digest and trace checks. The [preflight](../../../experiments/results/e6-fixture-v131-20261214/preflight.json) pins the plan, inputs, harness and MLX Llama 3.2 3B Instruct 4-bit revision. Generation and verification used the same model at temperature zero. Verification, reranking, temporal filtering and the fused switch were enabled throughout. The small model used the two-step verification path.

The sole preset difference was `RECOVERY_MAX_ATTEMPTS`, reflected in the server snapshot as `max_recovery_attempts`. Links below contain each raw export, manifest and runtime trace.

| Arm in execution order | Cap | Recovery visits | Extra generations | Total generations | Delivered | Matched label | Terminal p50 / p95 (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [T-no-recovery](../../../experiments/results/e6-fixture-v131-20261214/T-no-recovery) | 0 | 0 | 0 | 27 | 20/27 | 23/27 | 6.08 / 12.10 |
| [T-recovery-1](../../../experiments/results/e6-fixture-v131-20261214/T-recovery-1) | 1 | 7 | 7 | 34 | 20/27 | 23/27 | 6.25 / 22.28 |
| [T-Full](../../../experiments/results/e6-fixture-v131-20261214/T-Full) | 2 | 14 | 14 | 41 | 20/27 | 23/27 | 16.21 / 93.59 |

Each arm delivered 74.07% of answers (Wilson 95% interval 55.32–86.83%) and matched 85.19% of labels (67.52–94.08%). The 20 delivered answers each had one generation in every arm. Each of the following seven questions used the full available retry allowance.

- Four of 24 answerable questions ended in abstention. The final diagnoses were `VERIFICATION_FAILURE` for q010, `LOW_COVERAGE` for q011 and q020, and `EVIDENCE_CONFLICT` for q018. These are system labels, without independent adjudication.
- All three expected abstentions (q016, q017 and q022) were preserved. Unexpected deliveries were 0/3.

## Paired results

The [summary](../../../experiments/results/e6-fixture-v131-20261214/summary.json) and [Holm correction](../../../experiments/results/e6-fixture-v131-20261214/summary.holm.json) cover the three planned contrasts in `E6-fixture-outcome-v1`. Each row subtracts the lower cap from the higher cap. Intervals are paired question bootstrap percentiles with 10,000 draws and seed 42. Wins and losses count changes in label match.

| Caps | Wins / losses | Match change in percentage points (95% interval) | Cohen’s h | Exact McNemar p / Holm p | Mean terminal change in seconds (95% interval) |
|---|---:|---:|---:|---:|---:|
| 1 − 0 | 0 / 0 | 0 [0, 0] | 0 | 1 / 1 | +1.78 [0.77, 2.96] |
| 2 − 0 | 0 / 0 | 0 [0, 0] | 0 | 1 / 1 | +19.21 [10.59, 29.38] |
| 2 − 1 | 0 / 0 | 0 [0, 0] | 0 | 1 / 1 | +17.43 [9.63, 26.63] |

No test rejected at family α = 0.05. Every resampled match difference is zero because the observed pairs all tied. Equivalence remains untested. At the first Holm cutoff, six unanimous discordances would still fall short. With seven discordances and a 65% conditional win probability, rejection probability would be about 5% under the plan’s independence assumption.

Observed time includes polling every two seconds. Even on the same 20 questions with **no retries**, median terminal time rose from 6.08 to 6.21 to 14.55 seconds. Fixed order, cache state and host conditions limit attribution. The full slowdown cannot be assigned to retry cost.

## Claim map and disposition

- **C4 / H3** — Report the observed retry counts and unchanged decisions as local feasibility evidence. No recovery benefit or equivalence claim. Keep the current default pending stronger evidence.
- **C1 / H1** — Factuality and comparative reliability remain untested here. **C2** remains open because this pilot excluded E6g tampering.
- **Formal P05 remains on hold.** The [earlier E2 pilot](p04-e2-feasibility.md) failed its coverage rule and used 120 same-model questions. The [formal design](../research-readiness/benchmark-and-experiment-design.md) requires a distinct verifier and 400 ASQA questions or a frozen subset of at least 300. First verify distinct-model routing and agree on the formal P04 protocol before new collection. No P06 work follows from D-020.

## Reproduce the statistical files

Run from the repository root with the frozen harness. The [driver snapshot](../../../experiments/results/e6-fixture-v131-20261214/driver-sources.json) records collection separately. The scorer reads the three raw exports and manifests. The exposure counts above come from joining each arm’s `runtime.json` by analysis and query ID and counting `recovery.completed` and `generation.completed` events.

```sh
set -e
p=experiments/results/e6-fixture-v131-20261214
tmp=$(mktemp -d)
apps/api/.venv/bin/python experiments/scripts/e6_recovery_scoring.py "$p" --out "$tmp/summary.json"
cmp "$p/summary.json" "$tmp/summary.json"
cmp "$p/summary.holm.json" "$tmp/summary.holm.json"
```
