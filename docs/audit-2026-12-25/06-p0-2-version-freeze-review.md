# 06 — Independent Review & P0-2 Version Freeze Protocol

**Date:** 2026-12-25 · **Branch:** `feature/citelatch-rebrand` · **HEAD:** `68d3413` (`config_version: "1.39"`)
**Verdict at review time:** **DO NOT APPROVE THE FREEZE YET** — execute checklist A–E below first.

This document records the independent verification of the P0-2 freeze plan against primary repository sources (Git history, `models.yaml`, `baseline-freeze-20261225/`, `docs/evaluation/results/`, `experiments/results/`, `dataset-freeze-manifest.json`, `main.tex`, all venue drafts, and rebuilt PDFs). No prior audit report was trusted without verification.

---

## 1. Confirmed Findings (Independently Verified)

| Finding | Primary Evidence |
|---|---|
| **P0-1 relabeling is valid in source and PDFs** | `docs/research-paper/main.tex:235` and `docs/research-paper/submissions/ieee-access/ieee_access_draft.tex:114` say `configuration 1.33` / `config 1.33`. PyMuPDF confirms `CiteLatch_Research_Paper.pdf` (8 pp.) contains `configuration 1.33` twice and `0` hits for `1.36`; `CiteLatch_IEEE_Access_Draft.pdf` (3 pp.) shows `CONFIG 1.33` in Table III. |
| **Freeze rescue copies are byte-identical & checksum-valid** | `shasum -a 256 -c experiments/results/baseline-freeze-20261225/SHA256SUMS` returned **13/13 `OK`**. All 9 rescued JSONs match `docs/evaluation/results/` SHA-256 bit-for-bit. `baseline_v1.jsonl` (`72da9fb75048...`) and all 7 fixture corpus hashes match `apps/api/tests/eval/fixtures/corpus/`. |
| **Original baselines are gitignored** | `.gitignore:288` ignores `/docs/evaluation/results/*` (only `llama_cpp/manual-smoke-2026-12-08.md` is unignored). A fresh clone has none of the Dec 18 / Dec 23 / Dec 24 baseline JSONs. |
| **Zero Git tags exist** | `git tag -l` is empty. First commit `2097e59` is `2026-08-27 17:48:03 +0530` (~4 months before `2026-12-25`). |
| **Config/doc version drift is real** | `HEAD` (`68d3413`) is `config_version: "1.39"` (`apps/api/config/models.yaml:35`) with `max_recovery_attempts: 1` (`:273`), `llama_cpp` reverted to compact XML (`prompt.py:191-194`), and MLX plain prompt updated with `[Segment 1]` (`prompt.py:174`). Meanwhile `README.md:7` says `1.36` / "retry up to twice" (`:51`) / MLX & `llama_cpp` plain (`:280`); `CITATION.cff:28` says `1.0.0`; `pyproject.toml` & `package.json` say `0.1.0`; `final-verification.md:5` says `1.36`; `evaluation-report-2026-12-24.md:3` says `1.37`. |
| **Core pilot summaries match retained artifacts** | Checked `e6-fixture-v131-20261214/summary.json` (`config 1.31`, commit `ec7311a`, `20/27` delivered, `23/27` matched, Holm `p=1.0`), `e2-local-p04-ec7311a/coverage.json` (`config 1.30`, `B1=112, B2=117, B3=51, T-Full=83`), and `e4-paired-local-20261214-continued/summary.json` (`config 1.32`, `B2=30/30, T-Full=22/30`, SmolLM3 verifier). |
| **Dataset manifest check (35 entries)** | Against `experiments/data/`: **24 OK**, **5 MISMATCH** (all `timeqa/test_rows*.json`), **6 MISSING** (`freshqa/freshqa_sheet1.csv`, `hotpotqa-mrqa/validation.parquet`, 4 `rgb/*.json`). |
| **Raw `e4` JSONLs & landing-page JSONs are absent** | `e4-paired-local-20261214-continued/manifest.json` references `B2-records.jsonl` and `T-Full-records.jsonl` — both missing locally. `apps/web/src/components/landing/data/benchmarks.js:30` and `scenarios.js:22` cite `trustrag_baseline_reliability_phase1_1.29_20261106T130113Z.json` and `trustrag_baseline_mlx_1.28_20261105T085441Z.json` — neither exists anywhere in the repo. |

