# CiteLatch Updated Multi-Dataset Evaluation Report (2026-12-24)

**Historical snapshot config version:** `1.37` (current `HEAD` `68d3413` is `config_version: "1.39"`: `1.38` lowered `max_recovery_attempts` `2 → 1`; `1.39` added explicit `[Segment 1]` rule to MLX plain prompt. See [P0-2 freeze review](../audit-2026-12-25/06-p0-2-version-freeze-review.md) and [baseline-freeze-20261225/MANIFEST.json](../../experiments/results/baseline-freeze-20261225/MANIFEST.json).)  
**Branch:** `feature/citelatch-rebrand`  
**Honesty status:** `RESEARCH VALIDATED = NOT READY` · `JOURNAL SUBMISSION READY = NOT READY` (`Q1` target journal and `Q7` paired blinded human evaluation still pending; formal `D-017`/`D-028` collection remains on hold).

Every number below is copied verbatim from retained artifacts in `experiments/results/` (including rescued copies in `experiments/results/baseline-freeze-20261225/`) or local gitignored `docs/evaluation/results/` runs. Historical evidence files were not modified. Version labels reflect each artifact's **actual** recorded `config_version` (never mixed across versions).

---

## 1. Live End-to-End Evaluations

### 1.1 Frozen 27-Query Reliability Baseline (`baseline_v1.jsonl`, separated by actual `config_version`)

Same 7-file fixture corpus, identical retrieval (`Recall@8 = 0.9583`, `Hit@8 = 1.0`, `MRR = 0.9722`), one local server at a time on 8 GB Apple M2. **Always read `Citation Correctness` with its `(scored / completed)` denominator** — `llama_cpp` emitted literal `[Segment N]` placeholders on most completed answers (`10/12` in `v1.33`, `4/6` in `v1.36`), leaving only 2 scored answers.

| Provider / Model | Actual Artifact Config / Prompt | Completed / Abstained | Expected Abstentions | Outcome Match | Citation Correctness (scored / completed) | Median (p50) | p95 | Status |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **Ollama `granite4.2:3b`** *(non-Mac default)* | `1.33` (XML sys) | `19 / 8` | **`3/3`** | **`22/27 (0.8148)`** | `0.7632` (`19/19`) | `13.81s` | `52.87s` | Historical `v1.33` baseline |
| **Llama App `SmolLM3-3B-GGUF:Q4_K_M`** | `1.33` (XML sys) | `19 / 8` | `2/3` (`q017`) | `20/27 (0.7407)` | `1.0000` (`2/19`!) | `10.75s` | `24.28s` | Historical `v1.33` baseline |
| **MLX `Llama-3.2-3B-Instruct-4bit`** *(Mac default)* | `1.33` (XML sys) | `14 / 13` | `3/3` | `17/27 (0.6296)` | `null` (`0/14`) | `6.14s` | `23.56s` | Historical `v1.33` baseline |
| **MLX `Llama-3.2-3B-Instruct-4bit`** *(Mac default)* | `1.36` (plain sys + XML user) | `18 / 9` | `3/3` | `21/27 (0.7778)` | `null` (`0/18`) | `10.22s` | `36.68s` | Historical `v1.36` baseline |
| **Llama App `SmolLM3-3B-GGUF:Q4_K_M`** | `1.36` (plain sys + XML user) | `15 / 12` | `2/3` (`q017`) | `16/27 (0.5926)` | `0.5000` (`2/15`!) | `15.09s` | `20.14s` | Historical `v1.36` regression (reverted in `1.37`) |
| **MLX `Llama-3.2-3B-Instruct-4bit`** *(Mac default)* | **`1.39`** (plain sys + `[Segment 1]` rule; `max_recovery_attempts: 1`) | **`19 / 8`** | **`3/3`** | **`22/27 (0.8148)`** | **`1.0000` (`16/19`)** | `10.07s` | `28.60s` | Current `v1.39` (`baseline-20261224-v139/`) |
| **Ollama `granite4.2:3b`** *(non-Mac default)* | **`1.39`** (XML sys; `max_recovery_attempts: 1`, commit `9fbcb8f`) | **`19 / 8`** | **`3/3`** | **`22/27 (0.8148)`** | `0.7632` (`19/19`) | `15.11s` | `38.70s` | Current `v1.39` (`baseline-20261225-v139/`) |
| **Llama App `SmolLM3-3B-GGUF:Q4_K_M`** | **`1.39`** (XML sys; `max_recovery_attempts: 1`, commit `9fbcb8f`) | `19 / 8` | `2/3` (`q017`) | `20/27 (0.7407)` | `1.0000` (`2/19`! 7 literal `[Segment N]`) | `10.13s` | `23.60s` | Current `v1.39` (`baseline-20261225-v139/`; `MRR=0.9792`) |

