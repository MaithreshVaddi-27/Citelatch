# R03 · Local setup, correctness and security review · 2026-12-16

**Mac checks passed. Windows and Linux execution pending.** Reviewed the working tree based on `a179939`. No publication, formal evaluation or live-stack clearance follows. The owner's platform and README request extended the review to setup, tooling and the existing CI workflow.

## Findings and fixes

No P0 failure reproduced. The existing CE regression passed unchanged. It checks every mapped score including 7 across an empty response and the 1,024-pair boundary (apps/api/tests/eval/test_evaluation_harness.py:20–29). This is a synthetic ownership contract.

| Priority | Reproduction and observed behavior | Correction and expected result |
|---|---|---|
| P1 | With the R01 environment and an empty MODEL_CACHE_DIR, run the bootstrap below. R01 recorded a 404 using the embedding revision for the cross-encoder. Retrying with the reranker revision exposed an unsupported optimize_model argument and a shape inference error. Bootstrap still returned success. | scripts/setup/ensure_onnx_models.py:143–181 and apps/api/app/rag/retrieval/onnx_reranker.py:242–299 use the reranker pin, dynamic TorchScript export and supported INT8 conversion. Stage the graph alongside the destination so conversion failure preserves prior weights. Retest when upgrading PyTorch because its legacy exporter is deprecated. |
| P1 | From apps/api run `python -m pytest -q --no-cov tests/test_setup_models.py` using the project environment. Before the fix, four cases failed. Failed conversion, a corrupt graph and skipped export could appear successful. | scripts/setup/ensure_onnx_models.py:220–283 now returns nonzero on export errors and checks embedding normalization and finite reranker outputs for two inputs. SKIP_ONNX_EXPORT verifies existing files. A cached model passing inference alone does not establish its quantization or provenance. |
| P1 | `bash scripts/checks/typecheck_ratchet.sh` printed PASS after mypy aborted on a Python 3.12 NumPy stub with the target forced to 3.11. | apps/api/pyproject.toml uses the active Python target. CI still checks 3.11. scripts/checks/typecheck_ratchet.sh propagates fatal exits and unmatched failures. Verified an artificial dependency parser failure exits 2 and the actual 3.12 check succeeds. |
| P2 | `tests/test_serve_launcher.py::test_doctor_accepts_external_mongo_without_ollama` failed with MongoDB listening but no local mongod or Ollama binary. The interpreter probe accepted 3.13. | scripts/serve.py:289–316,377–410 checks the project's interpreter range and accepts an existing MongoDB listener. Ollama is optional. A TCP listener is a reachability check only. |
| P2 | Windows instructions used -Detach, while argparse expects --detach. Redirected console output may use a legacy code page. | scripts/serve.ps1 prefers the project interpreter and forwards native arguments. scripts/setup/bootstrap.py prints platform-specific commands and ASCII status messages. README.md documents the shared installation and explicit shell commands. .github/workflows/ci.yml adds launcher and offline contracts on macOS and Windows plus a PowerShell help invocation. |

## Verification record

From the repository root on macOS arm64 with Python 3.12.16 and the previously downloaded model snapshots, set MODEL_CACHE_DIR to a fresh temporary directory containing a space. Keep these overrides local to that check.

```bash
export MODEL_CACHE_DIR="$(mktemp -d "/private/tmp/trustrag check.XXXXXX")"
export HF_HUB_OFFLINE=1 ORT_DISABLE_TELEMETRY=1 OMP_NUM_THREADS=2 PYTHONIOENCODING=cp1252
apps/api/.venv/bin/python scripts/setup/bootstrap.py --skip-discovery
apps/api/.venv/bin/python scripts/setup/bootstrap.py --verify
```

- Both commands exited 0. Independent ONNX checker passed. The 23,014,274-byte reranker graph contained MatMulInteger. ONNXCrossEncoder returned a higher score for the relevant synthetic passage and a finite singleton score. The normal R01 cache remained intact. No model download or research run in R03.
- Five new regression cases failed before changes and passed afterward. The launcher, bootstrap and evaluation harness selection passed 48 tests. From apps/api, `HF_HUB_OFFLINE=1 .venv/bin/python -m pytest -q --no-cov --tb=short -rs` on the host passed 1,101 with four optional cloud skips and nine warnings, exit 0. Sandbox run had one hardware disagreement (Metal visibility, test_hardware.py:42). No assertion was weakened. The skips require Tavily or Google GenAI. Warnings included native bindings and Qdrant test configuration.
- From apps/web, `npm test -- --maxWorkers=1` passed 113 tests. Lint and production build exited 0. Ruff lint and touched-file formatting, port drift, doctor prerequisites, cached bootstrap verification, mypy on 133 files, README local paths, anchors and Bash syntax, CI YAML parsing and git diff whitespace checks passed.
- The revised CI jobs have not run remotely. No PowerShell or Windows host was available. Docker remained stopped per owner direction. No native Linux, WSL, Intel Mac, live service, browser, load or cloud validation. Test logs apply to this working tree only.

## Pipeline review boundaries

- Ingestion concurrency is loop-local (apps/api/app/rag/ingestion/pipeline.py:40–46). Retrieval drops missing and orphaned documents (rag/retrieval/retriever.py:340–398). Generation and claim retrieval filter local evidence on VERIFIED (rag/agent/graph/nodes/retrieval.py:431–432, rag/verification/pipeline/retrieval.py:57–58). External material remains EXTERNAL_UNAUDITED. Hash agreement cannot certify source truth.
- Prompt fence handling appears in rag/generation/prompt.py:79–90,155–160. The citation sanitizer checks schemes, hostnames and IP literals without DNS resolution (services/search_service.py:38–74). Removed the blanket DNS pinning claim from README.md. No live external requests were used to test these controls.
- After decomposition and NLI, unchecked claims and nonempty answers without claims fail verification. Coverage uses a lower bound and contradiction rate an upper bound (rag/verification/verdict.py:373–435). Recovery stops on acceptance or exhausted attempts, time or budget (rag/agent/graph/edges.py:29–51). Same-model verification remains possible. No thresholds, frozen scorer logic or model routing changed.
- JWT validation uses the configured algorithm, issuer and audience (security/security.py:119–126). User and service credentials check revocation (api/deps.py:32–41,63,118). Cookie CSRF uses a double-submit comparison (api/csrf.py:47). Stream tickets are stored in MongoDB and consumed atomically (api/v1/analyses.py:34–54), correcting the older worker-local ticket description. Background work remains process-bound. Keep the single-worker deployment assumption.

These are scoped code and test observations. They do not certify a production deployment. R04 remains a separate owner-directed review. D-017 and D-028 still govern collection.