---

## 2. Disputed Findings & New Independent Catches

1. **Citation-correctness denominator trap missed by prior audit:**
   - `llama_cpp` v1.33 reports `citation_correctness = 1.0`, reported unqualified in `main.tex:235`, `README.md:361`, `ieee_access_draft.tex:120`, and `evaluation-report-2026-12-24.md:22`. **Only `2 / 19` completed answers** (`q007`, `q008`) were scored; 10 other completed answers printed literal placeholder `[Segment N]`, leaving `cited_segments=[]`.
   - `llama_cpp` v1.36 reports `0.5`, also over **only `2 / 15` completed answers** (`q007=1.0`, `q021=0.0`); 4 other completed answers printed literal `[Segment N]`.
   - By contrast, `ollama` v1.33 scored **19/19** (`0.7632`), and `mlx` v1.39 scored **16/19** (`1.0000`).
2. **Working tree is NOT just P0-1's 4 files:**
   - `04-roadmap-and-execution-sequence.md` lists P0-4 as future work and `02-technical-findings.md` calls F-03 active. Actually, the working tree already has **4 unstaged backend edits** deleting `POST /internal/ingest/document`:
     - `apps/api/app/api/deps.py`
     - `apps/api/app/api/v1/internal.py`
     - `apps/api/app/mcp/server.py`
     - `apps/api/tests/test_internal.py`
   - Freezing or committing with `git add -A` would silently bundle unapproved P0-4 behavior changes into P0-1/P0-2.
3. **`v1.39` claim in `models.yaml` has zero artifact backing:**
   - `apps/api/config/models.yaml:34` states `# 1.39: explicit end-of-sentence [Segment 1] rule in MLX plain prompt (0/10 -> 9/10 cited, 0 echoes, 0 XML leaks).`
   - No `v1.39` WikiContradict or `scratch/prompt_ab/` output exists anywhere in the repo or `docs/evaluation/results/`. Only the 27-query `baseline_v1` MLX v1.39 run exists.
4. **Weak provenance in `wikicontradict-20261223/` understated:**
   - Both `mlx_llama32_3b.json` **and** `mlx_llama32_3b_v135.json` lack `config_version` (not just `v135`).
   - `mlx_llama32_3b.json` has **2** completed records containing `<response>` tags (`q=59` and `q=70`, better stated as `2/2` completed answers rather than `1+`).
   - `ollama_granite42_3b.json` records `config_version: "1.34"` (not `"v1.34/v1.35"` as `evaluation-report-2026-12-24.md:32` implies) and omits raw `answer` text from `records`.
5. **Version mislabel scope in `softwarex_draft.tex`:**
   - `softwarex_draft.tex:130` labels Table 3 `(baseline_v1.jsonl, Dec 23)` without a config number (omission rather than explicit `1.36` mislabel), while `C1` (`:38`) and `§2.2` (`:92`) falsely claim current `llama_cpp` uses plain-text at `1.36` (reverted in `1.37`). Meanwhile `ieee_access_draft.tex` still says `"through config 1.36"` (`:32`), `"At config 1.36"` (`:64`), and `"config 1.36"` (`:141`).
6. **Stale `"7 pp."` / `"7 pages"` references:**
   - `CiteLatch_Research_Paper.pdf` is **8 pages** now, while `softwarex_draft.tex:4`, `ieee_access_draft.tex:3`, and `peerj_cs_guide_and_declarations.md:3` still say `7 pp.` / `7 pages`.
7. **TimeQA mismatch detail:**
   - All 5 `timeqa/test_rows*.json` files have **exact identical byte sizes** to the Dec 12 manifest (`1077370`, `1205508`, `913303`, `1232023`, `998424`), yet different SHA-256 digests and `mtime = 2026-12-23` (21 files in `experiments/data/` share that mtime). Indicates re-download/re-serialization or content churn without re-freezing.
