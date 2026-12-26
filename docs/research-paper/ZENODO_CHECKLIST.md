# CiteLatch — Zenodo & Data Provenance Checklist (`P0-5`)

**Status:** Local staging checklist only. **No Git tag created, no Zenodo deposit uploaded, no dataset files modified or deleted.**  
**Reference commit:** `4de1553` (`feature/citelatch-rebrand`, `config_version: "1.39"`, `app 0.1.0`, `CITATION.cff 0.1.0`).  
**Verification date:** 2026-12-26 (verified against `experiments/results/dataset-freeze-manifest.json` and `experiments/results/baseline-freeze-20261225/SHA256SUMS`).

---

## 1. Dataset Provenance & License Status (35 Manifest Entries)

| Dataset | Source (per manifest) | Local Files Status | Recorded License | Deposit Action |
|---|---|---|---|---|
| **ALCE (ASQA/ELI5/QAMPARI)** | `princeton-nlp/ALCE-data` tar | **9/9 OK** | MIT (verified at source) | **Do not redistribute raw 430 MB tar** in Git; cite upstream URL + SHA-256 + `e2-preparation-20261215/approved-indices.json`. |
| **RAGTruth** | `ParticleMedia/RAGTruth` | **2/2 OK** | MIT (verified at source) | Cite upstream release + include derived predictions (`r05-ragtruth-20261216/`, `ragtruth/`). |
| **HaluEval-QA** | `pminervini/HaluEval` | **1/1 OK** | MIT (verified at source) | Cite upstream release + include derived summary (`halueval/`). |
| **WikiContradict** | `ibm-research/Wikipedia_contradict_benchmark` | **1/1 OK** | MIT (verified on dataset card 2026-12-12) | Cite upstream release + include retrieval/pilot summaries (note: paired `B2`/`T-Full` raw JSONLs absent locally). |
| **FreshQA** | `freshllms/freshqa` Google Sheet export | **0/1 MISSING** (`freshqa_sheet1.csv`) | Apache-2.0 (repo LICENSE); canonical sheet unconfirmed | **Exclude from deposit**; note unavailable locally. |
| **HotpotQA-MRQA** | `lucadiliello/hotpotqa` HF parquet | **0/1 MISSING** (`validation.parquet`) | Untagged on mirror (unverified) | **Exclude bytes**; cite mirror caveat for E1 offline proxy. |
| **RGB (en)** | `chen700564/RGB` | **0/4 MISSING** (`en_fact`, `en_int`, `rgb_en`, `rgb_en_refine`) | Other/NOASSERTION via API (prior survey: CC BY-NC-SA 4.0, unverified) | **Exclude bytes**; non-commercial terms unverified. |
| **RAGBench** | HF `galileo-ai/ragbench` (datasets-server API) | **8/8 OK** | Empty via API (unverified) | **Exclude raw rows** until card license verified; include summary JSON only. |
| **TimeQA** | HF mirror `hugosousa/TimeQA` | **0/5 OK — 5 MISMATCH** (identical byte sizes, `mtime 2026-12-23`) | Unverified | **Quarantine / Exclude from deposit** until mirror churn investigated or replaced with canonical source. |
| **Auxiliary (FEVER/HotpotQA/NQ)** | HF mirrors (`copenlu/fever_gold_evidence`, `lucadiliello/hotpotqa`, `nq_open`) | **3/3 OK** | Unverified | **Exclude raw mirror rows**; disclose mirror caveat for FEVER `n=100` diagnostic. |

**Total vs manifest:** `24 OK`, `5 MISMATCH` (`timeqa/*`), `6 MISSING` (`freshqa`, `hotpotqa-mrqa`, `rgb/*`).

---

## 2. Clean Zenodo Archive Payload (Ready to Stage After `Q1` & Approval)

Include **only** license-cleared, repository-tracked files (zero `.env`, zero private user docs, zero unverified dataset mirrors):

- Source code (`apps/api/`, `apps/web/`, `scripts/`, `config/`, `docker-compose.yml`, `LICENSE`, `CITATION.cff`, `README.md`)
- Frozen application fixture & corpus (`apps/api/tests/eval/datasets/{baseline_v1,security_v0}.jsonl`, `apps/api/tests/eval/fixtures/corpus/*`)
- Lockfiles & config (`apps/api/uv.lock`, `apps/web/package-lock.json`, `apps/api/config/models.yaml`)
- Immutable rescued baselines & pilots (`experiments/results/baseline-freeze-20261225/`, `e6-fixture-v131-20261214/`, `e2-local-p04-ec7311a/`, `e4-paired-local-20261214-continued/`, `r05-ragtruth-20261216/`, `verifier-fever-local-20261214/`, `dataset-freeze-manifest.json`)
- Scoring & Q7 tooling (`experiments/scripts/`, excluding unverified raw data under `experiments/data/`)
- Checksum file (`experiments/results/baseline-freeze-20261225/SHA256SUMS` — 25/25 `OK`)

**Before minting a Zenodo DOI (owner approval required):**
1. Decide whether to create an annotated release commit/tag (e.g., `v0.1.0-paper` or keep permanent SHA without tag).
2. Confirm whether `e4-paired-local-20261214-continued/{B2,T-Full}-records.jsonl` and `docs/evaluation/results/backend-20261218/` exist on another backup or stay explicitly excluded.
3. For **TMLR** (double-blind), prepare a **separate anonymized ZIP/repository** stripping names, emails, GitHub usernames, and KMIT affiliation (≤100 MB OpenReview supplementary limit).
4. Verify no personal secrets or private paths appear in archived logs (`gitleaks` pass).
5. Upload via Zenodo Sandbox first (dry run) to verify checksums and metadata before publishing the permanent DOI.
