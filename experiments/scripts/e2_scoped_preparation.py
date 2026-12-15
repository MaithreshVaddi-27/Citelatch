"""Prepare local E2 inputs, or check a completed set of four arms per dataset.

Run from the repo root. No inference, network access or official scoring.
Keep the output under experiments/data/ because it includes reference material.
"""

import argparse
import hashlib
import json
from pathlib import Path

from _common import DATA
from alce_adapter import convert
from arm_manifest import read_arms, sha256_file
from e2_scoped_generation import APPROVED_SAMPLE, APPROVED_SHA256, approved_indices, merged_doc
from run_experiment import preset_env

ARMS = ("B1", "B2", "B3", "T-Full")


def check_records(folder, src, inputs, references, dest):
    from app.rag.generation.context import extract_citations
    from e2_scoped_scoring import coverage_check

    paths = {arm: folder / f"{arm}-records.jsonl" for arm in ARMS}
    arms, _ = read_arms([f"{arm}={path}" for arm, path in paths.items()], "sample_idx", src)
    by_id = {item["sample_idx"]: item for item in inputs}
    gold = {r["question"]: r for r in references}
    coverage = coverage_check(arms["B2"], arms["T-Full"], list(by_id))
    analyses = set()
    for arm, rows in arms.items():
        stamp = json.loads(paths[arm].with_suffix(".manifest.json").read_bytes())
        if stamp["env"] != preset_env(arm) or stamp["expected_ids"] != list(by_id):
            raise ValueError(f"{arm} preset or sample mismatch")
        if stamp["inputs"].get(APPROVED_SAMPLE.name) != APPROVED_SHA256:
            raise ValueError("Unpinned sample plan")
        if arm in ("B3", "T-Full") and not stamp["freeze"].get("verifier"):
            raise ValueError("Missing distinct verifier freeze")
        if len({row.get("kb_id") for row in rows}) != len(inputs):
            raise ValueError(f"{arm} requires one knowledge base per question")
        for row in rows:
            item = by_id[row["sample_idx"]]
            if (
                not row.get("analysis_id")
                or row["analysis_id"] in analyses
                or not row.get("kb_id")
                or row.get("question") != item["question"]
                or row.get("document_sha256") != item["document_sha256"]
            ):
                raise ValueError(f"{arm} analysis or input mismatch")
            if row["status"] == "completed":
                segments = row.get("segment_provenance") or []
                if not segments or any(
                    not 1 <= n <= len(segments) for n in extract_citations(row.get("answer") or "")
                ):
                    raise ValueError(f"{arm} missing evidence or invalid citation number")
            analyses.add(row["analysis_id"])
        converted, skipped = convert(rows, gold)
        if len(skipped) != sum(r["status"] == "abstained" for r in rows):
            raise ValueError(f"{arm} missing delivered answer")
        with (dest / f"{arm}-delivered.json").open("x", encoding="utf-8") as stream:
            json.dump({"data": converted}, stream, ensure_ascii=False)
    return coverage


def _selected_rows(src, ids, population):
    # shortcut: both SHA-pinned arrays use four-space indentation, revisit for new sources.
    selected = set(ids)
    index = 0
    row = bytearray()
    with src.open("rb") as stream:
        if stream.readline() != b"[\n":
            raise ValueError("Expected an ALCE array")
        for line in stream:
            if line == b"]":
                break
            if index in selected:
                row.extend(line)
            if line in (b"    },\n", b"    }\n"):
                if index in selected:
                    yield index, json.loads(row.rstrip().removesuffix(b","))
                    row.clear()
                index += 1
        else:
            raise ValueError("Incomplete ALCE array")
    if index != population:
        raise ValueError("ALCE population mismatch")


def prepare(dataset, spec, dest, records=None):
    src = DATA / spec["source"]
    ids = approved_indices(dataset, src, spec["population"], 400)
    inputs, references = [], []
    labels = "qa_pairs" if dataset == "ASQA" else "claims"
    for idx, row in _selected_rows(src, ids, spec["population"]):
        docs = row["docs"][:10]
        if len(docs) != 10 or any(not doc["text"].strip() for doc in docs):
            raise ValueError(f"{dataset} {idx} missing top-ten evidence")
        question = row["question"]
        if not question.strip() or len(question) > 2000 or not row["answer"] or not row[labels]:
            raise ValueError(f"{dataset} {idx} missing or invalid question or reference")
        if dataset == "ASQA" and not all(q["short_answers"] for q in row[labels]):
            raise ValueError(f"ASQA {idx} missing short answer")
        document = merged_doc(row)
        inputs.append(
            {
                "sample_idx": idx,
                "question": question,
                "document": document,
                "document_sha256": hashlib.sha256(document.encode()).hexdigest(),
            }
        )
        references.append(
            {
                "sample_idx": idx,
                **{
                    k: row[k]
                    for k in ("question", "sample_id", "answer", "annotations", labels)
                    if k in row
                },
            }
        )
    if len({" ".join(item["question"].casefold().split()) for item in inputs}) != 400:
        raise ValueError(f"Duplicate {dataset} questions")
    dest.mkdir()
    report = {
        "source_sha256": spec["sha256"],
        "questions": len(inputs),
        "reference_units": sum(len(r[labels]) for r in references),
    }
    for name, items in (("inputs", inputs), ("references", references)):
        path = dest / f"{name}.jsonl"
        with path.open("x", encoding="utf-8") as stream:
            for item in items:
                print(json.dumps(item, ensure_ascii=False), file=stream)
        report[f"{name}_sha256"] = sha256_file(path)
    if records is not None:
        report["coverage"] = check_records(records / dataset, src, inputs, references, dest)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--records", type=Path, help="Parent of ASQA/ and ELI5/ arm directories")
    args = parser.parse_args()
    if sha256_file(APPROVED_SAMPLE) != APPROVED_SHA256:
        raise ValueError("Approved sample file changed")
    plan = json.loads(APPROVED_SAMPLE.read_bytes())
    args.out.mkdir(parents=True, exist_ok=False)
    report = {"sample_sha256": APPROVED_SHA256}
    for dataset in ("ASQA", "ELI5"):
        report[dataset] = prepare(dataset, plan[dataset], args.out / dataset, args.records)
    if args.records is not None:
        report["both_coverage_checks_passed"] = all(
            report[name]["coverage"]["coverage_passed"] for name in ("ASQA", "ELI5")
        )
    with (args.out / "manifest.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)


if __name__ == "__main__":
    main()
