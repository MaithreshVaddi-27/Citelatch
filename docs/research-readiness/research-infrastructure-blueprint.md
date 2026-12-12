# TrustRAG — Research Infrastructure Blueprint

> **Principle:** integrate with existing harnesses; no rewrites, no new framework.
> Keep the strengths (freeze manifests, raw-artifact preservation, honest
> `UNCHECKED` handling, unit-tested statistics); close the pinning/runner gaps.

## 1. Target evaluation architecture

```
experiments/
├── data/            # frozen, SHA-256 manifest (exists: 33 files)
├── configs/         # NEW: per-arm YAML (B1..B5,T-Full, ablations) — single source
├── prompts/         # NEW: prompt files + SHA-256 index (or hash refs into app/)
├── results/
│   ├── freeze-manifest.json          # exists → extend (prompts, gen weights, seeds)
│   ├── dataset-freeze-manifest.json  # exists
│   ├── e1-retrieval/  e2-alce/  e3-ragtruth/  e4-temporal/  e6-ablations/  e7-cost/
│   │     └── <arm>/ <run-id>/ {predictions.jsonl, traces/, metrics.json, manifest.json}
│   └── *-rejected/    # preserved failed legs (exists — keep)
└── scripts/
    ├── run_experiment.py   # NEW: one entrypoint, --arm --dataset --n --seed
    ├── score_predictions.py# NEW: offline scorers (ALCE entailment, Span-F1, AUARC)
    └── report.py           # extend gate3_lite_score pattern → unified tables/figs
apps/api/tests/eval/statistics.py  # exists — reuse as the stats library (do not duplicate)
```

Existing runners become arm backends: `run_baseline_eval.py` (live HTTP) serves
B-arms once switches land; `experiments/scripts/*` offline proxies stay as
detector-study code (E1/E3 scoring), explicitly labelled proxy vs pipeline.

## 2. Versioning contract (per run, mandatory fields)

| Field | Source | Today |
|---|---|---|
| git commit/branch/dirty | freeze manifest | ✓ exists |
| `models.yaml` SHA-256 + config_version | freeze manifest | ✓ (1.30) |
| Qdrant schema (384-d COSINE, sparse IDF) | freeze manifest | ✓ pinned |
| ONNX emb/reranker weight hashes | freeze manifest | ✓ |
| **Prompt hashes** (generation + verification templates) | `config_snapshot` + manifest | ✗ gap — add |
| **Generator/verifier weight hashes** (MLX/GGUF/Ollama snapshot IDs) | server snapshot | ✗ gap — add (record HF revision / ollama digest) |
| Seed (split draw + bootstrap) | run config | ✗ gap — add; default split = seeded-random, first-N banned for primary runs |
| Dataset split manifest (IDs + seed) | `experiments/configs/` | ✗ partial — freeze ID lists, not just files |
| Raw predictions + traces + served contexts | per-run dir | ✓ pattern exists — standardize keys |
| Rejected/failed legs | `*-rejected/` | ✓ exists — keep, never delete |

## 3. Runner & logging design (minimal)

- `run_experiment.py --arm T-Full --dataset alce-asqa --n 400 --seed 42 --out <dir>`:
  resolves arm config → checks clean-tree (or records dirty) → stamps server
  snapshot (provider/model/**verification provider/model** + self-verification
  warning, already in `pipeline.py:496-503`) → per-item records:
  `{id, query, chunks_served, answer, answer_cited, claims[], verdict, diagnosis,
  recovery[], tokens, stage_ms}` JSONL → `metrics.json` via `statistics.py`.
- Structured logging already exists (`observability/`); experiment logging =
  append-only run ledger CSV/JSONL in results dir (no new DB collection needed;
  Mongo `experiments` collection remains the UI mirror, not the archive).
- Regression eval: nightly/CI smoke = fixture `baseline_v1` outcome-match +
  statistics unit tests (existing). Full E-runs are manual/pre-submission,
  recorded with manifests — do not wire 5-hour sweeps into per-commit CI.

## 4. Scorers (offline, deterministic where possible)

- **Retrieval:** Recall/P/MRR/nDCG from saved ranks (E1) — pure function of JSONL.
- **ALCE P/R:** non-generator NLI scorer over (claim, cited passage) pairs;
  scorer model pinned + hashed; run offline so generator legs are immutable.
- **Span-F1:** official overlap vs RAGTruth human spans (E3).
- **Abstention/AUARC/human:** `statistics.py` + `score_annotations.py` (exist);
  preserve Holm output files (fix current "applied but no artifact" gap).
- **RAGAS:** keep runner; add agreement-vs-human analysis only after E5 labels exist.

## 5. Dashboards & reports

No new dashboard framework. Extend existing report pattern
(`gate3_lite_score.py` → `summary.json` + tables): one `report.py` emits
(a) per-dataset table, (b) paired-comparison table with Holm-adj p + effect sizes,
(c) AUARC/risk-coverage figure data, (d) cost table (E7). Figures for the paper
generated from these artifacts only (current Fig.2 AUARC pattern is correct).

## 6. Documentation obligations

- `experiments/README.md`: dataset cards (provenance, licence, split seed, role).
- Per-experiment `README` in results dir: hypothesis, arm diff (one factor),
  acceptance criteria, artifact inventory — written before the run.
- Keep `docs/evaluation/results/` gitignored for ad-hoc runs; formal E-run
  artifacts under `experiments/results/` are versioned release material.

**Acceptance for infrastructure work:** E0 exits when one command runs any arm
end-to-end at a clean commit and emits the contract above. Estimated effort:
days (switches + hashing + runner shell), not weeks — the pieces mostly exist.
