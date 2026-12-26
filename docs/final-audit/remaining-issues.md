# Remaining Issues & Owner Decisions

> **Updated status (2026-12-26):** This file is the Dec 24 snapshot. For current open/closed status see [docs/audit-2026-12-25/04-roadmap-and-execution-sequence.md](../audit-2026-12-25/04-roadmap-and-execution-sequence.md) (`Q1` ratified **TMLR** Paper B / **JORS** Paper A; `main.tex` snapshot moved from `490021a` to `e7f902d`; `experiments/scripts/` Ruff debt intentionally held because `e6-fixture-v131-20261214/preflight.json` hashes those historical scripts; `Q7` `q7.v1` tooling complete with `0` human labels collected).

## P0: Research & Submission Blockers (Owner / Study Required)

- **Q1 (Target journal undecided):** Confirm exact venue, publisher, ISSN, Scopus status, article type, page limit, template, and anonymization requirements before adapting `main.tex`.
- **Q7 (Paired blinded human evaluation missing):** Protocol drafted in [human-eval-protocol.md](human-eval-protocol.md); annotators are not yet recruited and κ is unmeasured.
- **Formal collection on hold (`D-017`/`D-028`):** The retry pilot is `n=27` on one local 3B model with same-weight self-verification and fixed execution order. Run counterbalanced, multi-model, independent-verifier evaluation before claiming effectiveness or equivalence.
- **Q8 (PR & `main` branch protection):** Decide whether to protect `main` and open a PR from `feature/citelatch-rebrand`.

## P1: Verification & Provenance Gaps

- **Raw datasets & local-only records:** `experiments/data/` and raw ASQA / paired WikiContradict response JSONLs are absent from this clone. Replaying those pilots requires the original workstation archive or license-cleared regeneration.
- **Mirror provenance:** Verify official sources/licenses for FEVER (`copenlu/fever_gold_evidence`), TimeQA (`hugosousa/TimeQA`), and RGB (`NOASSERTION` license — do not redistribute raw).
- **Live bibliographic verification:** Confirm every URL/DOI in `main.tex` against live publisher/anthology pages before submission.
- **Snapshot SHA update:** Updated `docs/research-paper/main.tex` and all venue submissions to clean commit `490021a` (`feature/citelatch-rebrand`). Replace with final release tag (e.g. `v1.0.0`) once created.
- **Live hardware test outside sandbox:** Re-run `pytest apps/api/tests/test_hardware.py::test_get_optimal_torch_device` outside the macOS sandbox (where Metal GPU is accessible).
- **Citation markers in baseline:** Investigate why no explicit segment markers survived in the 27-query MLX baseline run documented on Dec 18, leaving citation correctness unscored.
- **MLX `Llama-3.2-3B-Instruct-4bit` scaffold-echo abstentions on WikiContradict (mitigated in `v1.35`):** Routed MLX small models to `GROUNDING_SYSTEM_PROMPT_SMALL_PLAIN` (keeping the `<premise>`/`<query>` user fence and leaving Ollama/Granite on XML). On the live `n=10` WikiContradict pilot, `GENERATION_DEGENERATE` dropped `7/10 → 2/10`, completions rose `2/10 → 6/10`, XML leaks dropped to `0/10`, and median latency improved `18.19 s → 11.17 s`. Remaining follow-up: investigate inline `[Segment N]` citation recall on MLX plain-text prompts.

## P2 / P3: Optional / Deferred

- **17 untracked handoff/review files:** Owner decision to commit or archive locally.
- **`experiments/scripts/` Ruff debt (99 errors):** Outside CI lint scope; fix only when scoped with tests.
- **Gemini 4 Hydrogen availability:** Previously returned HTTP 503 / 180 s timeout; keep `gemini-3.5-flash-lite` as interactive default.
- **`apps/api/.model_cache/export-tkh_9wsr`:** Preserved because it shares inode `2759186` with `reranker-ms-marco-MiniLM-L-6-v2_int8.onnx.data`. Safe to delete only after confirming the primary file remains intact (or after re-export).
- **Superseded PDF (`TrustRAG_Research_Paper_2026-12-08_superseded.pdf`, `Q6`):** Verify local preservation on the original workstation.
