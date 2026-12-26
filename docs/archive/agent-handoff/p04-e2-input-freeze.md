# P04 · E2 input freeze and scoring checks

**2026-12-15 · D-028 · Local preparation complete.** No formal predictions or quality scores exist for these inputs. The owner deferred collection and kept compute local. P05 still requires qualifying E2 records.

## Exposure correction

The [previous draw](../../../experiments/results/e2-routing-20261214/candidate-indices.json) excluded the 120-question ASQA pilot. The [earlier Gate 3 run](../../../experiments/results/gate3-lite/alce-pilot-records.jsonl) used 20 questions, five shared with those 120. Ten of its questions remained in the previous 400. The original exclusion therefore missed prior exposure.

The [new draw](../../../experiments/results/e2-preparation-20261215/approved-indices.json) excludes all 135 distinct question IDs, including abstentions. I verified each prior ID against the original question. The [draw script](../../../experiments/results/e2-preparation-20261215/draw.py) takes a fresh seed-42 sample of 400 from the remaining 813 in source order. It retains 238 of the earlier 400. ELI5 is unchanged. The 5/5/21 fragments remain unscored and add no unique questions. Across the two new draws, all 800 questions are distinct after case folding and whitespace normalization. The comparison cannot rule out paraphrases, training exposure or shared evidence.

## Local inputs

| Dataset | Eligible | Selected | Source passages | References | Largest merged document |
| --- | ---: | ---: | ---: | --- | ---: |
| ASQA | 813 | 400 | 4,000 | 1,357 subquestions | 7,909 bytes |
| ELI5 | 1,000 | 400 | 4,000 | 1,200 claims | 9,966 bytes |

The [manifest](../../../experiments/results/e2-preparation-20261215/manifest.json) records hashes for both sources, the approved indices and the four local files. The payloads stay under the ignored directory `experiments/data/e2-preparation-20261215/{ASQA,ELI5}/`. Each `inputs.jsonl` row contains the source index, question, merged top-ten text in source order and its SHA-256. Only `references.jsonl` contains the answer labels. Pair on dataset and source index. ELI5 has no ASQA-style sample ID.

The [preparation command](../../../experiments/scripts/e2_scoped_preparation.py) reads the two pinned datasets without launching a model. I checked every merged document and reference against its source and reproduced both payloads byte for byte. To repeat from the repository root, use a fresh output directory. The tool refuses existing output paths.

```sh
set -eo pipefail
proof=experiments/results/e2-preparation-20261215
python3 "$proof/draw.py" | cmp - "$proof/approved-indices.json"
work=$(mktemp -d)
apps/api/.venv/bin/python experiments/scripts/e2_scoped_preparation.py --out "$work/inputs"
cmp "$work/inputs/manifest.json" "$proof/manifest.json"
```

## Coverage and scoring

Each dataset requires all four arms B1, B2, B3 and T-Full, with 400 distinct terminal assignments per arm. The [coverage check](../../../experiments/scripts/e2_scoped_scoring.py) uses paired IDs. Both requirements must hold separately on **each** dataset before a superiority claim is considered.

- At least 320 questions answered by both B2 and T-Full.
- At most 20 fewer T-Full answers than B2, measured as total B2 completions minus total T-Full completions. Report both directions of discordance.

A failed or incomplete run cannot pass. A coverage pass alone establishes no quality difference. I tested both boundaries and a mixed result in a temporary synthetic four-arm rehearsal. No synthetic predictions were retained as research evidence.

For a future offline check, add `--records ROOT` to the preparation command with a fresh output directory. It expects `ROOT/{ASQA,ELI5}/<arm>-records.jsonl` and matching `.manifest.json` sidecars. It validates each dataset and arm, generates delivered-answer inputs for a separate scorer, and writes the final manifest only when both datasets validate. Disregard an export directory without that manifest. Citation numbers refer to displayed evidence segments. Missing or invalid segment mappings stop the export. No answers are imputed.

The [adapter](../../../experiments/scripts/alce_adapter.py) now excludes abstention messages, joins the scoped question field to its reference and rejects ambiguous evidence numbering. On the archived 120-item pilot it aligned all 363 delivered records with their served evidence and excluded all 117 abstentions. That was a format check only. The ASQA proxy refuses data without reference subquestions.

## Remaining dependencies

- The [formal design](../research-readiness/benchmark-and-experiment-design.md) calls for 3,200 analyses, an independent citation scorer and blinded human judgments. Provision and freeze the scorer separately from generation and verification. Validate its expected input format and preserve per-item outputs. No external scorer ran. The local FEVER check is a development diagnostic.
- The live scoped command remains ASQA-only. Both datasets have prepared offline inputs. Formal collection still needs a launcher for the exact paired inputs, verified model identities, approved hardware, and a clean freeze. Recheck ingestion, timing and request attribution before launch. The earlier ASQA same-model T-Full-local averaged 25.45 terminal seconds per question, while the distinct-model E4 T-Full pilot averaged 127.04. The datasets and configurations differ. These timings do not support a reliable duration estimate for formal E2.
- The [API schema](../../../apps/api/app/api/v1/schemas/analysis.py) deliberately withholds rejected drafts. This export covers delivered answers only. Agree on protected audit access or amend the endpoint before collecting. The earlier B2 scores were tied, so a matched confidence ranking still needs a defined method. Freeze the human annotation protocol, scoring family and handling of abstentions before inference. No recruitment or cloud use is authorized.
