# Baseline Snapshot

Captured **before** any edits on **2026-12-22**.

## Git State

- **Remote:** `origin` → `https://github.com/MaithreshVaddi-27/Citelatch.git`
- **Branch:** `feature/citelatch-rebrand` (tracking `origin/feature/citelatch-rebrand`)
- **HEAD:** `c90994d8d025c2d47509dd403ee44473e6924385` (`Give dashboard setup one primary action and reuse CI accounts on browser retries`)
- **Tracked diff:** Empty (0 modified tracked files)
- **Active config version:** `1.33` (`apps/api/config/models.yaml`)
- **Paper snapshot SHA:** `997d29bb3cd9299d3b6d009aba76701fbf92cf22` (verified present as `commit` in local Git history)

## Pre-Existing Untracked Files (17 — Preserved Untouched)

- `docs/agent-handoff/48h-execution-plan.md`
- `docs/agent-handoff/HANDOVER-TO-CODEX.md`
- `docs/agent-handoff/codex-prompts/P00-handoff-verification-UPDATED.md`
- `docs/agent-handoff/codex-prompts/R01-entry-prompt.md`
- `docs/agent-handoff/codex-prompts/R02-docs-reconciliation.md`
- `docs/agent-handoff/codex-prompts/R03-correctness-security.md`
- `docs/agent-handoff/codex-prompts/R04-evaluation-methodology.md`
- `docs/agent-handoff/codex-prompts/R05-controlled-experiments.md`
- `docs/agent-handoff/codex-prompts/R06-llama-app-live-stack.md`
- `docs/agent-handoff/codex-prompts/R07-product-release-audit.md`
- `docs/agent-handoff/codex-prompts/R08-manuscript.md`
- `docs/agent-handoff/codex-prompts/R09-kbs-preflight.md`
- `docs/agent-handoff/codex-prompts/R10-final-release-gate.md`
- `docs/agent-handoff/document-inventory.md`
- `docs/agent-handoff/recovery-baseline.md`
- `docs/agent-handoff/unresolved-decisions.md`
- `docs/engineering/manual-ui-review-2026-12-17.md`

## Baseline Automated Checks

| Check | Result |
|---|---|
| `pytest apps/api/tests -q` | 1 failed (`test_hardware.py::test_get_optimal_torch_device`, `cpu` vs `mps` in sandbox), 1,168 passed, 9 warnings, 84.08% coverage (floor 78%). Editable install resolved through stale `TrustRAG` directory path. |
| `ruff check apps/api/app apps/api/tests apps/api/scripts scripts` | PASS (`All checks passed!`) |
| `ruff format --check apps/api/app apps/api/tests apps/api/scripts scripts` | PASS (`238 files already formatted`) |
| `bash scripts/checks/typecheck_ratchet.sh` | PASS (0 errors in 133 source files, ceiling 0) |
| `scripts/checks/apply_ports.py --check` | PASS (exit 0) |
| `scripts/checks/check_token_drift.py` | PASS (14 chart values match token layer) |
| `npm --prefix apps/web test -- --run` | PASS (26 files, 134 tests passed) |
| `npm --prefix apps/web run lint` | PASS (`--max-warnings 0`) |
| `npm --prefix apps/web run build` | PASS (2.18 s) |
| `ruff check experiments/scripts --statistics` | 99 errors (outside CI scope) |
| Local markdown link scan (`docs/**/*.md`, 143 files) | 4 broken local-only links |
| Tracked secret-pattern scan | 0 matches |
