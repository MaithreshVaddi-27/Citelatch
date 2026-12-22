# Reproducibility Checklist

## Environment & Dependencies

- [x] Python `>=3.11,<3.13` locked via `apps/api/uv.lock` (`uv sync --project apps/api --frozen --python 3.12 --extra dev --extra local-models`).
- [x] Node.js `>=22` locked via `apps/web/package-lock.json` (`npm --prefix apps/web ci`).
- [x] Editable `citelatch-api` install refreshed to `Citelatch/apps/api` (previously `trustrag-api` pointing to `TrustRAG/apps/api`).
- [x] Optional cloud egress (`gemini`, `tavily`) isolated behind `--extra cloud`.
- [x] Local configuration and ports centralized in `apps/api/config/models.yaml` (`1.33`) and `config/ports.yaml`.

## Code & Artifact Checksums

- [x] Snapshot commit referenced in `docs/research-paper/main.tex` (`997d29bb3cd9299d3b6d009aba76701fbf92cf22`) exists in Git history.
- [x] Summary JSONs retained in `experiments/results/` for retry (`e6-fixture-v131-20261214/`), ASQA (`e2-local-p04-ec7311a/`), WikiContradict (`e4-paired-local-20261214-continued/`), RAGTruth bootstrap (`r05-ragtruth-20261216/`), and FEVER (`verifier-fever-local-20261214/`).
- [x] `experiments/results/r05-ragtruth-20261216/manifest.json` records environment, seed (`42`), PCG64 RNG, 10,000 draws, and SHA-256 hashes.
- [x] `experiments/results/e4-paired-local-20261214-continued/plan.json` records dataset SHA-256, question IDs, document SHA-256s, model pins, and harness/app hashes.
- [ ] **Gap:** Clean submission-commit freeze (`dirty: false`) not yet created.
- [ ] **Gap:** `experiments/data/` raw datasets are gitignored and absent from this clone.
- [ ] **Gap:** Raw ASQA and paired WikiContradict response JSONLs remain local-only on the originating workstation.

## Verification Commands

```bash
apps/api/.venv/bin/python -m pytest apps/api/tests -q
apps/api/.venv/bin/python -m ruff check apps/api/app apps/api/tests apps/api/scripts scripts
apps/api/.venv/bin/python -m ruff format --check apps/api/app apps/api/tests apps/api/scripts scripts
bash scripts/checks/typecheck_ratchet.sh
apps/api/.venv/bin/python scripts/checks/apply_ports.py --check
apps/api/.venv/bin/python scripts/checks/check_token_drift.py
npm --prefix apps/web test -- --run
npm --prefix apps/web run lint
npm --prefix apps/web run build
```

## Manuscript PDF Build

```bash
cd docs/research-paper
latexmk -norc -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex
```