*Notes:* No `baseline_v1.jsonl` runs exist for `ollama@1.36`, `v1.37`, or `v1.38`. All eight runs above live under `experiments/results/baseline-freeze-20261225/` (`SHA256SUMS` + `MANIFEST.json`). The Dec 23–24 JSONs do not record `git_commit` inside the file (inferred from UTC timestamps); the two Dec 25 `v1.39` runs were executed on clean commit `9fbcb8f` (`git_dirty=false`). The `v1.39` prompt comment in `apps/api/config/models.yaml:34` (`0/10 -> 9/10 cited`) still has no retained artifact in the repository.

### 1.2 WikiContradict Live Pilot (`n=10`, `seed=42`, Dec 23–24, `config 1.34 → 1.35`)

Same `merged_context` KBs per item; lexical-mention proxy only (not human adjudication):

| Provider / Model / Config | Completed | Abstained | Failed | `GENERATION_DEGENERATE` | XML Leaks | `both_present` / `one_side_only` / `neither` | Median Latency |
|---|---:|---:|---:|---:|---:|---|---:|
| **Ollama `granite4.2:3b`** (`v1.34` in JSON, XML sys; raw `answer` omitted) | `5/10` | `4/10` | `1/10` | `1/10` | n/a | `2 / 2 / 1` | `23.84s` |
| **MLX `Llama-3.2-3B-Instruct-4bit`** (inferred `v1.34`; no `config_version` in JSON) | `2/10` | `8/10` | `0/10` | **`7/10`** | `2/2` comp (`q=59, 70`) | `0 / 0 / 2` | `18.19s` |
| **MLX `Llama-3.2-3B-Instruct-4bit`** (inferred `v1.35`; no `config_version` in JSON) | **`6/10`** | `4/10` | **`0/10`** | **`2/10`** | **`0/10`** | `0 / 3 / 3` | **`11.17s`** |

**Prompt A/B verification (`n=10`, raw direct calls — note: `scratch/prompt_ab/` is NOT retained in this repository; summary figures below are unreplayable until regenerated):**
- On **MLX `Llama-3.2-3B-Instruct-4bit`**, switching from `A` (XML sys + XML user) to `B` (plain sys + XML user) reduced echoes **`7 → 0`**, XML leaks **`8 → 0`**, raised clean answers **`1 → 10`**, and reduced median latency **`6.81s → 1.53s`**. Variant `C` (plain user) still had `3/10` echoes.
- On **Ollama `granite4.2:3b`**, switching from `A` to `B` dropped inline `[Segment N]` citations from **`5/10 → 0/10`** and answer mentions **`3/10 → 0/10`**. Keeping `A` for Ollama avoids that regression.
- On **Llama App / `llama_cpp` `SmolLM3-3B-GGUF:Q4_K_M`**, switching from `A` to `B` reduced echoes **`5 → 2`**, XML leaks **`5 → 0`**, raised abstentions **`0 → 2`** and clean answers **`5 → 6`**, and improved median latency **`4.04s → 3.09s`** (trade-off: inline citations `3/5 → 1/6`). Adopted `B` in `v1.36`.
- On **Gemini `gemini-3.5-flash-lite`**, the **Full** XML prompt achieved **`0` echoes, `0` XML leaks, `2` abstentions, `8/10` clean answers, `7/8` cited, median `1.43s`** (plain `B` hit `3` burst API errors, `4` clean, `3/4` cited). Kept Full XML.

### 1.3 Paired Delivery Pilots (Historical Retained Evidence)

| Dataset / Study | Artifact | Key Metrics |
|---|---|---|
| **ASQA (`n=120`, `config 1.30`)** | `experiments/results/e2-local-p04-ec7311a/coverage.json` | Completed: `B1` `112/120 (93.3%)`, `B2` `117/120 (97.5%)`, `B3` `51/120 (42.5%)`, `T-Full-local` `83/120 (69.2%)` (Wilson `60.4–76.7%`). Paired `T-Full` vs `B2`: `-28.3 pp` (`Both 83, B2-only 34, Full-only 0, Neither 3`). |
| **WikiContradict (`n=30`, paired)** | `experiments/results/e4-paired-local-20261214-continued/summary.json` | `T-Full` `22/30 (73.3%)` vs `B2` `30/30 (100%)` (`-26.7 pp`). `T-Full` abstentions: `EVIDENCE_CONFLICT: 5`, `LOW_COVERAGE: 1`, `VERIFICATION_FAILURE: 1`, `VERIFICATION_UNAVAILABLE: 1`. |
| **FEVER Verifier (`n=100`)** | `experiments/results/verifier-fever-local-20261214/summary.json` | Raw: `87` checked, `72` matches. After rules: `79` checked, `68` matches, `21` unchecked, `8` uncited. |
| **Retry Study (`n=27`, `config 1.31`)** | `experiments/results/e6-fixture-v131-20261214/summary.json` | Delivered `20/27 (74.1%)`; matched `23/27 (85.2%)`; medians `6.08 / 6.25 / 16.21s`; `0` discordant pairs; exact `p=1.0`. |

