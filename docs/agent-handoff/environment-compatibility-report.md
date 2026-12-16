# R01 environment compatibility · 2026-12-16

**PASS for local setup and discovery, 2026-12-16 follow-up.** The approved setup below supersedes the initial stop. The live application stack and reproducibility of an unattended fresh bootstrap remain unverified.

- Installed managed Python 3.12.16 at ~/.local/bin/python3.12. From apps/api, `uv sync --frozen --python 3.12 --extra dev --extra local-models` installed 155 packages. From apps/web, `npm ci --no-audit --no-fund` installed 529. npm blocked esbuild and fsevents install scripts. Vite and Vitest reported versions, esbuild transformed a sample and fsevents exposed watch. No policy override needed.
- Created ignored root .env exclusively with mode 0600, a new private JWT secret and AI_PROVIDER=llama_cpp. A settings load confirmed both stages resolve to the same default model and the registered loopback URL. No application or tracked configuration edits.
- Llama.app was already running on recheck. Its companion ~/.llama-app/llama listened on 127.0.0.1:9931. GET /v1/models returned HTTP 200 and server header llama.cpp. The three IDs were `LiquidAI/LFM2.5-1.2B-Instruct-GGUF:Q4_K_M`, `bartowski/Qwen_Qwen3-1.7B-GGUF:Q4_K_M` and `second-state/SmolLM2-1.7B-Instruct-GGUF:Q4_K_M`, initially unloaded. One approved synthetic POST /v1/chat/completions using the first ID, temperature zero, max_tokens 8 and stream false returned HTTP 200 in 1.099 s, matching model and one nonempty choices[0].message.content. No auth supplied. This establishes basic compatibility only. Leave streaming, timeouts, structured outputs and end-to-end tests for R06.
- `apps/api/.venv/bin/python scripts/setup/bootstrap.py --skip-discovery` returned 0 with embedding parity and L2 checks passing but reranker HTTP 404. apps/api/app/rag/retrieval/onnx_reranker.py:242–245 requests the embedding tokenizer pin. Only for the offline retry with the embedding already present, set HF_TOKENIZER_REVISION to the reranker pin from settings.py:154–160. Do not persist this override. The retry returned 0 despite rejecting optimize_model during quantization. Direct conversion of the resulting FP32 graph failed shape inference. scripts/setup/ensure_onnx_models.py:270–292 allows fallback, so inspect outputs.
- Local recovery used cached revision 233902d25c440f23af6f7d6e94d2946bac0bee0a with AutoModelForSequenceClassification and AutoTokenizer, CPU torch.onnx.export with dynamo=False, opset 17, dynamic batch and sequence axes for input_ids, attention_mask and token_type_ids, then ONNX Runtime quantize_dynamic with QInt8 and no optimize_model argument. Preserved intermediate FP32 files under ignored .model_cache. Verified MatMulInteger, ONNX checker, finite singleton and batch outputs from ONNXCrossEncoder and higher score for the relevant synthetic passage. R03 should reproduce and correct both exporter defects with tests before relying on fresh bootstrap.
- Active SHA-256 values are `528276efea3853e9dd72fdc9b8fea31c480d172199c8d1a8dbf5a6ff9f85afe3` for embeddings and `a971d8ec5264cb5d9a7925fdf9a05c08b2eb60fdb6bf07e61726482e6c4e8c4e` for the 23,014,171-byte INT8 reranker. Local setup only. No research freeze.
- `scripts/setup/bootstrap.py --verify` and `python3 scripts/serve.py doctor` exited 0. All nine prerequisites passed. MongoDB, Ollama, API and frontend were down. No app stack started. R02 documentation work may proceed under the owner's continuation. R03 and live studies require separate authorization.

## Initial observations before setup

**BLOCKED at first inspection.** Llama.app 0.51.1 is installed. No matching process or listening API was observed. Python 3.13.18 is outside the supported range. No runtime configuration change is justified yet.

The owner approved starting verification after P00. Applied the corrected entry check from codex-initial-review.md:103–119 and passive scope from :144–149. No prompt edits. HEAD and upstream matched a1799391723650e75b52d444be42e407248d9336 on feature/trustrag-refined. The 16 untracked files matched the P00 aggregate SHA-256. The three tracked changes were append-only P00 sections (+85/+2/+6), with nothing staged.

## Verified on this Mac

| Tool | Version and location |
|---|---|
| Python 3.11 / 3.12 | Neither on PATH. No matching Homebrew opt binaries, Python framework versions, pyenv installs or uv managed CPython directories found at the standard locations checked. |
| python3 | 3.13.18 at /opt/homebrew/opt/python@3.13/libexec/bin/python3. Requires ≥3.11 and <3.13 per apps/api/pyproject.toml:7. |
| uv | 0.13.16 at /opt/homebrew/bin/uv |
| Node / npm | v26.15.0 / 12.2.3 at /opt/homebrew/bin/node and /opt/homebrew/bin/npm |
| MongoDB | mongod v9.0.9 at /opt/homebrew/bin/mongod |
| Docker CLI | 29.10.2 build 57d3ebd at /usr/local/bin/docker. Daemon untested. |
| Ollama | /opt/homebrew/bin/ollama resolves to Cellar version 0.40.22 |
| MLX | ~/.local/bin/mlx_lm.server resolves to uv tool package mlx_lm 0.32.2 per dist-info |
| llama-server, llamacpp, llama-app | Absent on PATH |

