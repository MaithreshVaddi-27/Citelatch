# Deployment checklist

Use this checklist to plan a staged deployment. A passing local run does not establish production readiness. Record the revision, image digest, model identities and previous working release before changing traffic.

## 1. Prepare storage and inference

- Provision MongoDB and Qdrant on private networks with authentication and backups. Test restoration on an isolated copy. Check [collection compatibility](README.md#indexing-and-recovery) before starting a new version.
- Export and verify both ONNX assets using the [setup commands](../../README.md#3-verify-and-launch). Supply the model cache to the API runtime. Confirm that the non-root process can read the weights and write its data directory.
- Choose an inference endpoint reachable from the API. Pin the model ID when reproducibility matters. Confirm it can generate a short answer. A model listing only confirms discovery.
- Review data sharing before enabling cloud inference, search or external tracing. If using Gemini or Tavily, include the `cloud` extra in the deployed API environment. The default [Dockerfile](../../apps/api/Dockerfile) omits it.

## 2. Configure the API

Use [environment settings](README.md#environment-variables) and a private secret store. Never copy a developer’s `.env` into an image. Set `APP_ENV=production`, a random `JWT_SECRET`, `MONGODB_URI`, `MONGODB_DATABASE`, `QDRANT_URL` and `QDRANT_API_KEY`. The [production validator](../../apps/api/app/config/settings.py) rejects a missing Qdrant key and placeholder signing secrets.

Terminate HTTPS at a trusted boundary. Restrict `CORS_ORIGINS` to the actual web origin. Configure `TRUSTED_PROXIES` only for forwarding proxies you operate. Check client identification, rate limits and streaming through the real proxy. Restrict direct access to databases and model servers.

## 3. Build the web app

Use Node.js 22 or later. Run `npm --prefix apps/web ci` and `npm --prefix apps/web run build` from the repository root. Publish `apps/web/dist`. Serve client routes through the SPA entry point without intercepting API routes or static assets. Preserve streaming for `/api/v1/analyses/{id}/stream`.

Route `/api` to the API under the same origin where possible. For a separate backend, read [browser session requirements](README.md#frontend-and-browser-sessions). Verify the built content security policy and apply the response headers on your hosting platform.

## 4. Verify before switching traffic

1. Check `GET /api/v1/health/ready`. HTTP 503 blocks rollout. Review authenticated detailed health and confirm the intended provider, model cache and storage.
2. Confirm anonymous requests cannot read protected data or production metrics. Test cookie writes after reloading the page. Check that a second test user cannot open the first user’s knowledge base.
3. Upload a disposable document and run the [two example questions](../../README.md#via-the-playground-ui). Review the answer, claims, evidence and trace. Confirm the second question does not produce an invented answer.
4. Record errors, memory and latency under representative traffic. Check that traces and logs exclude credentials and private text before sharing them.
5. If any required check fails, keep traffic on the working release and follow the [rollback procedure](deployment-runbook.md). Record the failed check and the revision you tested.
