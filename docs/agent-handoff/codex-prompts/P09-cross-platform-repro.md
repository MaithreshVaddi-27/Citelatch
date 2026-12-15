# P09 — Cross-platform & reproducibility validation · Model: GPT-Sol executes, Astra judges

CRAFT: Context=V19 UNRESOLVEDs · Role=release engineer · Action=actually run live checks · Format=run logs · Target=evidence, not badges.

TOON:
objective: CONFIRMATION ONLY — live verification already executed 2026-12-13 (see execution-log live block: coverage 82.91% exit0, pip-audit clean, MLX TRUSTED 14.6s, llama.cpp abstained+recovery, k6 PASS p95 9ms, E2E auth/design/workflow-live green, Docker build 1.16GB + container healthy). Codex: re-run the same commands at its HEAD, diff results, fix only deltas/regressions; Windows CI leg is the only not-locally-run item (rely on CI job, cite run URL).
allowed: [no code unless blocking bug found (then minimal fix + test), docs/research-readiness/ run-log addendum]
prohibited: [suppressing exit codes, claiming pass from CI badge alone, parallel LLM servers on 8GB]
deps: [P03]
acceptance: [each check has dated log + exit code or explicit WAIVED with owner sign-off, coverage % recorded]
verification: [`docker compose config/up` or documented daemon absence, `npm run test:e2e` with stack up, `k6 run load-test/smoke.js`, full `--cov` run]
deliverables: [run-log addendum, execution-log entry]
stop: [daemon/stack unavailable after documented attempts — record BLOCKED, do not assume PASS]
