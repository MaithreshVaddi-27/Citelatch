# Local verifier remediation and validation · 2026-12-14

[Decision D-024](decision-log.md) covers steps 1–5. The approved draws were checked offline. All inference used synthetic questions. Formal collection remains on hold.

## What changed

- **Samples.** The [approved indices](../../../experiments/results/e2-routing-20261214/candidate-indices.json) retain their original proposal label and digest. D-024 records the approval. The ASQA draw excludes the 120 pilot items and selects 400 of 828 remaining questions. ELI5 has 400 separate indices. I checked both source hashes and reproduced the approved draws. [Scoped generation](../../../experiments/scripts/e2_scoped_generation.py) retains the ASQA development draw through 120, excludes the pilot for larger draws, checks file and source digests and requires exact agreement at 400. Other sizes do not carry collection approval. This runner handles ASQA only.
- **Routing.** Set `MLX_MODEL` and `MLX_VERIFICATION_MODEL` separately. For verified MLX requests with an explicit verifier, [the API](../../../apps/api/app/services/pipeline.py) rejects equal IDs and undiscovered verifiers before scheduling. Without this setting, automatic routing can still select the generator. E2 requires an explicit verifier on verified arms. The [manifest checks](../../../experiments/scripts/arm_manifest.py) pin the verifier revision and file digests and check for shared weight shards, mismatched runtime IDs and changes between checkpoints or verified arms. The server must still be observed to establish which weights actually ran.
- **Verifier output.** [Compact models](../../../apps/api/app/rag/verification/pipeline/nli.py) use the individual verdict schema for a single claim. Invalid batch schemas now go directly to [bounded individual checking](../../../apps/api/app/rag/verification/pipeline/orchestrator.py). Other batch exceptions retain their retry. A multi-claim batch verdict of supported or contradicted with no valid displayed citation also goes to individual checking if the existing budget and contradiction threshold allow it. Unresolved verdicts of either kind remain unchecked. A generator citation cannot replace a verifier citation.
- **Triples.** The [verb vocabulary](../../../apps/api/app/rag/verification/meta.py) recognizes forms of “have” and “use”. The [extractor](../../../apps/api/app/rag/verification/triple.py) leaves multiword claims without a recognized relation unparsed. It previously assigned the third word as the predicate. This remains an English heuristic.

## What I checked directly

Each run used a fresh local database, two synthetic documents in separate knowledge bases and a fresh API process per preset. I checked document hashes, prompts, weight files, loaded revisions, served model IDs and saved claim text against the notes. All calls used the same local 4-bit Llama 3.2 3B generator and SmolLM3 3B verifier at temperature zero. The live negative control selected the verifier as generator. The API rejected it with HTTP 422 before inference.

1. The [first run](../../../experiments/results/e2-validation-v132-20261214) had nine terminal analyses and three individual verifier controls. The [earlier desks check](../../../experiments/results/e2-routing-20261214/case1.json) needed five calls including two invalid batches. The [new B3 check](../../../experiments/results/e2-validation-v132-20261214/B3-desks.json) used three. The direct verifier correctly rejected nine desks against a source stating seven, but returned no segment ID. This would be unchecked at persistence.
2. The [citation follow-up](../../../experiments/results/e2-validation-v132-citations-20261214) made the citation instruction explicit. The [direct contradiction](../../../experiments/results/e2-validation-v132-citations-20261214/direct.jsonl) still lacked a segment. [The three-claim batch](../../../experiments/results/e2-validation-v132-citations-20261214/multi.json) failed schema validation. [The logs](../../../experiments/results/e2-validation-v132-citations-20261214/diagnostics.txt) show that a keyword check also reversed a supported claim about conflicting records. The explanation described a contradiction of an expectation and explicitly supported the hypothesis.
3. In the [structured-output trial](../../../experiments/results/e2-validation-v132-final-20261214), changing the array hint produced a parseable [batch](../../../experiments/results/e2-validation-v132-final-20261214/multi.json). It mislabeled claims one and three and cited segments 2 and 3 when only segment 1 existed. The individual contradiction became neutral. Both conflict analyses abstained with one unchecked claim each. **I reverted both experimental prompt edits.** I retained the narrow [explanation check](../../../apps/api/app/rag/verification/coercion.py) for an expectation contradicted in support of the hypothesis. A separate direct refutation still triggers the safeguard.

## Latest run on the retained code

The [batch follow-up](../../../experiments/results/e2-validation-v132-batch-20261214) supersedes the directory named `final`. All four development runs share config version 1.32. Use their source hashes to distinguish them. The [trace](../../../experiments/results/e2-validation-v132-batch-20261214/observations.jsonl) matched all 18 requests to the active model across six loads. Fourteen calls were for the API cases below and four for direct controls.

