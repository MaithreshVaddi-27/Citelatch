# R06 · Live Llama App smoke test · 2026-12-16

**NO-GO for release.** Both terminal paths worked on Apple M2, 8 GiB, at `3d7c119`. One answer contained an unsupported statement that the verifier accepted. This is a single local reproduction. It cannot estimate frequency.

## What the user would see

The only source was [README.md](../../README.md) at the tested commit, uploaded unchanged as README.txt (SHA-256 `e374edd5723348f5af71e47ddb790b489cb7b6ca40853f2417a67b5344485cfd`). The API indexed 45 chunks with BGE small en v1.5 and embedded Qdrant. Web search was disabled. Both details included reranked snapshots. Times include submission and polling at one-second intervals.

1. “On what port did Llama App serve the configured model on the tested Mac?” completed in 7.29 s. The cited answer read “The Llama App served the configured model on port 9931. [Segment 2]” followed by “The limit is 30 days.” The [source](../../README.md#L190) gives 9931. Neither it nor any of the four evidence records states the limit. Both claims were marked SUPPORTED against the same evidence ID ending 8b63. The aggregate was TRUSTED, 1.0. The second sentence had no citation.
2. “What is the postal code of the TrustRAG project headquarters?” ended in abstention in 3.05 s. Three retrieval/generation passes, two completed recovery cycles and final retry_2 produced no claimed postal code. The diagnosis reported insufficient grounded evidence.

The [compact prompt](../../../apps/api/app/rag/generation/prompt.py#L194) contains the spurious sentence verbatim. Calling `_grounding_prompt` with the deployed provider and model confirmed selection of that example. Prompt copying is plausible. Causation remains untested. **Before release**, replace the factual example with citation syntax, add a regression covering unrelated uncited claims and check that the verifier cannot approve the unsupported duration. Test genuine duration evidence as a positive control. Avoid a phrase blacklist. A changed prompt requires a new freeze and separately authorized live validation.

## Reproduction and evidence

Environment only. Existing private AI_PROVIDER=llama_cpp, registry endpoint 127.0.0.1:9931/v1, config 1.32, same local LiquidAI/LFM2.5-1.2B-Instruct-GGUF:Q4_K_M for generation and verification. No product, settings or prompt changes. No downloads, cloud or Docker. The owner approved one stream and two analyses with retries.

A first direct POST /api/v1/analyses returned 422 before generation after successful ingestion. Its response body was not retained. An isolated AnalysisCreate check reported no discovered llama_cpp models. Startup [seeds from local caches](../../../apps/api/app/llm/providers/discovery.py), and llama-server CLI was unavailable. A fresh temporary account called authenticated GET /api/v1/models/providers first, then ingested the same bytes. Both submissions succeeded. This sequence is a workaround. Verify cold startup separately before attributing the 422 conclusively.

Used the [scoped HTTP helpers](../../../experiments/scripts/scoped_live.py) for registration, login, KB creation and digest-checked ingestion. Submitted knowledge_base_id, query and enable_web_search=false with default provider. Polled analyses and read detail and trace. Private temporary exports stay local.

| Analysis ID | SHA-256 of local detail JSON |
|---|---|
| 6b229de7b7394449843a8b5e | 3e3737048ca1ec0400fe4603ea869e273e43c9dfdbb0d537ae634ab7bb148127 |
| 6b229deeb7394449843a8b71 | 977bf6e9c2c125c360d056d6d40f3bedae4310e214585925aabb0948030dc5c2 |

## Live probes and limits

```sh
NO_PROXY='*' python3 scripts/serve.py doctor
curl --noproxy '*' -fsS --max-time 10 http://127.0.0.1:9931/v1/models
for url in 8000/api/v1/health/ready 5173/ 5173/api/v1/health/ready 9931/health; do curl --noproxy '*' -sS -o /dev/null --max-time 10 -w '%{http_code} %{time_total}\n' http://127.0.0.1:$url; done
curl --noproxy '*' -fsSN --max-time 60 -H 'Content-Type: application/json' -d '{"model":"LiquidAI/LFM2.5-1.2B-Instruct-GGUF:Q4_K_M","messages":[{"role":"user","content":"Reply only OK"}],"temperature":0,"max_tokens":8,"stream":true}' -w '\n%{http_code} %{time_total}\n' http://127.0.0.1:9931/v1/chat/completions
NO_PROXY='*' python3 scripts/serve.py status
```

Discovery showed three initially unloaded IDs. All four HTTP probes returned 200. The direct stream returned 200 in 1.416293 s with the requested model, OK delta, stop and [DONE]. The [application client](../../../apps/api/app/llm/providers/llama_cpp.py#L114) requests complete responses. Vite served the page and proxied readiness. Browser interaction and application token streaming remain untested.

**Failure checks.** After shutdown, check_llamacpp_status against closed loopback port 8000 returned disconnected. ChatLlamaCppClient wrapped connection refusal as ConfigurationError within a three-second guard. A separately injected httpx.ReadTimeout was also wrapped. Real slow inference and restart of the owner's server remain unverified. The subsequent live health check on 9931 connected and listed three models.

## Lifecycle

Doctor passed prerequisites. Pre-existing Llama PID 4640 stayed on 9931. A private temporary directory held the new MongoDB dbpath, embedded Qdrant path, logs and exports. MongoDB PID 10635 on 27017 used a 0.25 GiB WiredTiger cache. Uvicorn PID 10637 on 8000 and Vite PID 10638 on 5173 bound to loopback. Status showed all three up. Swap used before startup was 969.50 MiB and before shutdown 1069.81 MiB. RSS samples after streaming were 39,504 / 47,568 / 164,368 KiB in process order. These are snapshots, excluding inference workers.

The supervisor watched a private stop file with a ten-minute fallback. On signal it sent TERM only to its children and waited. Exit 0, Uvicorn shutdown complete, status showed MongoDB, API and frontend down. Listener inspection confirmed only the pre-existing 9931 listener among those four ports. Temporary files remain private for diagnosis. No release, formal collection or wider platform claim follows.
