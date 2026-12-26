# P04 readiness · Local routing and candidate samples · 2026-12-14

**Distinct local weights served both roles as intended on two synthetic B3 requests. Formal collection remains on hold.** The current scoped command can silently select the same model for both roles. One successful response also concealed two malformed verifier outputs. These checks establish routing feasibility only.

## Direct observation

I uploaded a synthetic note to a fresh KB, verified the document hash, completed ingestion and positive chunk count, and sent two sequential requests through the running API. The note says the Merrow station archive uses the codeword Juniper and has seven reading desks. I checked both returned answers and the claims against that note.

| Question | API result and claim | Requests observed at MLX |
|---|---|---|
| [Codeword](../../../experiments/results/e2-routing-20261214/case0.json) | Juniper, SUPPORTED | Llama generation, SmolLM3 decomposition and batch verification |
| [Reading desks](../../../experiments/results/e2-routing-20261214/case1.json) | Seven, SUPPORTED | Llama generation, SmolLM3 decomposition, two batch attempts and one individual check |

**Manual review found a separate metadata error.** Both saved claims label “The Merrow” as subject and “station” as predicate. The [triple extractor](../../../apps/api/app/rag/verification/triple.py) recognized neither “uses” nor “has” in these sentences and split at the third word. Calling it directly reproduced both stored triples. The actual NLI prompts contained the complete claims. Evaluate triple quality separately before using these fields for research.

The [MLX observations](../../../experiments/results/e2-routing-20261214/observations.jsonl) record the incoming prompts, model key at return and actual load events. The observer wrapped the installed MLX server’s load and completion methods and called the originals. The server loaded Llama → SmolLM3 → Llama → SmolLM3. All eight chat requests returned HTTP 200 at temperature zero. The two pinned [weight sets](../../../experiments/results/e2-routing-20261214/models.json) differ in architecture, revision and SHA-256. The two API snapshots agree with the observed roles. This demonstrates serial switching on this host. It does not establish sustained throughput, memory headroom, verifier accuracy or performance on unsupported claims.

The [API excerpts](../../../experiments/results/e2-routing-20261214/api-excerpts.log.txt) show the second batch response omitted the closing array bracket twice. The repeated batch prompts were identical. The [orchestrator](../../../apps/api/app/rag/verification/pipeline/orchestrator.py) retries a failed batch once and can fall back to individual claims. The individual check succeeded. Both final diagnoses were `NONE`. B3 allowed zero recovery generations, which leaves these internal verifier calls possible. Record parse errors, batch retries, individual fallbacks, call budgets and final outcomes separately.

Both snapshots flag `self_verification_warning`. The [capability check](../../../apps/api/app/llm/providers/capabilities.py) matches the family substring `smol` even in a 3B name. [Pipeline selection](../../../apps/api/app/services/pipeline.py) sets the warning from that predicate alone. It does not compare the two models. Preserve this warning and audit model identity independently.

## Where the launch settings matter

- The [API configuration](../../../experiments/results/e2-routing-20261214/config.json) used MLX with both `MLX_MODEL` and `VERIFICATION_MODEL` set to the pinned SmolLM3 model. The latter enables the explicit branch in `services/pipeline.py`. For MLX, [ModelConfig](../../../apps/api/app/config/model_config.py) resolves the verifier from `MLX_MODEL` or the YAML default. Each request explicitly selected the pinned Llama generator. One loopback MLX process served both from local snapshots, with one prompt cache slot. Recovery and targeted retrieval were off. No cloud keys or web search were enabled.
- [E2 generation](../../../experiments/scripts/e2_scoped_generation.py) takes its generator from [the client environment](../../../experiments/scripts/scoped_live.py). I verified that sharing the API environment selects SmolLM3 for both stages. Setting only the verifier variable while leaving Llama in `MLX_MODEL` selects Llama for both. Keep the client generator and API verifier environments separate and match arm switches explicitly.
- [Manifest checks](../../../experiments/scripts/arm_manifest.py) validate a requested generator and stable snapshot within an arm. A consistently wrong verifier could pass. Before a sweep, require both expected identities and digests, matching effective snapshots and per-stage load evidence. Check B1/B2 for absence of verifier calls and B3/T-Full for actual verifier use. The two requests here cover B3 only. [Driver sources](../../../experiments/results/e2-routing-20261214/driver-sources.json) and the [routing manifest](../../../experiments/results/e2-routing-20261214/routing-manifest.json) preserve the diagnostic method and hashes. The full private service logs remain temporary.

## Candidate P04 sample

