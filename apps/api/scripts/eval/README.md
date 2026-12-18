# API answer and abstention probes

[eval_set.py](eval_set.py) contains four documents and 33 probes. For the 27 answerable questions, [eval_accuracy.py](eval_accuracy.py) looks for expected text. The six remaining questions test abstention. A substring match alone cannot establish factual accuracy. The [application baseline](../../../../docs/evaluation/methodology.md) uses a separate seven-document fixture.

## Run one configuration

Start a disposable API with storage and your chosen provider. The harness registers or reuses a benchmark account, uploads the corpus into a new knowledge base and waits for indexing. Use `--kb-id` only for a compatible existing knowledge base.

From the repository root on macOS or Linux, run the following once per fresh output path. In PowerShell substitute `.\apps\api\.venv\Scripts\python.exe` for the interpreter.

```bash
apps/api/.venv/bin/python apps/api/scripts/eval/eval_accuracy.py --out eval_accuracy_v2_local.json
```

Use `--provider` and `--model` to request a specific model. Check the server logs to confirm what ran. Keep raw outputs private.

## Historical Ollama matrix

[run_matrix.sh](run_matrix.sh) runs six named Ollama configurations. For example, `bash apps/api/scripts/eval/run_matrix.sh gemma3_1b` selects one label. Use an isolated checkout with MongoDB and Ollama running and API port 8000 free. The driver starts its own API, temporarily edits `apps/api/config/models.yaml` and overwrites matching `apps/api/eval_accuracy_v2_<label>.json` files. It attempts to restore the file on exit and **leaves an API running with deep reasoning enabled** after normal completion. Stop that process and check your working tree before resuming development.

| Label | Model | What it varies |
|---|---|---|
| `gemma3_1b` | `gemma3:1b` | Reference Ollama run |
| `gemma3_rerank` | `gemma3:1b` | The ONNX cross-encoder reranker ON |
| `gemma3_temp0` | `gemma3:1b` | Greedy decoding (`temperature: 0`) |
| `gemma3_ctx3` | `gemma3:1b` | Three context chunks instead of five |
| `qwen3_1_7b` | `qwen3:1.7b` | The deep-reasoning model, verifier thinking ON |
| `qwen3_nothink` | `qwen3:1.7b` | Verifier thinking off |

## Reading v2 results

Read `n_scored`, per-kind counts and `unscored_status_counts` before comparing percentages. The harness scores completed or abstained responses without a service failure diagnosis. If every request fails, quality is unknown. `mean_scored_latency_ms` includes polling and excludes unscored attempts.

Retrieval uses substring matches in served evidence. `recall_at_k` counts probes with a hit. `mrr` uses response order. Empty evidence counts as a miss, while unavailable evidence leaves the denominator. Keep results from older scoring versions separate.
