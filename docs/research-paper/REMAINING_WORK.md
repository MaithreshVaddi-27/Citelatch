# CiteLatch: Claim-Level Verification and Selective Abstention in Local Retrieval-Augmented Generation

## Journal draft and evidence checklist

**Updated December 26, 2026 · Branch `feature/citelatch-rebrand` (`4de1553`) · Config `1.39` (`app 0.1.0`) · Author review required**

[Read the manuscript](CiteLatch_Research_Paper.pdf) (8 pp.) or edit [main.tex](main.tex). The paper asks whether allowing more retries changed which questions received an answer. Its central comparison covers 27 questions on one local setup. It cannot establish factual superiority, equivalence, or production readiness.

> **Status note (December 26, 2026):**
> - **CI & Security @ `4de1553`:** Green (`CI` 11/11, `Security` 4/4).
> - **Frozen `v1.39` 3-provider baseline:** Rescued with `MANIFEST.json` and 25/25 `SHA256SUMS` passing in [`experiments/results/baseline-freeze-20261225/`](../../experiments/results/baseline-freeze-20261225/).
> - **P0-1 (`v1.33` vs `v1.36` mislabel):** Corrected in `main.tex:235` and `ieee_access_draft.tex:114`; `CiteLatch_Research_Paper.pdf` rebuilt (8 pp.).
> - **E6 non-retried latency drift:** Recomputed directly from raw traces (`6.08 s → 6.21 s → 14.55 s`, cap2 max `53.79 s`), upgrading `main.tex:189` to **VERIFIED**.
> - **Venue PDFs:** All 4 rendered PDFs under `submissions/` remain stale (`has_1.39=False`, `has_1.36=True`) and must be rebuilt **only** from the chosen venue's official template after `Q1` ratification.
> - **Q7 human evaluation:** Protocol and `q7.v1` tooling complete ([`07-q7-human-eval-protocol.md`](../audit-2026-12-25/07-q7-human-eval-protocol.md)); **0 human labels collected**.
> - **Dataset freeze:** `24 OK / 5 MISMATCH (timeqa/*) / 6 MISSING (freshqa, hotpotqa-mrqa, rgb/*)` — see [`ZENODO_CHECKLIST.md`](ZENODO_CHECKLIST.md).

## Evidence behind the paper

| Part of the manuscript | Primary records | Limits |
|---|---|---|
| Retry experiment (`config 1.31`) | [Analysis plan](../archive/agent-handoff/p05-recovery-pilot.md), [three arms with traces](../../experiments/results/e6-fixture-v131-20261214/) and [paired summary](../../experiments/results/e6-fixture-v131-20261214/summary.json) | Earlier interrupted attempt excluded. Same generator and verifier weights (`mlx-community/Llama-3.2-3B-Instruct-4bit`), reranker ON, fixed ascending order (`6.08 → 6.21 → 14.55 s` drift on non-retried items). |
| ASQA delivery (`config 1.30`) | [Paired counts](../../experiments/results/e2-local-p04-ec7311a/coverage.json) and [diagnosis review](../archive/agent-handoff/p04-e2-diagnostics.md) | Neither eligibility criterion passed (`both=83, B2-only=34`). Raw responses remain local. |
| WikiContradict (`config 1.32`) | [Paired plan](../../experiments/results/e4-paired-local-20261214-continued/plan.json), [summary](../../experiments/results/e4-paired-local-20261214-continued/summary.json) and [interruption record](../archive/agent-handoff/p04-e4-paired-pilot.md) | Question file contains 253 records. Paired `B2`/`T-Full` raw JSONLs referenced by manifest are absent locally. |
| RAGTruth orientation | [Source bootstrap](../../experiments/results/r05-ragtruth-20261216/) and [interpretation](../archive/agent-handoff/r05-experiment-report.md) | `AUROC = 0.2936` (`[0.2767, 0.3108]`) preserves original score direction. Original span offsets cannot label fresh responses. |
| Verifier diagnostic | [Label check](../archive/agent-handoff/p04-verifier-diagnostic.md) and [summary](../../experiments/results/verifier-fever-local-20261214/summary.json) | `68/79` checked matches of `100` (`8` uncited). Training mirror needs provenance review. |
| Engineering baselines (`1.33`–`1.39`) | [Freeze manifest](../../experiments/results/baseline-freeze-20261225/MANIFEST.json), [Dec 18 report](../engineering/backend-model-readiness-2026-12-18.md) (local-only JSONs), [Dec 24 report](../final-audit/evaluation-report-2026-12-24.md) | `main.tex:233` (Dec 18 MLX `1.33`) and `:235` (Dec 23 3-provider `1.33`) are separate from `v1.39` (`9fbcb8f`). `SmolLM3-3B` `cit_corr` is `2/19` (`7` exact / `10` prefix literal `[Segment N]` in both `1.33` and `1.39`). `models.yaml:34` `0/10 → 9/10` lacks an archived artifact. |

## Before submission

1. **Ratify one target venue (`Q1`).** See [VENUE_STRATEGY.md](submissions/VENUE_STRATEGY.md). Recommended: **TMLR** ($0 APC, double-blind, accepts negative/reproducibility studies) for Paper B; **JORS** (low-APC, Scopus-reported) or **SoftwareX** for Paper A if pursued separately. Note: **JOSS is NOT Scopus-indexed** and is ineligible until ~2027-02-27. Confirm indexing directly in [Scopus Sources](https://www.scopus.com/sources).
2. **Resolve dataset provenance & Zenodo archive (`P0-5`).** Follow [ZENODO_CHECKLIST.md](ZENODO_CHECKLIST.md).
3. **Complete counterbalanced rerun (`P1-2`).** Randomize cap order, use `verifier ≠ generator`, run D-028 ASQA (`≥320` joint answers) and WikiContradict (`n=253`).
4. **Execute `Q7` paired blinded human evaluation (`P1-1`).** Obtain KMIT ethics/exemption determination (`D-032+`), recruit `R1`, `R2`, `ADJ`, run 15-item calibration (`κ ≥ 0.65`), and collect `n ≥ 120` pilot (or `200–250` confirmatory) using `experiments/scripts/q7_{build_sample,score_annotations}.py`.
5. **Update `main.tex` & chosen venue template (LAST).** Add explicit `B1`/`B2`/`B3`/`T-Full` table, name Dec 18 MLX `1.33` source at `main.tex:233`, note absent `config_version` on Wiki `n=10` MLX runs, sync `v1.39` baseline with denominators, remove all `[AUTHOR TO CONFIRM]`/`0000-...` placeholders, complete AI-usage/CRediT/funding/IRB disclosures, and verify DOIs/full author lists.
6. **Rebuild PDFs & run fresh-clone replay.**

## Build the PDF

From `docs/research-paper` with TeX (TikZ, tcolorbox, latexmk):

```console
latexmk -norc -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex
```
