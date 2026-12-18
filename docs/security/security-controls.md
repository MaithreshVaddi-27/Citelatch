# Security controls and their limits

Use this page to find the implementation and tests for a control. For a private report, follow [SECURITY.md](../../SECURITY.md).

## Sessions and access

| Boundary | Behavior | Check |
|---|---|---|
| Passwords | bcrypt uses cost 12. Registration checks complexity and rejects inputs over 72 UTF-8 bytes. | [Password handling](../../apps/api/app/security/security.py) and [registration schema](../../apps/api/app/api/v1/schemas/auth.py) |
| Login | The API returns a JWT and sets an HTTP-only access cookie and a readable CSRF cookie. The web client keeps the bearer token in memory. | [Auth routes](../../apps/api/app/api/v1/auth.py) and [HTTP client](../../apps/web/src/lib/httpClient.js) |
| Cookie writes | Cookie-authenticated mutations without a bearer credential must pass the CSRF check. Test session reloads as well as initial login. | [CSRF middleware](../../apps/api/app/api/csrf.py) and [tests](../../apps/api/tests/test_cookie_auth_csrf.py) |
| Token validation | HS256 tokens carry issuer, audience and expiry. User authentication checks revocation and account status. Service permissions are separate. | [Dependencies](../../apps/api/app/api/deps.py) and [internal routes](../../apps/api/app/api/v1/internal.py) |
| Login attempts | The API limits registration to three per hour and login to five per minute per client. Failed login records use MongoDB expiry and account and IP checks. | [Authentication service](../../apps/api/app/services/auth_service.py) and [auth tests](../../apps/api/tests/test_auth.py) |
| Request volume | A per-process fixed window covers the client across routes and per normalized path. Configure `TRUSTED_PROXIES` only for known proxy addresses. Multiple workers do not share this counter. | [Limiter](../../apps/api/app/api/rate_limiting.py) and [tests](../../apps/api/tests/test_rate_limiting.py) |

## Documents, inference and tools

- Check ownership on reads and writes, including snapshot and rollback paths. Exercise cross-user failures with separate disposable users. See [knowledge base routes](../../apps/api/app/api/v1/knowledge_bases.py).
- Treat uploaded files and retrieved instructions as untrusted. Format checks and size limits reduce risk. An optional scanner can be unavailable. Review [upload tests](../../apps/api/tests/test_kb_upload.py) and [red-team cases](../../apps/api/tests/test_redteam.py).
- [MCP](../../apps/api/app/mcp/server.py) runs over standard input and output. Review tool permissions before connecting an agent. [Search tests](../../apps/api/tests/test_search_mcp.py) cover search behavior.
- The [model policy](../../apps/api/config/models.yaml) bounds recovery and context. A stage deadline cannot stop every in-flight request. Budget provider use separately.
- A hash match indicates text integrity. A support label is a model judgment. Verify high-impact claims against the original document.

## Deployment and diagnostics

`GET /api/v1/health` and `GET /api/v1/health/ready` are public. Detailed health requires a user session. Metrics are public in development only. Elsewhere use a configured metrics token or a valid user or service bearer JWT. See [health routes](../../apps/api/app/api/v1/health.py) and [metrics tests](../../apps/api/tests/test_metrics.py).

[Application setup](../../apps/api/app/main.py) exposes Swagger UI, ReDoc and the OpenAPI schema only in development. Review CORS, TLS termination, forwarding and cookie behavior in the deployed environment. The [security workflow](../../.github/workflows/security.yml) runs dependency audits, Bandit and secret checks. Review findings before accepting any exception.
