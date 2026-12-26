# Troubleshoot a local installation

Follow the [installation guide](../../README.md#installation) for your shell. Keep an existing root `.env`. Check the first failing step before changing several settings at once.

## Check the startup order

1. Follow the [root installation guide](../../README.md#installation) for locked dependencies and a private root `.env`. Keep an existing JWT secret. Replace the template value on a new installation.
2. [Choose one inference server](../../README.md#2-configure-local-inference). On an 8 GB laptop run one API worker and one server. For `AI_PROVIDER=llama_cpp`, [open Llama App](../../README.md#open-llama-app) or [run standalone llama.cpp](../../README.md#run-standalone-llamacpp) before the API. If port 9931 is busy, check which one is running. Clear any outdated `LLAMACPP_MODEL` and check the [model list](http://127.0.0.1:9931/v1/models).
3. [Bootstrap and launch](../../README.md#3-verify-and-launch) with the project interpreter. Run `doctor`, start the stack with `serve --skip-ollama --detach` for an independently managed inference server, then check `status`. Use `stop` only for launcher-managed services.
4. If the first analysis returns HTTP 422 about an unavailable model, check the exact model ID at the configured server's `/v1/models`. On a cold start (no discovery cache yet), the API waits up to four seconds for local model discovery (`ollama`, `mlx`, or `llama_cpp`) before yielding. If the server started later, refresh the provider list in the workbench or call authenticated `GET /api/v1/models/providers` and retry. A cached ID alone cannot confirm availability.

## Common symptoms

| Symptom | What to check |
|---|---|
| An import fails or Python 3.13 is rejected | Use the API virtual environment created by the locked Python 3.12 setup. Python 3.11 is also supported. For model export include `local-models`. |
| Windows cannot activate a virtual environment | Use the [PowerShell commands](../../README.md#3-verify-and-launch) directly. They call the environment’s interpreter and `npm.cmd`. |
| MLX is unavailable | Check for native Apple Silicon macOS. On Windows 11 use Llama App. On Linux or WSL use the Llama CLI or Ollama. On Intel Macs the locked export dependencies require a compatible alternative environment. |
| Bootstrap cannot find weights | Use [bootstrap verification](../../scripts/README.md#models). Check `MODEL_CACHE_DIR`, read permissions and available storage. A first export needs network access. |
| `doctor` reports a stopped service | Before startup this can be normal. Resolve failed prerequisite checks first. The launcher does not manage MLX, Llama App or standalone llama.cpp. |
| Port already in use | Check `scripts/serve.py status` and [ports.yaml](../../config/ports.yaml). Identify the existing process before stopping anything. |
| Health returns 200 but analyses fail | Read `/api/v1/health/ready` for MongoDB and Qdrant. Then check provider availability separately. The readiness probe never generates text. |
| Qdrant reports a locked or incompatible collection | Check for a second process using embedded storage. For a schema mismatch follow [safe re-indexing](README.md#indexing-and-recovery). Preserve the original data. |
| The dashboard says the API is offline | Leave `VITE_API_URL` and `VITE_API_BASE_URL` empty for native development. Restart Vite and check `/api` forwarding. In Docker check [host connectivity](README.md#docker-compose). |
| Login works until refresh | Check cookies, HTTPS and the site and API origins. Test the same-origin proxy before changing security settings. |
| The first question takes longer | Measure model load separately from warm inference. Check the [performance guide](performance-guide.md) before raising timeouts. |

## Gemini access

Follow the [cloud setup](../../README.md#optional-gemini-and-web-search), restart the API and use **Playground → Gemini → Check Gemini access**. The authenticated `POST /api/v1/models/gemini/check` checks the configured default model. Refreshing the provider list does not contact Google.

| Symptom | Next step |
| --- | --- |
| Missing adapter | Add the cloud extra to the same API environment used by the launcher. Include it again after an exact dependency sync. |
| Key missing | Check that the private root `.env` contains a nonblank `GEMINI_API_KEY`. A process environment variable can override it. Never paste a key into diagnostics. |
| HTTP 401 with `ACCOUNT_STATE_INVALID` | Check the owning Google account and project. Use a credential from an enabled project, restart the API and repeat the access check. |
| `CONSUMER_SUSPENDED` | Check the project status. Use an enabled project and restart the API after any key change. |
| Generation returns HTTP 503 | Retry later or explicitly choose another available model. The default is `gemini-3.5-flash-lite`. A successful metadata check cannot guarantee generation capacity. |
| Unknown or unavailable model | Compare the default and allowed IDs in `apps/api/config/models.yaml` with the models accessible to your project. |
| Metadata succeeds but generation fails | Check the selected model, quota and provider error. Use a synthetic prompt before sending private text. |