Mac14,2 Apple M2 with 8 GiB RAM and 286 GiB available on 460 GiB. Versions for Ollama and MLX are installation metadata. Neither was launched.

| Repository or cache | Observation |
|---|---|
| apps/api/.venv, apps/web/node_modules | Both absent. apps/api/uv.lock and apps/web/package-lock.json present. |
| Root .env, apps/api/.env | Both absent. No local key comparison possible. Root .env.example documents JWT_SECRET, AI_PROVIDER, LLAMACPP_MODEL and LLAMACPP_BASE_URL at lines 29,65,70,81. README.md:148 calls for a private root JWT secret before startup. |
| apps/api/.model_cache, experiments/data | Both absent. No project ONNX files or frozen dataset payloads available there. |
| User caches | Eight Hugging Face model directories, six Ollama blobs. Neither ~/.cache/llama.cpp nor ~/Library/Caches/llama.cpp present. Counts do not establish usable weights or the app's own storage. |

## Llama App and provider compatibility

- /Applications/Llama.app/Contents/Info.plist gives build 261204.1151, version 0.51.1, bundle app.llama.Llama and executable Llama. No CFBundleGetInfoString. Process-name check found no Llama or mlx_lm matches. TCP listener inspection found none on 5173, 8000, 8080, 9931, 11434, 27017, 6335 or 6336 (config/ports.yaml:29–39).
- **Unknown** engine, router, actual port, auth, loaded files, model IDs, headers and latency. No identified running endpoint for GET /v1/models. No POST. Stopped before `python3 scripts/serve.py doctor` because both R01 stop conditions held. That command also contacts other services (scripts/serve.py:111–128,373–407).
- docs/architecture/specifications.md:92,440 and apps/api/config/models.yaml:28–37,65,119 specify native Apple Silicon auto-selection of MLX and a separate llama_cpp configuration. AI_PROVIDER takes precedence over LLM_PROVIDER. Generation and verification can use LLAMACPP_MODEL or LLAMA_CPP_MODEL. URL aliases are LLAMACPP_BASE_URL and LLAMA_CPP_BASE_URL (apps/api/app/config/model_config.py:78,116,151,279). The client factory uses settings.llamacpp_base_url (app/llm/model_registry.py:135), whose default derives from the port registry (app/config/settings.py:105,195–203). YAML alone cannot guarantee an endpoint change.
- Under apps/api/app/llm/providers, health.py:63–65,152–197 requests /v1/models with a 10-second client timeout, checks HTTP 200 and reads data[].id. A cache fallback may list models while disconnected. llama_cpp.py:85–86,114–144 appends /chat/completions, sends model, messages, limits and llama.cpp-specific options with stream false, optionally requests JSON and reads choices[0].message.content. No auth header specified there. The class default is 120 seconds (:49), while model_registry.py:253,296 passes configured timeouts of 180 seconds (models.yaml:94,123). Streaming compatibility remains unverified. This provider path requests a complete response.
- **Smallest conditional change** if discovery and later authorized generation pass, select AI_PROVIDER=llama_cpp in root .env. Only override LLAMACPP_BASE_URL with the verified loopback base ending in /v1 if it differs from http://127.0.0.1:9931/v1. Only set LLAMACPP_MODEL if needed using the exact served ID. No provider, YAML or port edits recommended on current evidence.

## Next gates

1. To finish R01, owner must identify an existing supported interpreter or authorize provisioning one, and have the intended local API running or authorize starting it separately. Keep one inference server at a time. Confirm the listener belongs to the app before loopback discovery. Obtain separate authorization for wider doctor checks and later generation.
2. R02 requires owner acceptance of the R01 findings and explicit R02-only direction. If accepting a partial report, explicitly limit work to documentation supported by current evidence. No setup is required for those edits. Leave runtime-dependent claims unverified.
3. Before R03/R06, obtain separate setup approval. From the root with a verified python3.12 (or python3.11), the README.md:148–177 sequence adapted for llama_cpp is below. Review any existing environment before writing. Bootstrap downloads require approval. Skip MLX installation for a llama_cpp-only test.

```sh
python3.12 -m venv apps/api/.venv
(cd apps/api && .venv/bin/python -m pip install -e ".[dev,local-models]")
(cd apps/web && npm ci)
[ -f .env ] || cp .env.example .env
apps/api/.venv/bin/python scripts/setup/bootstrap.py
```

Set a private JWT_SECRET before API start. R06 also requires approved MongoDB, Qdrant, model and stack arrangements, R03 disposition and explicit live test scope. No commands in this setup block were executed.