8. **`evaluation-report-2026-12-24.md` license inaccuracy & `1.36/1.37` mixing:**
   - It lumps FreshQA, HotpotQA-MRQA, and RGB together as `NOASSERTION`, whereas `dataset-freeze-manifest.json` records FreshQA as `Apache-2.0 (canonical sheet unconfirmed)`, HotpotQA-MRQA as `untagged (unverified)`, and RGB as `NOASSERTION`.
   - It labels `v1.33` runs as `"kept in 1.37"` / `"restored in 1.37"` and `v1.36` MLX as `"1.36/1.37"`, mixing historical runs with unexecuted config versions.

---

## 3. Version-to-Evidence Mapping (`v1.30` → `v1.39`)

| Config | Key Commit(s) | Behavior Change | Retained Artifact(s) | Key Metrics (Exact) | Exact Commit Recorded in Artifact? |
|---|---|---|---|---|---|
| **1.30** | `ec7311a` | Native defaults; ASQA paired pilot | `experiments/results/e2-local-p04-ec7311a/coverage.json` | ASQA `n=120`: B1 `112`, B2 `117`, B3 `51`, T-Full `83` (raw JSONLs absent) | Yes (`preflight.json`: `ec7311a`) |
| **1.31** | `ec7311a` | Allow final configured retry | `experiments/results/e6-fixture-v131-20261214/summary.json` | `baseline_v1` `n=27` MLX Llama: `20/27` delivered, `23/27` matched, `0` discordant, Holm `p=1.0`, p50 `6.08/6.25/16.21s`, p95 `12.10/22.28/93.59s` | Yes (`preflight.json`: `ec7311a`) |
| **1.32** | — (manifest only) | Separate MLX SmolLM3 verifier | `experiments/results/e4-paired-local-20261214-continued/` | Wiki `n=30`: B2 `30/30`, T-Full `22/30` (raw `B2-records.jsonl` / `T-Full-records.jsonl` missing) | Config snapshot `1.32`; commit not in top-level `manifest.json` |
| **1.33** (Dec 18) | pre-Dec 23 | Prefer 3B locally, Flash-Lite | `docs/evaluation/results/backend-20261218/` *(gitignored, NOT in freeze dir)* | `before-baseline.json` / `guard-baseline.json` (MLX Llama): `17/10`, match `0.7407` (`20/27`), `Recall@8=0.9583` (`guard`), `cit=null` | **No** |
| **1.33** (Dec 23) | pre-`2e121aa` | 3-way local baseline | `baseline-freeze-20261225/baseline-20261223/` | Ollama `granite4.2:3b`: `22/27`, `3/3` abs, cit `0.7632` (**19/19**), p50 `13.81s`<br>Llama App `SmolLM3-3B`: `20/27`, `2/3` abs, cit `1.0` (**2/19**), p50 `10.75s`<br>MLX `Llama-3.2-3B`: `17/27`, `3/3` abs, cit `null` (**0/14**), p50 `6.14s` | **No** (UTC timestamps only) |
| **1.34** | `2e121aa` | Non-Mac `auto` → Ollama `granite4.2:3b` | `wikicontradict-20261223/ollama_granite42_3b.json` (and presumed `mlx_llama32_3b.json`) | Ollama: `5/10` comp, `4/10` abs, `1/10` fail, `both=2/one=2/neither=1`, p50 `23.84s`<br>MLX (unversioned): `2/10` comp, `7/10` degen, `2` XML `<response>`, p50 `18.19s` | **No** (`mlx` lacks `config_version`) |
| **1.35** | `6812631` | MLX plain-text sys prompt | `wikicontradict-20261223/mlx_llama32_3b_v135.json` | MLX: `6/10` comp, `4/10` abs (`2` degen, `2` low cov), `0` XML leaks, `one=3/neither=3`, p50 `11.17s` | **No** (lacks `config_version`) |
| **1.36** | `4eea934` | `llama_cpp` plain-text sys prompt | `baseline-freeze-20261225/baseline-20261224-v136/` | MLX `Llama-3.2-3B`: `21/27`, `3/3` abs, cit `null` (**0/18**), p50 `10.22s`<br>Llama App `SmolLM3-3B`: `16/27`, `2/3` abs, cit `0.5` (**2/15**), p50 `15.09s`<br>**Missing:** Ollama `v1.36` | **No** (`created_at` between `9cb690f` & `0a24ed4`) |
| **1.37** | `0a24ed4` | Revert `llama_cpp` to compact XML | **NONE** | No runs exist at `1.37` | N/A |
| **1.38** | `03550b1` | `max_recovery_attempts` `2 → 1` | **NONE** | No runs exist at `1.38` | N/A |
| **1.39** | `68d3413` (`HEAD`) | Explicit `[Segment 1]` rule in MLX plain prompt | `baseline-freeze-20261225/baseline-20261224-v139/` | MLX `Llama-3.2-3B`: `22/27`, `3/3` abs, cit `1.0` (**16/19**), p50 `10.07s`, p95 `28.60s`<br>**Missing:** Ollama `v1.39`, Llama App `v1.39`, Wiki `v1.39`, `0/10→9/10` prompt A/B | **No** (`created_at` 10 min after `68d3413`) |

