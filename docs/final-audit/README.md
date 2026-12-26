# CiteLatch Final Audit

> **Superseded snapshot (2026-12-24, `config 1.36`):** Preserved for history. See [docs/audit-2026-12-25/README.md](../audit-2026-12-25/README.md) for the current `config 1.39` status (`Q1` ratified **TMLR** / **JORS**, `F-01`–`F-21` hardening, `P1-6` live-store CI, and `CI 11/11` green on `75f4fd6`).

**Date:** 2026-12-24  
**Branch:** `feature/citelatch-rebrand`  
**Config version:** `1.36` (`apps/api/config/models.yaml`)

This folder holds the final audit of CiteLatch. Historical reports live in [docs/archive/](../archive/README.md) (`agent-handoff/`, `research-readiness/`, and `research/`), preserved untouched for provenance.

## Status at a glance

| Gate | Status | Summary |
|---|---|---|
| **PRODUCT READY** | **READY** | All 1,176 backend tests and 134 frontend tests pass, CI `11/11` and Security green on `507c114`, all 4 providers (`ollama`, `mlx`, `llama-app`, `gemini`) verified live, `npm audit` 0 high/critical vulnerabilities, and `9/9` browser UI routes clean. |
| **REPOSITORY CLEAN** | **READY** | Active code, DB defaults, cookies, metrics, MCP tools, Docker, CI, lockfiles, license, `.env`, and docs use CiteLatch. Obsolete prompt templates removed, 0 broken links, clean `git status`. |
| **RESEARCH VALIDATED** | **NOT READY** | Every number in `docs/research-paper/main.tex` matches its saved JSON summary and all 15/15 URLs resolve `HTTP 200 OK`, but formal evaluation (`D-017`/`D-028`), larger `n`, and raw dataset replay in this clone are still incomplete. |
| **JOURNAL SUBMISSION READY** | **NOT READY** | Target journal is undecided (`Q1`), paired blinded human evaluation (`Q7`) has a draft protocol but zero collected labels, and formal collection remains on hold (`D-017`/`D-028`). |

## Files in this folder

- [baseline.md](baseline.md): Git state, HEAD before edits, untracked files, and initial check results.
- [research-audit.md](research-audit.md): Manuscript check, artifact cross-verification, limits, and citation notes.
- [product-audit.md](product-audit.md): Architecture, CI, security, environment fixes, and known model caveats.
- [repository-cleanup-manifest.md](repository-cleanup-manifest.md): Cleanup decisions and executed actions.
- [corrections-log.md](corrections-log.md): Exact changes applied during the audit.
- [remaining-issues.md](remaining-issues.md): Open owner decisions, research blockers, and deferred items.
- [reproducibility-checklist.md](reproducibility-checklist.md): Environment, hashes, and reproduction boundaries.
- [journal-readiness.md](journal-readiness.md): Journal scope, checklist, and submission gaps.
- [final-verification.md](final-verification.md): Final verification results, live provider probes, and GitHub Actions status.
- [evaluation-report-2026-12-24.md](evaluation-report-2026-12-24.md): Consolidated multi-dataset evaluation report (`v1.36`) and 4-provider prompt A/B matrix.
- [agent-handoff-review.md](agent-handoff-review.md): Review and disposition of all handoff files.
- [human-eval-protocol.md](human-eval-protocol.md): Draft paired, blinded two-slot annotation protocol for Q7 (uncollected).
