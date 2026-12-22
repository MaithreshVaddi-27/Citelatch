# Deployment runbook

Use this procedure when a deployment fails verification. It describes a drill. Record the actual results separately. See the [deployment checklist](deployment-guide.md) and [configuration reference](README.md).

## Preconditions

- A release is deployed as an immutable image tag (for example `citelatch-api:1.2.3`).
- The previous known-good tag is recorded in the deployment log.
- Database migrations are expand-only or have a tested contract-down path.
- The model cache volume is independent of the image, so rolling back code does
  not roll back the ONNX weights.

## Health checks

| Endpoint | Auth | Use it for |
|---|---|---|
| `GET /api/v1/health` | No | Informational probe. **Always returns HTTP 200** — read the `status` field (`ok` / `degraded`) in the body, not the status code. |
| `GET /api/v1/health/ready` | No | The real go/no-go gate. Returns 503 when MongoDB or Qdrant is degraded. |
| `GET /api/v1/health/detailed` | Bearer token | Post-deploy triage: services, active models, hardware profile, NLI counters. |
| `GET /api/v1/metrics` | Public only in development | Elsewhere use `X-Metrics-Token` with the configured token or a valid bearer credential. |

## Rollback procedure

1. Freeze writes: stop the job worker / analysis intake, or enable maintenance
   mode. Do not roll back while an analysis is mid-pipeline.
2. Record the failing release tag, the request IDs (`X-Request-ID`) and the
   first error timestamp. Logs are structured; correlate on `request_id`.
3. Redeploy the previous image tag. Do not rebuild: use the exact digest that
   was previously verified.
4. Probe readiness before restoring traffic:

   ```bash
   curl -fsS http://localhost:8000/api/v1/health
   curl -fsS -o /dev/null -w '%{http_code}\n' http://localhost:8000/api/v1/health/ready
   ```

   `/health/ready` must return 200. A 503 means MongoDB or Qdrant is degraded;
   do not proceed.

5. Re-enable intake and replay one known query against a known document. The
   expected result is a completed analysis whose evidence item has
   `integrity_status: VERIFIED` (the SHA-256 audit passed) and whose claim
   verdict is `SUPPORTED` (the retrieved evidence backs the claim). `VERIFIED`
   and `SUPPORTED` are two different fields — do not expect one to stand in
   for the other.
6. Confirm the rollback in the deployment log with the old tag, the new tag,
   the operator and the verification result.

## Common issues during a rollback

| Symptom | Cause | Fix |
|---|---|---|
| `/health/ready` returns 503 right after redeploy | MongoDB or Qdrant failed a health check | Check connectivity, credentials and storage configuration on the restored release before retrying. |
| Frontend loads but every call fails with a CORS error | `CORS_ORIGINS` does not match the live frontend origin | Set `CORS_ORIGINS` to the exact origin (scheme + host + port) and redeploy. |
| Backend boots but every analysis fails at the provider step | The local LLM server is not running next to the new instance | [Open Llama App](../../README.md#open-llama-app) if selected. Check that the new API instance can reach the model endpoint. |
| Analyses return 429 `RATE_LIMITED` | The default limit is 240 requests per minute across routes and per route for each client | Expected behaviour. Wait for the window to roll over, or raise `RATE_LIMIT_PER_MINUTE` for a measured run. |
| Embeddings fail with "ONNX model not found" | The model cache volume was not mounted into the new container | Mount `apps/api/.model_cache` read-only, or run `python scripts/setup/bootstrap.py` on the host. |

## Drill cadence

Run this procedure against staging before each public release and once per
quarter on production. A rollback that has never been executed is not a
rollback plan.