Both 300 and 400 question draws from the existing seed-42 ASQA command include **all 120 previously observed questions**. The 21 distinct fragment IDs are a subset of those 120. I verified question and sample ID alignment against the frozen GTR input using all four prior arms and the three fragment files. No predictions were scored.

The [candidate indices](../../../experiments/results/e2-routing-20261214/candidate-indices.json) use zero-based source positions. I excluded those 120 ASQA items before drawing 400 of the remaining 828. I drew 400 of 1,000 ELI5 questions separately. Both inputs match the [dataset freeze](../../../experiments/results/dataset-freeze-manifest.json). All 800 selected items have ten nonempty top passages and reference fields. Each corpus has unique case-folded, whitespace-normalized questions. These checks cannot rule out semantic duplicates, other exposure or shared source passages.

This exclusion is a **proposal** to limit reuse after pilot diagnostics. It changes the eligible population. The existing scoped CLI draws from the full population and does not consume this file. Decide on the sample before adapting the runner or generating results. E6’s subset allowance does not replace the P04 design of 400 per dataset.

## Decision before further work

Recommend adopting the disjoint ASQA draw for planning and validating the two-model route on non-study supported, contradictory and missing-evidence examples across presets before considering collection. Preserve the failed [coverage decision](p04-e2-feasibility.md). Confirm the formal coverage rule, compute budget, independent citation scorer, withheld-draft capture and matched-coverage analysis first. Q2 remains local-only. [Formal P04](../research-readiness/benchmark-and-experiment-design.md), P05 and P06 remain open.

## Recheck the evidence and proposed draws offline

Run from the repository root. This check reads the archived requests, model events and dataset inputs without launching an inference server.

```sh
apps/api/.venv/bin/python - <<'PY'
from pathlib import Path
import hashlib, json, random

p = Path("experiments/results")
def read(path):
    return json.loads(path.read_bytes())

run = p / "e2-routing-20261214"
for name, digest in read(run / "routing-manifest.json")["files"].items():
    assert hashlib.sha256((run / name).read_bytes()).hexdigest() == digest
models = read(run / "models.json")
snapshot = read(run / "case0.json")["snapshot"]
g, v = snapshot["llm_model"], snapshot["verification_model"]
assert g != v and models[g]["revision"] != models[v]["revision"]
active = pending = None
calls = []
for event in map(json.loads, (run / "observations.jsonl").read_text().splitlines()):
    if event["kind"] == "loaded":
        active = event["model"]
        assert event["revision"] == models[active]["revision"]
    elif event["kind"] == "request":
        assert pending is None and event["temperature"] == 0
        pending = event["model"]
    else:
        assert event["kind"] == "served" and event["model"] == pending == active
        calls.append(active)
        pending = None
assert pending is None and calls == [g, v, v, g, v, v, v, v]

def indices(path):
    return {json.loads(line)["sample_idx"] for line in path.read_text().splitlines()}

pilot = indices(p / "e2-local-p04-ec7311a/B1-records.jsonl")
fragments = set().union(*(indices(f) for f in (p / "e2scoped").glob("*-records.jsonl")))
assert len(pilot) == 120 and len(fragments) == 21 and fragments <= pilot
specs = read(p / "dataset-freeze-manifest.json")["datasets"]["alce"]["files"]
plan = {"status": "Candidate only. No formal collection approved.", "seed": 42}
for name, source in [("ASQA", "asqa_eval_gtr_top100.json"), ("ELI5", "eli5_eval_bm25_top100.json")]:
    spec, = [s for s in specs if s["path"].endswith("/" + source)]
    data = (Path("experiments/data") / spec["path"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == spec["sha256"]
    rows = json.loads(data)
    if isinstance(rows, dict):
        rows = rows["data"]
    prior = pilot if name == "ASQA" else set()
    if prior:
        for n in (300, 400):
            assert prior <= set(random.Random(42).sample(range(len(rows)), n))
    questions = [" ".join(r["question"].casefold().split()) for r in rows]
    assert all(questions) and len(set(questions)) == len(rows)
    pool = [i for i in range(len(rows)) if i not in prior]
    ids = sorted(random.Random(42).sample(pool, 400))
    assert not prior.intersection(ids)
    for i in ids:
        row = rows[i]
        assert len(row["docs"]) >= 10 and all(d["text"].strip() for d in row["docs"][:10])
        assert row["answer"] and row["qa_pairs" if prior else "claims"]
        if prior:
            assert all(q["short_answers"] for q in row["qa_pairs"])
    plan[name] = dict(source=spec["path"], sha256=spec["sha256"], population=len(rows),
                      eligible=len(pool), excluded=sorted(prior), indices=ids)
assert plan == read(p / "e2-routing-20261214/candidate-indices.json")
print("Both candidate draws match")
PY
```