---

## 4. Missing, Stale & Unverifiable Artifact Inventory

| Item | Status | Impact |
|---|---|---|
| `ollama@1.39` & `llama_cpp@1.39` (`baseline_v1.jsonl`) | **Missing** (regenerate) | Cannot report a complete 3-provider `v1.39` baseline table. |
| `v1.39` WikiContradict / `0/10 → 9/10` prompt A/B (`scratch/prompt_ab/`) | **Missing** | Unverifiable claim inside `models.yaml:34`. |
| `docs/evaluation/results/backend-20261218/` | **Gitignored / local-only** | Cited via `README.md:361` → Dec 18 doc; not in `baseline-freeze-20261225/`. |
| `experiments/data/timeqa/test_rows*.json` (5 files) | **Hash mismatch** (same byte size, mtime Dec 23) | Fails manifest verification. |
| `experiments/data/{freshqa,hotpotqa-mrqa,rgb}` (6 files) | **Missing locally** | Cannot replay from disk; document exclusion or re-acquire + hash. |
| `e4-paired-local-20261214-continued/{B2,T-Full}-records.jsonl` | **Missing locally** | Referenced by `manifest.json`; summary counts unreplayable from repo alone. |
| Landing-page `1.29` & `1.28` baseline JSONs | **Missing everywhere** | `benchmarks.js` and `scenarios.js` cite nonexistent files. |
| `README.md`, `evaluation-report-2026-12-24.md`, `final-verification.md`, `submissions/*` | **Stale** | Mixed `1.36`/`1.37` claims vs `HEAD` `1.39`; `llama_cpp` plain-text claim false since `1.37`; `"retry up to twice"` false since `1.38`; `"7 pp."` stale vs 8-page PDF. |
| `baseline-freeze-20261225/` | **Untracked & lacks `MANIFEST.json`** | `SHA256SUMS` omits `git_commit`, dirty flag, `security_v0.jsonl`, `fixtures/corpus/*`, `dataset-freeze-manifest.json`, and `citation_correctness` denominators. |

**Immutable (must NEVER be overwritten or relabeled):**
- `experiments/results/e6-fixture-v131-20261214/` (`v1.31`)
- `experiments/results/e2-local-p04-ec7311a/` (`v1.30`)
- `experiments/results/e4-paired-local-20261214-continued/` (`v1.32`)
- `experiments/results/r05-ragtruth-20261216/`, `verifier-fever-local-20261214/`, `ragtruth/`, `halueval/`, `ragbench/`, `wikicontradict/`
- `experiments/results/baseline-freeze-20261225/baseline-20261223/` (`v1.33`), `baseline-20261224-v136/` (`v1.36`), `baseline-20261224-v139/` (`v1.39`), `wikicontradict-20261223/` (`v1.34`/`v1.35`)

---

## 5. Reproducibility Assessment

