# Model configuration and serving

Use [installation](../../README.md#installation) for the first run. The [model policy](../../apps/api/config/models.yaml) defines shipped defaults. The [environment template](../../.env.example) shows optional overrides.

## Choose the provider

The API selects MLX on native Apple Silicon macOS and llama.cpp elsewhere, including Linux containers. Set `AI_PROVIDER` to choose explicitly. A nonblank value overrides `LLM_PROVIDER` for both generation and verification. Selecting a provider does not start it. Check [model selection order](../../README.md#supported-llm-providers) before pinning IDs.

The generator and verifier can use the same model. For separate MLX verification, select a distinct discovered ID with `MLX_VERIFICATION_MODEL`. Check that the server loaded the intended weights. A configuration snapshot records the request, and an independent assessment still requires independent evidence.

## What to change first

| Goal | Setting or check |
|---|---|
| Reproduce a local result | Pin the available model, record its revision and check the API and server logs. Keep the KB and input hashes fixed. |
| Reduce local memory pressure | Start with one server and `LOCAL_LLM_MAX_CONCURRENCY=1`. Check [batch and thread limits](../deployment/performance-guide.md#concurrency-and-timeouts). |
| Test reranking | Verify both ONNX exports first. Set `RERANKER_ENABLED=true` and compare recall and latency against the same queries. The default uses hybrid fusion without reranking. |
| Diagnose verification failures | Inspect claim coverage before adjusting thresholds. Small and reasoning models skip fused verification. `FUSED_DECOMPOSE_VERIFY=0` disables it for eligible models too. |
| Enable Gemini | Follow [cloud setup](../../README.md#optional-gemini-and-web-search). Check credentials and quota with synthetic input before sending document text. |

## Historical Ollama measurements

The following record describes the earlier M2 8 GB evaluation. Preserve its model IDs and denominators when citing it. For later observations, read the [December 18 report](../engineering/backend-model-readiness-2026-12-18.md).

### Original scorecard

The original table below reports recall as 0.8889 alongside 24/24. Those values use inconsistent denominators. Preserve the row as historical evidence and exclude it from comparisons until the scoring inputs are reconciled. The separate [33-probe harness](../../apps/api/scripts/eval/README.md) uses a different corpus.

| Metric | Phase 0 Baseline (Gemma 3 1B) | Exp 1: Default Prod (Gemma 3 1B + CRAFT) | Exp 2: Deep-Reasoning (Qwen 3 1.7B + CRAFT) | Exp 3: Gemma 3 1B + MiniLM Reranker |
|---|---|---|---|---|
| **Completed Queries** | 24 / 27 (88.9%) | 24 / 27 (88.9%) | 24 / 27 (88.9%) | 24 / 27 (88.9%) |
| **Abstained Queries** | 3 / 27 (11.1%) | 3 / 27 (11.1%) | 3 / 27 (11.1%)* | 3 / 27 (11.1%) |
| **Retrieval Recall@8** | 0.8889 (24/24 answerable) | 0.8889 (24/24 answerable) | 0.8889 (24/24 answerable) | 0.8889 (24/24 answerable) |
| **Claim Support Rate** | 0.8750 | **0.8750** | **1.0000** | 0.7917 |
| **Citation Correctness** | N/A (unserialized) | **1.0000 (100%)** | **1.0000 (100%)** | **1.0000 (100%)** |
| **p50 Latency (ms)** | 6,164 ms | **6,899 ms** | **29,452 ms** (4.3x slower) | 6,989 ms (+90 ms) |
| **p95 Latency (ms)** | 14,028 ms | **17,549 ms** | **94,640 ms** (5.4x slower) | 16,840 ms |
| **Peak API RSS** | 2,410 MB | 2,480 MB | 3,820 MB | 2,510 MB |

*\*Note: Qwen 3 1.7B required recovery loop hardening to prevent answering adversarial/unanswerable queries (`q022`).*
