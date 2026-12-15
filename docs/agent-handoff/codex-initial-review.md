# P00 independent review · 2026-12-13

**Review complete. Execution on hold.** The current tree supports a development baseline. It cannot certify a clean release or a factuality improvement. Request explicit approval for P01 alone after the owner accepts the baseline exception and scope below. Leave generation stopped.

## What was verified

- TrustRAG on `feature/trustrag-refined`, HEAD `ec7311a38d7923cf2e5a1a1378e7f58192c0e308`, 721 tracked files. Live read-only query of `https://github.com/MaithreshVaddi-27/TrustRAG.git` returned `09a6abd6eaf19873a2db192f469ce8243e6d8ca2`, matching the upstream ref. Ahead 38, behind 0. The stop record at `73a23d1` still governs.
- All 18 original handoff documents and all 12 indexed prompts are present. Optional `astra-review-results.md` is absent. The local pack is untracked. A checkout of HEAD alone will lack it, the Dec 13 readiness addendum, the superseded PDF and E2 fragments. The three existing tracked edits are `apps/web/src/store/authStore.js` and `apps/web/e2e/{auth.spec.js,workflow.live.spec.js}` (+28/−10). They match the follow-up log, which supersedes the initial no-change statement. Preserve them separately from P01.
- Host pytest passed 1,031 tests with 9 warnings. Sandboxed pytest passed 1,030 with one reproducible failure at `tests/test_hardware.py:42` (Torch CPU vs profile MPS). The same suite passed with host access, so retain the assertion. Vitest passed 113 tests on the working tree. Frontend lint, mypy ratchet, ports and doctor passed. Services were down. See [commands and limits](execution-log.md#2026-12-13--p00-independent-review-codex).
- `experiments/results/freeze-manifest.json` describes clean `48942b0`. A stdout-only run of `scripts/eval/freeze_manifest.py` reports dirty HEAD and includes Qdrant source, two ONNX weights **and two prompt source hashes**. Retain the historical file. Prompt source hashes are already implemented. Capture the effective templates, model revisions/weight digests, decoding, seed, runtime overrides and input identities per run. A schema source digest alone cannot prove the running collection configuration.
- All **35** file entries in `dataset-freeze-manifest.json` matched local SHA-256, correcting the reported 33. Both loose ASQA copies match their frozen extracted counterparts. Record the actual input paths. Hash agreement does not establish provenance, split independence or redistribution rights.

## Findings that change execution

### 1. Repair the detector before relying on a rerun

At `experiments/scripts/_common.py:137`, commit `5cd94cc` changed cross-encoder pair order and put `pair_owner.append((ri, j))` inside a comment. The prediction loop has no owners and returns the fallback for every candidate. A one-pair test with a mock prediction of 7 returned −99. This affects the CE channel in `ragtruth_detection.py`. The other caller, `gate3_ragtruth_qa.py:tune_threshold`, consumes EMB only. The old records at `3154353` used the reverse pair order with working ownership. Preserve that history. Regression-test order, owner mapping across empty responses and batches, and nonconstant scores before approving a fresh run. Include model/preprocessing identity in the text-only embedding cache key or isolate caches per freeze.

Runnable diagnostic from the root, with the **expected contract** asserted. It fails on this HEAD without loading weights or writing results.

```sh
apps/api/.venv/bin/python - <<'PY'
import sys
from unittest.mock import Mock
sys.path.insert(0, 'experiments/scripts')
import _common as c
c.embed_all = lambda texts: c.np.ones((len(texts), 1))
c._ce = Mock()
c._ce.predict.return_value = [7.]
got = c.sentence_scores([('a', 'b')])
c._ce.predict.assert_called_once_with([('a', 'b')])
assert got == [[(1., 7.)]], got
PY
```

### 2. Narrow the measurement claim

| Evidence under `experiments/results/` | Independent check | Inference limit |
|---|---|---|
| `ragtruth/ragtruth-test-predictions.jsonl` | Tie-aware rank AUROCs from saved scores and nonempty label types gave EMB 0.293603 and CE 0.291025. 1,681 positive sentences of 19,999 across 2,700 responses and 450 sources. | Historical sentence overlap, including the old CE order. Resample by source to retain dependence. |
| `ragbench/*asrun-inverted.json` | Aggregate reports 0.306818, TP 627, FP 580, FN 4, TN 1. ExpertQA supplies 575 of 631 positives. No per-sentence score file alongside it. | Cannot independently reconstruct AUROC from counts. Current script negates similarity. Preserve both orientations and report within-config results. |
| `halueval/halueval-pairs.csv` | Recomputed right-over-hallucination accuracy with half credit for ties on 2,000 pairs. EMB 0.378, LEX 0.54775, CE 0.3675. | Every fifth row, paired accuracy, distinct from AUROC. Check ties and answer length/overlap effects. |
| `e0-smoke/summary.json` | Reported outcome matches 25/27 B1 and 23/27 T-Full, McNemar p=.625. | Small fixture, wrong comparator for H1, no equivalence or superiority inference. |

The original RAGTruth and RAGBench scripts treated higher similarity as stronger evidence of **non-support**. An AUROC below .5 under that convention can indicate useful support ranking. Reversing direction complements AUROC. The near-always-positive RAGBench threshold is a separate failure. Preserve as-run results first and negations as exploratory. C7 currently demonstrates sensitivity to orientation, threshold and sample composition. It cannot establish that relevance generally fails as a support signal. Predeclare direction on development data, compare against prevalence, lexical and independent entailment baselines, then evaluate untouched sources with clustered intervals and precision-recall metrics. A new seed over inspected test data does not restore a blind test.

### 3. Resolve study design before spending compute

- **E1/E4.** Hotpot-only passage ranking leaves the mixed held-out corpus and real served chunk retrieval open. The [IBM dataset card](https://huggingface.co/datasets/ibm-research/Wikipedia_contradict_benchmark) and frozen CSV give 253 distinct questions. The tracked `e4/wikicontradict-live-records.jsonl` already contains precisely the seed-42 sample of 30 IDs, 17 completed and 13 abstained. These are status counts. Default environment, lexical answer mentions and no paired B2 control cannot establish conflict accuracy or temporal benefit. Use dated evidence and gold wrong-version labels for H2. Measure conflict precision separately. Verify effective arm settings before counting this pilot toward any gate.
- **E2.** The untracked B1/B2/B3 files have 5/5/21 lines, no T-Full-local file and no completion manifest. No fragment was scored. The local design is 120 ASQA questions per arm. Formal E2 specifies **400 each** ASQA and ELI5. Keep STR-EM/HIT, citation-marker presence and continuous mean max cosine separate from [ALCE citation scoring](https://github.com/princeton-nlp/ALCE). The scoped scorer does not compute an unsupported-sentence rate. Decide the primary endpoint and minimum coverage before runs. The formal citation-F1 criterion, human H1 endpoint and scoped proxies are different tests.
- **Verifier and budgets.** `run_experiment.py` sets fused verification off in T-Full-local. Graph `nodes/verification.py:152` falls back to the generation model, and both paths in `verification/pipeline/nli.py` call the model registry. Two-step execution cannot certify a different verifier. Record effective provider, model and digest. Without a feasible distinct leg, G3 remains open. Temporal filtering defaults on even in B1–B3. B3 to full changes multiple factors. Match common inputs and ceilings, then report actual work and a cost-matched comparison where claimed.
- **E3.** [RAGTruth labels](https://github.com/ParticleMedia/RAGTruth) index the original response. New answers require new span annotations or explicitly labelled proxies. The local plan recognizes this. The formal design and runbook still need correction. The scoped loader exposes 150 unique test QA sources, insufficient for the runbook's 500 independent QA items. Sentence overlap AUROC cannot certify character F1. B2 disables verification, so missing B2 claim labels cannot be counted as zero errors. Apply a common independent assessor to both arms.
- **E5.** The 30-item kit pairs original answers with TrustRAG. `make_annotation_sample.py` truncates answers and `score_annotations.py:68–85` attributes one item score to slot A. This cannot measure a paired B2 versus T-Full difference. Before recruitment, define blinded per-answer records for both slots, stable claim denominators, evidence access, abstention rules, randomization, independent labels, adjudication and a separate key. Source all four strata from E2/E4 or approved fixtures. Plan 200 paired items × 2 answers × 2 raters. Use κ and raw agreement for categorical labels, suitable numeric agreement for precision, and paired uncertainty for the effect. Define handling of undefined κ and low agreement in advance.
- **E6/E7.** Local n=120 cannot yield the formal frozen subset of at least 300. Fixture recovery n=27 is a pilot. Existing recovery presets use fused verification, unlike T-Full-local. Hold verifier mode fixed across doses. Check actual intervention exposure, especially effective dates, and measure post-ingest corruption detection with clean controls. Specify power, hypotheses, Holm families, signed contrasts and paired analysis **before** data collection. Use exact discordant-pair inference where appropriate, paired cluster intervals for continuous differences, and preserve raw/adjusted p-values. Collect stage times, calls, token accounting and peak RSS during P04 for E7 (target ≥100 analyses per arm).

### 4. Prevent data loss and false completion

`run_live_phases.sh` starts multiple phases, tolerates failed commands, and stops services. `check_server_env` only examines the launching shell. Scoped writers append and skip seen IDs, even after errors. E4 uses a fixed path. E2 reuses KBs by name and documents by filename. The runner can replace an arm manifest. **Do not restart it as written.** Require isolated output and KB identities, matching input hashes and server configuration, explicit phase selection, bounded retries, failure exit and a manifest covering unique expected IDs, duplicate/missing/error states, terminal outcomes, detail completeness and paired overlap. Resume only a matching run. Preserve old legs unchanged.

Both scoped scorers key comparisons on `T-Full` while the sequencer emits `T-Full-local`. Passing the recorded arm names silently omits comparisons. Validate names and require the planned contrast. Report all assigned outcomes, common-completion sensitivity, withheld drafts when available and matched-coverage risk with ties. Complete-case comparisons alone select on arm behavior.

## Technical and cleanup review

- Hybrid retrieval requires both branches. The temporal switch controls date windows separately from orphan checks. Local generation and claim retrieval admit verified chunks after comparison with Mongo hashes (`graph/nodes/retrieval.py:431–432`, `verification/pipeline/retrieval.py:57–58`). External evidence has a distinct unaudited path. Integrity tests already cover corruption and absent hashes. Agreement with ingest cannot establish source truth.
- Recovery estimates query length divided by four plus 100 and checks before the next attempt. The cloud ledger limits calls. Distinguish estimate, elapsed time, deadline, attempt limit and ledger refusal in traces. The compose smoke key is a development Qdrant literal (`ci.yml:474–475`). Review ephemeral CI configuration without claiming a production leak. Worker-bound SSE tickets, in-process background tasks and the ingestion semaphore justify deployment limits.
- Q5 is closed for migration. HTTP-only access cookie and memory token exist. The deep-link change remains local. The edited auth test revokes a separate bearer session and checks UI navigation. Add cookie-session reload coverage. The workflow test suppresses **all** errors before dashboard, wider than the expected restore 401. Preserve the diff for owner review.
- P01 has real stale cache text, including diagrams, LRU prose and `specifications.md:390`. Reranker explicitly scores fresh. Fix the EVAL overview and §9 with dated corrections preserving historical evidence. `experiments/README.md:40,73` is outside the prompt allowlist. Include only by approval. Queue stale `main.tex:293,315` for P11.
- Q6 deletion advice is unsafe. The local PDF blob `74355074e39861cb65afbbdaa9a6a4051355d7b0` has **no match** in `git rev-list --objects --all`. Other PDFs in history do not establish recoverability. Leave it untouched. Preserve ignored data, rejected legs, old freezes and partial runs. No cleanup, staging or publication is implied.

## Review of the complete sequence

Use one approved stage at a time. Reconcile the index, roadmap and prompt allowlists before use. Each stage needs permission for its log and specified deliverables. Run backend commands from `apps/api`, frontend from `apps/web`, and root-relative checks from the root.

| Stage | Required amendment or dependency |
|---|---|
| P00 | Replace the impossible current clean-freeze requirement with owner acceptance of the recorded dirty review snapshot or wait for an owner-prepared clean revision. Keep G6 strict. |
| P01 | First recommended stage after approval. Docs only, Q6 preserve, expanded paths as agreed. Check case-insensitive cache variants, WikiContradict references, links and unchanged numbers. |
| P02 | Follow P01 sequentially despite the roadmap parallel suggestion. Trace ledger callers and existing regressions before narrowing code scope. |
| P03 | Gate all new runs on the scorer, cache, arm identity, completion, provenance, E5 schema, power and E7 instrumentation fixes above. Pin effective config instead of adding duplicate prompt hashing. Resolve hardcoded model IDs in scoped runners and sequencer. |
| P04 | Require P02/P03 and owner-approved design/phase restart. Explicitly assign E1 and E3, E4 controls and E5 sampling. Authorize new paths only. A local pilot leaves formal gates open. |
| P05 | Use complete comparable arms, fixed single-factor presets and prespecified families. Include conflict evaluation or narrow claims. Allow necessary runner and stats outputs. |
| P06 | Owner evidence review first. Keep nulls. Separate tuning/calibration data and a fresh held-out evaluation for any change. |
| P07 | Deployment documentation depends on P02. E7 depends on P03 instrumentation and P04 runs. Allow the results table. Trace replay cannot resume interrupted jobs. |
| P08 | Review pending local changes first. Check residual accessibility and error handling. No repeat cookie migration. |
| P09 | Require revision-specific Linux, Windows and macOS logs plus Docker, coverage, dependency, provider, E2E and load evidence or explicit waivers. Prior narrative and isolated E2E passes leave the combined rate-limit issue open. |
| P10 | Include G1 explicitly, E5 or documented deferral, and the disposition of P06–P09. Audit a candidate freeze and evidence inventory. Issue a venue-specific conditional verdict. Missing human evidence blocks the current journal route. |
| P11 | Only follow the matching P10 verdict and Q1. Recheck the final manuscript and package against G6 after preparation. Store the manifest outside its hashed source revision. A later source commit and publication require separate authorization. |

## Publication judgment and owner gates

[Elsevier's KBS scope](https://shop.elsevier.com/journals/knowledge-based-systems/0950-7051) and [a related KBS article](https://www.sciencedirect.com/science/article/abs/pii/S0950705126011445) support topical fit. **Journal submission is premature.** The numerical gates are internal research criteria. I could not independently verify the Insights fee, timelines or indexing. Recheck before budgeting, including ESWA if pursued. A systems demo or measurement workshop is the nearer candidate after reproducibility checks. Check archival overlap and extension rules before planning both.

[Ge et al.](https://aclanthology.org/2026.emnlp-main.1533/) confirm the name and metadata-governance overlap. Differentiate the post-generation evidence audit, verification and recovery empirically. [Yan et al.](https://aclanthology.org/2026.findings-aacl.151/) confirms the CRAG proceedings record. Avoid comparative claims without fair runs. The [RAGBench card](https://huggingface.co/datasets/galileo-ai/ragbench) lists CC BY 4.0. Trace downloaded revision and component terms before redistribution. Resolve or exclude mirror, RGB and FreshQA provenance gaps. No third-party approval is inferred.

**Immediate decision:** accept this dirty development baseline with a later clean freeze, retain the PDF locally, and authorize P01 docs only including the EVAL overview and experiments README corrections. Otherwise remain paused. Q2 remains local-only. Before P04 decide Q3 (fresh isolated pilot or retire without deletion), Q4 (recommend cite-only), verifier feasibility and explicit restart scope. Resolve Q7 before human work, Q1 before venue commitment. Q8 remains unauthorized. See [decision log](decision-log.md). No implementation stage has started.