| Axis | Verdict | Detail |
|---|---|---|
| **Checksum integrity of rescued baselines** | **PASS (local)** | 13/13 `SHA256SUMS` entries pass; exact match to `docs/evaluation/results/` and `baseline_v1.jsonl`. |
| **Fresh-clone replayability** | **FAIL** | `baseline-freeze-20261225/` is untracked; `docs/evaluation/results/` and `experiments/data/` are gitignored; `e4` raw JSONLs and `scratch/prompt_ab/` are missing. |
| **Code-to-result binding** | **PARTIAL** | `e2`/`e6` bind to `ec7311a`. All Dec 23–24 baselines lack `git_commit`; commit binding is inferred from timestamps only. |
| **Dataset provenance** | **PARTIAL / FAIL** | 24/35 match; 5 TimeQA mismatch (Dec 23 mtime, identical size); 6 missing; several mirrors lack verified licenses. |
| **Config/version hygiene** | **FAIL** | Four distinct version axes are conflated (`app 0.1.0`, `CITATION.cff 1.0.0`, `config_version 1.39`, paper snapshot `490021a`/`1.36`). |

---

## 6. Missing Verification (Not Performed at Review Time)

- Live CI status (`51575505329` at `68d3413`) and Security workflow status.
- Live external URLs (ACL Anthology, IEEE Access APC, JOSS eligibility).
- Test suites / runtime (`pytest`, `vitest`, `playwright`, local LLM servers).
- Regenerating `ollama@1.39` and `llama_cpp@1.39`.
- Root cause of `TimeQA` byte diffs vs Dec 12 manifest (old bytes not retained).
- Whether `e2` raw JSONLs exist outside the workspace.
- Full review/test of the 4 unstaged `internal.py` / `deps.py` / `mcp/server.py` / `test_internal.py` edits.

---

## 7. Risks of Freezing Before Completing Checklist

1. **Silent feature bundling:** Tagging the current tree bundles 4 unstaged `P0-4` API-deletion edits with P0-1 docs.
2. **Incomplete `v1.39` matrix:** Only MLX has a `v1.39` baseline; Ollama (`non-Mac default`) and `llama_cpp` have zero `v1.39` runs.
3. **Misleading citation metrics:** Freezing `llama_cpp`'s `1.0000` / `0.5000` without `(scored 2/19)` / `(scored 2/15)` invites immediate reviewer rejection.
4. **Unverified claims in `models.yaml` and drafts:** `models.yaml:34` cites `0/10 -> 9/10`, and `joss`/`softwarex`/`ieee`/`README` still cite `1.36` behavior reverted in `1.37`–`1.38`.
5. **Broken external replay:** Fresh clones still fail to reproduce `baseline_v1` history, TimeQA hashes, or landing-page benchmarks.

---

## 8. P0-2 Freeze Protocol (Checklist & Commands)

**Status:** `MOSTLY DONE (2026-12-25) — P0-1=f4baf46, P0-4=cf8aa61, P0-2=9fbcb8f committed; full 3-provider v1.39 baseline captured; tag gated on CI & remaining items below`.

### Step A — Separate working-tree changes (no mixing)
- [x] Verified (`test_internal.py` 2 passed, `ruff check` clean) and committed P0-4's 4 backend files separately as `cf8aa61` (`README.md:337` route listing also cleaned in `9fbcb8f`).
- [x] Committed P0-1's 4 files in their own isolated commit `f4baf46` (with `ieee_access_draft.tex` split to Table III caption only).

### Step B — Complete immutable rescue metadata
- [x] Created `experiments/results/baseline-freeze-20261225/MANIFEST.json` recording `config_version`, inferred commit range (`inferred_from_timestamp` for Dec 23–24; `9fbcb8f` / `git_dirty: false` for Dec 25 `v1.39`), `citation_correctness` denominators (`scored_qs / completed_qs`), and explicit `missing_cells`.
- [x] Kept `docs/evaluation/results/backend-20261218/` local-only (per `docs/engineering/backend-model-readiness-2026-12-18.md:62`) and marked it local-only/gitignored in `README.md` and `MANIFEST.json`.
- [x] Extended `SHA256SUMS` to 25 entries (`security_v0.jsonl`, 7 fixture corpus files, `dataset-freeze-manifest.json`, `MANIFEST.json`, all 8 `baseline_v1` JSONs, 3 Wiki JSONs).
- [x] No rescued JSON file altered.

