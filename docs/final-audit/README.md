# CiteLatch Final Audit

**Date:** 2026-12-22  
**Branch:** `feature/citelatch-rebrand`  
**Commits:** `ad1194c` (audit package, public rebrand, per-provider LLM launcher), `bae8d51` (full CiteLatch rename across DB, auth, metrics, MCP, packages, Docker, CI, and UI)  
**Config version:** `1.33` (`apps/api/config/models.yaml`)

This folder holds the final audit of CiteLatch. Older reports in `docs/agent-handoff/`, `docs/research-readiness/`, and `docs/research/` remain untouched for history.

## Status at a glance

| Gate | Status | Summary |
|---|---|---|
| **PRODUCT READY** | **CONDITIONALLY READY** | All 1,176 backend tests pass when run with GPU access (1,175 pass inside a sandbox without Metal), all 134 frontend tests pass, and lint, format, mypy, port-sync, token-drift, and build checks pass. A fresh live browser walkthrough is still worth running before tagging a release. |
| **REPOSITORY CLEAN** | **CONDITIONALLY READY** | Active code, DB defaults, cookies, metrics, MCP tools, Docker, CI, and public metadata use CiteLatch. All 153 docs markdown files have 0 broken local links, and local `.env` points to `citelatch_db`. The 17 pre-existing untracked handoff/review files remain untouched for owner review. |
| **RESEARCH VALIDATED** | **NOT READY** | Every number in `docs/research-paper/main.tex` matches its saved JSON summary, and the claims stay conservative. Formal evaluation (`E2`/`E3`/`E6`), blinded human annotation (`Q7`), and raw dataset replay in this clone are still missing. |
| **JOURNAL SUBMISSION READY** | **NOT READY** | Target journal is undecided (`Q1`), paired human adjudication is absent (`Q7`), and formal collection remains on hold (`D-017`/`D-028`). |

## Files in this folder

- [baseline.md](baseline.md): Git state, HEAD before edits, untracked files, and initial check results.
- [research-audit.md](research-audit.md): Manuscript check, artifact cross-verification, limits, and citation notes.
- [product-audit.md](product-audit.md): Architecture, CI, security, environment fixes, and known model caveats.
- [repository-cleanup-manifest.md](repository-cleanup-manifest.md): Cleanup decisions and executed actions.
- [corrections-log.md](corrections-log.md): Exact changes applied during the audit.
- [remaining-issues.md](remaining-issues.md): Open owner decisions, research blockers, and deferred items.
- [reproducibility-checklist.md](reproducibility-checklist.md): Environment, hashes, and reproduction boundaries.
- [journal-readiness.md](journal-readiness.md): Journal scope, checklist, and submission gaps.
- [final-verification.md](final-verification.md): Final verification results after the rename, security fixes, and CI checks.
- [agent-handoff-review.md](agent-handoff-review.md): Review of all 17 untracked handoff/review files and gaps in the tracked handoff pack.
