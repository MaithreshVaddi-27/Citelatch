# E2 local pilot · Withheld answers and recovery behavior

**2026-12-14 · P05 remains blocked.** This review explains the recorded decisions for the 34 questions B2 answered and T-Full-local withheld. It preserves the [failed coverage decision](p04-e2-feasibility.md). The subset was selected by outcome. It cannot measure answer quality, verifier accuracy or the causal effect of recovery.

## Why the system withheld 34 answers

| Decision reached | Questions | Evidence |
|---|---:|---|
| Support fraction below 80% | 22 | Each had neutral claims. None had contradicted or unchecked claims. Eleven were UNCERTAIN and eleven FAILED. Only TRUSTED prose passes the grounding gate. |
| Responsiveness check | 2 | The query–answer token check runs first. Index 616 had two supported claims. Index 746 also had an unchecked claim. Both carried LOW_COVERAGE. |
| Contradiction fraction above 20% | 5 | Each had one contradicted claim among two to four claims. This diagnosis takes precedence over a low support fraction. |
| Unmatched verifier citation | 4 | At 233, 570, 777 and 794 a decisive verifier label had no mapped evidence ID. Each became UNCHECKED and triggered VERIFICATION_UNAVAILABLE. The records do not establish an outage. |
| No claims after decomposition | 1 | At 859 both generations recorded claims.empty despite three served contexts. The corresponding log records two decompositions with count zero. |

The [case table](p04-e2-withheld.csv) uses zero-based ASQA indices. It includes final claim counts and counts of generation and recovery events. The two LOW_COVERAGE paths together account for 24 cases. Five questions had an unmatched citation including 746. Counting that question again would inflate the total.

[Verdict selection](../../../apps/api/app/rag/verification/verdict.py) checks responsiveness before unchecked claims. [Citation mapping](../../../apps/api/app/rag/verification/pipeline/orchestrator.py) requires verifier evidence for supported and contradicted claims. The saved explanation replaces the original verifier explanation when mapping fails. Missing, malformed and out-of-range segment references cannot be distinguished from these records. The [grounding gate](../../../apps/api/app/services/pipeline.py) withholds untrusted prose. The historical JSONL does not include the original withheld drafts. Retain these checks and avoid tuning thresholds against this sample.

## What recovery did in pilot version 1.30

- For all 24 low-coverage cases and five conflicts, both recovery visits switched from expanded retrieval to regeneration because the three-chunk budget was already full. Only the first visit led to another generation. The [retrieval node](../../../apps/api/app/rag/agent/graph/nodes/retrieval.py) reuses saved chunks in that path. This does not exclude separate claim-targeted lookups during verification.
- At 233, 570 and 777 the rewrite was empty or uninformative. Each stopped after one generation. At 794 a rewrite led to one extra generation. Index 859 also generated twice. Across the 34 cases, 31 generated twice and three generated once.
- Across all 120 T-Full-local rows, 33 recorded two generation completions and 87 recorded one. The configured cap of two did not yield two extra generations. No recovery effect can be inferred from those frequencies.

The [graph edges](../../../apps/api/app/rag/agent/graph/edges.py) check the cap before recovery. The [recovery node](../../../apps/api/app/rag/agent/graph/nodes/recovery.py) increments the counter, prepares a strategy and checks the cap again before another retrieval. In version 1.30, equality restored the last verification. The original [exhaustion test](../../../apps/api/tests/test_recovery_loop.py) expects two total retrievals at cap two. This counting convention matters for the study design.

### Reproduce with the existing offline graph fixture

Run from the repository root. The fixture supplies repeated contradicted claims, mock storage and instrumented retrieval and generation. It exercises the actual graph routing. Each tuple gives recovery visits and extra generations.

```sh
cd apps/api
.venv/bin/python - <<'PY'
import asyncio, os, runpy
from contextlib import ExitStack
from unittest.mock import patch

t = runpy.run_path("tests/test_recovery_loop.py")
async def check(cap):
    with patch.dict(os.environ, RECOVERY_MAX_ATTEMPTS=str(cap)), ExitStack() as stack:
        graph, calls = t["_compiled_graph"]()
        for mock in t["_patched_runtime"]([t["CONTRADICTED_CLAIM"]] * 4):
            stack.enter_context(mock)
        state = await graph.ainvoke(t["_initial_state"]())
        assert state["diagnosis_type"] == "EVIDENCE_CONFLICT"
        return state["attempts"], calls.count("generation") - 1

observed = [asyncio.run(check(k)) for k in (0, 1, 2)]
print(observed)
expected = [(0, 0), (1, 0), (2, 1)] if t["get_model_config"]().config_version == "1.30" else [(0, 0), (1, 1), (2, 2)]
assert observed == expected
PY
```

### Evidence boundaries

The [preflight](../../../experiments/results/e2-local-p04-ec7311a/preflight.json), four run manifests and JSONL passed `arm_manifest.read_arms`. The case table joins the B2 and T-Full-local terminal rows on the verified sample. Claims, diagnosis and stage timings come from JSONL. The last two log-derived counts, `downgrades` and `rewrite_rejected`, use exact recovery message prefixes joined by analysis ID and request ID. Each of the 34 analyses matched a distinct request. The local log `pilot-T-Full-local-1797182055464784000.log` has SHA-256 `0d95c106d8f5227e0be5c1358bd9f44eabfd0dfe765798772d17cd0ffe12783c`. It is temporary and has not been copied into the repository. Those two columns and decomposition log counts require that log for independent reproduction.

## P05 readiness and draft claim updates

The [formal design](../research-readiness/benchmark-and-experiment-design.md) requires 400 ASQA items or a frozen subset of at least 300 for E6. This pilot has 120 and uses the generator for verification. The P05 stop condition (preserved in Git history under `codex-prompts/P05-ablations-statistics.md`) applies to missing formal P04 evidence. A complete local feasibility pilot cannot close G3 or G5.

- **C1 / H1.** Report same-model delivery behavior only. The refused cases lack independent judgments. No comparative factuality claim.
- **C4.** Describe the measured intervention as recovery-node visits. The fixture produced zero, zero and one extra generations at caps zero, one and two. The [presets](../../../experiments/scripts/run_experiment.py) for zero and one also turn fused verification on relative to T-Full-local. The proposed contrast would change two factors. Hold verification mode fixed and verify actual exposure before collecting any new data.
- **C2.** The integrity mechanism still lacks a controlled tamper study. No empirical catch-rate or false-positive claim.

**Original decision request.** Keep the current runtime and explicitly study recovery visits, or redefine the cap as the number of additional generations. For an experiment about retries, prefer the latter with separate offline regression checks for exhausted budgets, restored verdicts and actual generation counts. This can increase latency and model calls. It requires a new version and new comparable data. Preserve the old observations. Neither option authorizes another sweep.

**D-019 update · 2026-12-14.** The owner approved additional generation rounds. Version 1.31 allows the final retry. The offline fixture now yields zero, one and two additional generations under persistent contradiction. All study observations above remain version 1.30. The P05 prerequisites remain open.