### Step C — Regenerate missing `v1.39` cells (one server at a time)
- [x] Executed on clean commit `9fbcb8f` (`git_dirty=false`, disposable KB `6b2dfab7cdef68b0d6f4b03b`).
- [x] **Ollama `granite4.2:3b` (`v1.39`)**: `22/27 (0.8148)`, `3/3` abstentions, `cit_corr = 0.7632 (19/19)`, `p50 = 15.11s`, `p95 = 38.70s` → `baseline-20261225-v139/citelatch_ollama_granite42_3b_20261225_v139_1.39_20261225T052239199252Z.json`.
- [x] **Llama App `SmolLM3-3B-GGUF:Q4_K_M` (`v1.39`)**: `20/27 (0.7407)`, `2/3` abstentions (`q017`), `cit_corr = 1.0000 (2/19; 7 literal [Segment N])`, `MRR = 0.9792`, `p50 = 10.13s`, `p95 = 23.60s` → `baseline-20261225-v139/citelatch_llamacpp_smollm3_3b_20261225_v139_1.39_20261225T053306626564Z.json`.
- [ ] Optional: run `v1.39` WikiContradict `n=10` (`seed=42`) on MLX **or** qualify the unbacked `0/10 -> 9/10` comment in `models.yaml:34` (left untouched to preserve exact `models.yaml` hash match with `v1.39` runs).
- [x] Recorded `scored_qs / completed_qs` next to every `citation_correctness` figure.

### Step D — Reconcile version axes & documentation
- [x] Explicitly separated `software_version` (`0.1.0` / `1.0.0`), `config_version` (`1.39`), and historical pilot revisions (`1.30`–`1.36`).
- [x] Updated stale `1.36`/`1.37` text in `README.md`, `docs/final-audit/final-verification.md`, `docs/final-audit/evaluation-report-2026-12-24.md`, `docs/final-audit/research-audit.md`, `docs/research-paper/submissions/README.md`, `joss/paper.md:53`, `softwarex/softwarex_draft.tex`, `peerj-cs/peerj_cs_guide_and_declarations.md`, and `ieee-access/ieee_access_draft.tex`.
- [ ] Rebuild venue PDFs after `Q1` venue ratification + final tag.
- [ ] Resolve/decide TimeQA hash mismatch (5 files, same byte sizes, `mtime 2026-12-23`) and 6 missing data files.
- [ ] Push branch and verify green CI on the target commit before tagging.

### Step E — Freeze commit, tag & verification commands
```bash
git status --short
shasum -a 256 -c experiments/results/baseline-freeze-20261225/SHA256SUMS
grep -rnE "1\.36|through configuration 1\.36|retry up to twice" README.md docs/research-paper/ docs/final-audit/
grep -rnE "trustrag_baseline_reliability_phase1_1\.29|trustrag_baseline_mlx_1\.28" apps/web/src/
git tag -a baseline-v1.39-freeze -m "Freeze config v1.39 with rescued v1.33-v1.39 evidence"
```

### Acceptance Criteria
- Working tree clean; P0-1 and P0-4 separated into distinct commits.
- `baseline-freeze-20261225/` tracked with `MANIFEST.json` + extended `SHA256SUMS` passing from a fresh clone.
- Complete 3-provider `v1.39` baseline (`mlx`, `ollama`, `llama_cpp`) with explicit `git_commit` and `scored_qs / completed_qs` citation denominators.
- Every `v1.33` number labeled `v1.33`, every `v1.36` number labeled `v1.36`, zero `1.36` claims for `v1.37–v1.39` behavior.
- TimeQA mismatch documented/resolved; unbacked `0/10 -> 9/10` backed by an artifact or explicitly removed/qualified.
- Annotated Git tag pushed and CI green on that tagged commit.
