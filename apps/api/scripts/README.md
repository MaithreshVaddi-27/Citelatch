# Backend checks

Choose the question you need to answer. These tools can create accounts, knowledge bases and analyses or exercise failure paths. Use a disposable database and approved provider. Follow the [local setup](../../../README.md#installation) first.

| Question | Tool |
|---|---|
| How long do API calls take? | [API benchmark](bench/bench_api.py) |
| Which pipeline stage takes the most time? | [Pipeline benchmark](bench/bench_pipeline.py) |
| What evidence did a previous run retrieve? | [Quality analysis](bench/analyze_quality.py) |
| Do expected phrases appear and does the system abstain? | [33-probe harness](eval/README.md) |
| Does the application flow work against a live API? | [Integration checks](verify/validate_integration.py) |
| What happens under concurrency or service failures? | [Resilience checks](verify/validate_resilience.py) |

Run Python tools with the API virtual environment. For example, from the repository root on macOS or Linux, inspect `apps/api/.venv/bin/python apps/api/scripts/bench/bench_api.py --help`. In PowerShell use `.\apps\api\.venv\Scripts\python.exe` as the interpreter.

The [launcher](../../../scripts/README.md) supports `serve --only backend --skip-ollama`. The older [Bash helper](start_local_services.sh) can also start MongoDB, Ollama and the API. Use only one launcher.

## Accounts and outputs

The [benchmark login helper](bench/bench_auth.py) reuses an account to avoid repeated registration. By default it caches credentials in `citelatch_bench_creds.json` under the system temporary directory. `BENCH_CRED_FILE` changes the path. Keep that file private.

Choose a fresh output path for each run. Inspect artifacts for credentials, identifiers and document text before sharing. Use the [27-question baseline](../../../docs/evaluation/methodology.md) for comparisons with the current application report.