---

## 2. Offline External Dataset Benchmarks (Retained Evidence)

All offline scores below measure **retrieval / lexical / embedding proxies**, not full NLI verification or generation quality.

| Dataset | Split / Scale | Artifact | Key Metrics |
|---|---|---|---|
| **WikiContradict Retrieval** | `253` items, `233` passages | `experiments/results/wikicontradict/wikicontradict-retrieval.json` | `EMB`: `pair@1 = 0.0`, `pair@3 = 0.7510`, `pair@8 = 0.7589` (Wilson `0.7026–0.8075`), `pair@20 = 0.7628`, `any@1 = 0.9802`, `any@3/8/20 = 1.0`, `MRR = 0.9901`. |
| **HaluEval-QA** | `n=2,000` (every 5th of 10k) | `experiments/results/halueval/halueval-discrimination.json` | Pairwise accuracy: `LEX = 0.5478` (`0.5259–0.5696`), `EMB = 0.3780` (`0.3567–0.3993`), `RERANK = 0.3675` (`0.3464–0.3886`). McNemar `EMB vs LEX`: `p = 9.89e-46`. |
| **RAGTruth Detection** | `8,863` train / `19,999` test sents | `experiments/results/ragtruth/ragtruth-detection.json` | As-run polarity: `EMB` `AUROC = 0.2936`, `F1 = 0.1276`, `R = 0.7501`, `P = 0.0697`. `EMB+RERANK(top5)` `AUROC = 0.2910`, `F1 = 0.1177`. Conflict recall `0.6343` (`n=607`), baseless recall `0.8092` (`n=1,111`). |
| **RAGTruth Bootstrap** | `19,999` sents, `450` sources, `10,000` draws | `experiments/results/r05-ragtruth-20261216/summary.json` | `AUROC = 0.293603` (95% CI `[0.276687, 0.310844]`, `sd = 0.008632`, seed `42`). Reproduced bit-for-bit on Dec 23. |
| **RAGBench Support** | `4 × 100` val / `4 × 100` test (`1,212` test sents) | `experiments/results/ragbench/ragbench-support-detection.json` | Overall test: `AUROC = 0.6932`, `F1 = 0.7093`, `P = 0.6122`, `R = 0.8431`. Per-config F1: `expertqa 0.8497 (n=681)`, `covidqa 0.3360 (n=152)`, `hotpotqa 0.2128 (n=109)`, `msmarco 0.1846 (n=270)`. |

---

## 3. External Dataset Coverage on Disk (`experiments/data/`)

Verified 2026-12-25 against `experiments/results/dataset-freeze-manifest.json` (`35` entries):
- **Matched byte-for-byte (`24` files):** ALCE (`9/9`, MIT), RAGTruth (`2/2`, MIT), HaluEval-QA (`1/1`, MIT), WikiContradict (`1/1`, MIT), RAGBench (`8/8`), Auxiliary (`3/3`).
- **Mismatched (`5` files):** TimeQA (`timeqa/test_rows*.json`, exact same byte sizes as the Dec 12 manifest, `mtime = 2026-12-23`, likely re-download/re-serialization or mirror churn without re-freezing).
- **Missing (`6` files):** FreshQA (`Apache-2.0`, canonical sheet unconfirmed), HotpotQA-MRQA (`untagged / unverified`), RGB (`NOASSERTION` — 4 files).

---

## 4. Open Items Before Journal Submission

1. **Inline `[Segment N]` citation recall on MLX plain-text prompt:** `v1.35` solved MLX's echo/leak problem (`7/10 → 2/10`, `0` XML leaks, `6/10` completions) but raw MLX still emitted `0/10` inline `[Segment N]` markers on the WikiContradict probe.
2. **Paired blinded human evaluation (`Q7`):** Protocol drafted in [human-eval-protocol.md](human-eval-protocol.md); annotators not yet recruited and κ unmeasured.
3. **Target journal decision (`Q1`):** Venue, template, page limit, and anonymization rules still undecided.
4. **Formal counterbalanced evaluation (`D-017`/`D-028`):** Scale `v1.35` to `n=30+` WikiContradict and `ASQA` with an independent verifier model and frozen release commit SHA.
