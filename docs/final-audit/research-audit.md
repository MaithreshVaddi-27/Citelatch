# Research Paper Audit

**Manuscript:** `docs/research-paper/main.tex`  
**Compiled PDF:** `docs/research-paper/CiteLatch_Research_Paper.pdf`  
**Verdict:** Honest, well-scoped research draft. **Not** yet validated for journal submission.

## Quantitative Cross-Check Against Retained Artifacts

Every key statistic reported in `docs/research-paper/main.tex` matches its retained JSON summary:

| Section / Study | Artifact Checked | Verified Values |
|---|---|---|
| Retry experiment (n=27, config 1.31) | `experiments/results/e6-fixture-v131-20261214/summary.json` | Delivered `20/27` (`74.1%`, Wilson `55.3–86.8%`); matched `23/27` (`85.2%`, Wilson `67.5–94.1%`); medians `6.08 / 6.25 / 16.21 s`; p95 `12.10 / 22.28 / 93.59 s`; mean deltas `+1.78 / +17.43 / +19.21 s`; 0 discordant pairs; exact `p=1.0`; Cohen's `h=0`. |
| ASQA paired delivery (n=120, config 1.30) | `experiments/results/e2-local-p04-ec7311a/coverage.json` | Both `83`, B2-only `34`, Full-only `0`, Neither `3`; `69.2%` vs `97.5%` (`-28.3 pp`); `eligible: false`. |
| WikiContradict paired delivery (n=30) | `experiments/results/e4-paired-local-20261214-continued/summary.json` | Both `22`, B2-only `8`, Full-only `0`, Neither `0`; `73.3%` vs `100%` (`-26.7 pp`). |
| WikiContradict local-model pilot (n=10, seed 42, config 1.34 → 1.35, Dec 23–24) | Rescued in `experiments/results/baseline-freeze-20261225/wikicontradict-20261223/` (originally gitignored `docs/evaluation/results/`) | Ollama `granite4.2:3b` (`config_version: "1.34"`, XML sys, raw `answer` omitted): `5/10` completed (all `score=1.0`; `both_present: 2`, `one_side_only: 2`, `neither: 1`), `4/10` abstained (`LOW_COVERAGE: 3`, `GENERATION_DEGENERATE: 1`), `1/10` failed (`GENERATION_ERROR` truncation), median `23.84 s`. MLX `Llama-3.2-3B-Instruct-4bit` (inferred `v1.34`, no `config_version` in JSON, XML sys): `2/10` completed (`neither: 2`, `<response>` tag leaks on **both** `q=59` and `q=70`), `8/10` abstained (`GENERATION_DEGENERATE: 7`, `RETRIEVAL_FAILURE: 1`), median `18.19 s`. MLX (inferred `v1.35`, no `config_version` in JSON, plain-text sys + `<premise>`/`<query>` user fence): `6/10` completed (`one_side_only: 3`, `neither: 3`, `xml_leaks: 0/10`), `4/10` abstained (`GENERATION_DEGENERATE: 2`, `LOW_COVERAGE: 2`), `0/10` failed, median `11.17 s`. |
| RAGTruth source bootstrap (19,999 sents, 450 sources) | `experiments/results/r05-ragtruth-20261216/summary.json` | AUROC `0.2936` (95% CI `0.277–0.311`, 10,000 draws, seed 42, as-run polarity preserved). |
| FEVER verifier diagnostic (n=100) | `experiments/results/verifier-fever-local-20261214/summary.json` | `79` checked after rules, `68` matches, `21` unchecked, `8` uncited. |

## Methodological Strengths

- Clearly distinguishes **delivery agreement** from **factual accuracy** and avoids claiming superiority or equivalence.
- Explicitly discloses the execution-order confound / latency drift (`6.08 → 6.21 → 14.55 s` on non-retried questions).
- Preserves **as-run polarity** on RAGTruth and labels reversed orientation as exploratory.
- Differentiates CiteLatch from Ge et al. EMNLP 2026 *TrustRAG* (`metadata-governed RAG`).
- Reports unfavorable results honestly (e.g., RAGTruth generation pilot `12/30` delivered, proxy `0.224` vs `0.144`).

## Weaknesses & Submission Blockers

1. **P0: No paired, blinded human evaluation (`Q7`).** Annotators are not engaged and κ is unmeasured. The historical annotation kit uses a single response slot and cannot adjudicate paired runs.
2. **P0: Formal collection on hold (`D-017`/`D-028`).** The central retry study covers only `n=27` (7 retried questions) on a single 3B model with same-weight self-verification and fixed execution order.
3. **P0: Target journal undecided (`Q1`).** No owner ratification recorded.
4. **P1: Local-only raw data.** `experiments/data/` and raw ASQA/paired WikiContradict response JSONLs are absent from this clone; full independent replay is not possible from the Git snapshot alone.
5. **P1: Mirror provenance & licensing.** FEVER (`copenlu/fever_gold_evidence`) and TimeQA (`hugosousa/TimeQA`) use unverified mirrors. RGB repo license is `NOASSERTION` (treat as non-commercial-restricted).
6. **P1: Snapshot commit freeze.** All **15/15 URLs** in `main.tex` (14 citations + repository snapshot) returned **`HTTP 200 OK`** live on 2026-12-23. *(Update 2026-12-26: `main.tex` now links permanent snapshot `e7f902d` instead of `490021a`, and `Q1` ratified **TMLR** / **JORS** — see [P0-2 freeze review](../audit-2026-12-25/06-p0-2-version-freeze-review.md) and [VENUE_STRATEGY.md](../research-paper/submissions/VENUE_STRATEGY.md).)*
7. **P2: Legacy figures directory.** `docs/research-paper/figs/` holds Dec 12 figures from the superseded manuscript draft; keep archived to avoid confusion with the current inline TikZ diagram.