| Case | Calls | Manual review against the uploaded notes |
| --- | ---: | --- |
| [B3, two facts](../../../experiments/results/e2-validation-v132-batch-20261214/B3-combined.json) | 5 | Saved “The Merrow station archive” as subject, “uses” and “has” as predicates, and “the codeword Juniper” and “seven reading desks” as objects. Both supported claims point to the same evidence. |
| [T-Full, two facts](../../../experiments/results/e2-validation-v132-batch-20261214/T-Full-combined.json) | 5 | Same answer and cited triples. No answer regeneration. |
| [B3, conflicting records](../../../experiments/results/e2-validation-v132-batch-20261214/B3-conflict.json) | 3 | Correctly attributed Juniper to A and Cedar to B. Only the general conflict survived decomposition. The two attributions were never checked separately. |
| [B3, missing information](../../../experiments/results/e2-validation-v132-batch-20261214/B3-missing.json) | 1 | Abstained before verification. The note gives no opening time. |

Both two-fact requests used one generation, one decomposition, one malformed batch and two individual checks. [Diagnostics](../../../experiments/results/e2-validation-v132-batch-20261214/diagnostics.txt) show three failed batch calls including the [direct batch](../../../experiments/results/e2-validation-v132-batch-20261214/multi.json), which bypasses the orchestrator. The manifest’s schema count measures log text occurrences, including repeated text within a line. The [three individual controls](../../../experiments/results/e2-validation-v132-batch-20261214/direct.jsonl) returned supported with segment 1, contradicted without a citation and neutral without a citation. These controls bypass persistence. The uncited contradiction would become unchecked.

The latest live requests exercised fallback from invalid JSON. I also replayed the earlier parseable batch offline through the retained orchestrator with recorded verdicts and an in-memory stand-in for storage. It discarded both invalid citations. The remaining incorrect contradiction with an in-range citation represented one of three claims, above the existing 20% limit for further checks. The result was one incorrect contradiction and two unchecked claims. The [regression tests](../../../apps/api/tests/test_claim_retrieval.py) cover selective rechecking when the budget allows. No thresholds changed.

**Recommendation for D-025.** Keep formal P04, P05 and later phases on hold. A citation can be in range and still fail to support a verdict. Require a separate decision on verifier suitability, independent scoring, coverage criteria and compute before formal collection. Repeated synthetic cases provide no estimate of study accuracy or throughput. Preserve the earlier pilot decision.

## Offline evidence check

Run from the repository root. The [sampling check](p04-routing-readiness.md) separately reproduces both approved draws.

```sh
python3 - <<'PY'
from pathlib import Path
import hashlib, json

root = Path("experiments/results")
for suffix in ("", "-citations", "-final", "-batch"):
    run = root / f"e2-validation-v132{suffix}-20261214"
    def read(name):
        return json.loads((run / name).read_bytes())

    manifest = read("manifest.json")
    for name, digest in manifest["file_hashes"].items():
        assert hashlib.sha256((run / name).read_bytes()).hexdigest() == digest
    models = read("models.json")
    config = read("B3-config.json")["snapshot"]
    g, v = config["llm_model"], config["verification_model"]
    assert g != v and models[g]["revision"] != models[v]["revision"]
    assert read("negative.json")["status"] == 422 and read("negative.json")["new_events"] == 0
    events = list(map(json.loads, (run / "observations.jsonl").read_text().splitlines()))
    active = pending = None
    served = 0
    for e in events:
        if e["kind"] == "loaded":
            active = e["model"]
            assert e["revision"] == models[active]["revision"]
        elif e["kind"] == "request":
            assert pending is None and e["temperature"] == 0
            pending = e["model"]
        else:
            assert e["kind"] == "served" and e["model"] == active == pending
            served += 1
            pending = None
    assert pending is None and served == manifest["chat_http_200"]
    ids = set()
    for arm, names in read("fixture.json")["cases"].items():
        for name in names:
            row = read(f"{arm}-{name}.json")
            assert row["status"] in {"completed", "abstained"}
            ids.add(row["analysis_id"])
            first, last = row["observation_slice"]
            calls = [e["model"] for e in events[first:last] if e["kind"] == "served"]
            assert calls[0] == g and row["snapshot"]["verification_model"] == v
            if arm in ("B1", "B2"):
                assert calls == [g] and not row["claims"]
            if row["claims"]:
                assert v in calls
            print(run.name, arm, name, row["status"], len(calls), len(row["claims"]))
    assert len(ids) == (4 if suffix == "-batch" else 9)
    for r in map(json.loads, (run / "direct.jsonl").read_text().splitlines()):
        print(r["expected"], r["observed"]["verdict"], r["observed"]["supporting_segments"])
    if suffix:
        print("Batch", read("multi.json"))
    if suffix == "-batch":
        for arm in ("B3", "T-Full"):
            claims = read(f"{arm}-combined.json")["claims"]
            assert len(claims) == 2
            assert all(c["state"] == "SUPPORTED" and c["evidence_ids"] for c in claims)
            assert {(c["predicate"], c["object"]) for c in claims} == {
                ("has", "seven reading desks"), ("uses", "the codeword Juniper")
            }
        assert read("B3-missing.json")["status"] == "abstained"
PY
```
