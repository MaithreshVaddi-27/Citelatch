#!/usr/bin/env python3
"""Build blinded paired Q7 (`q7.v1`) JSONL annotation files without dropping abstentions.

Replaces the legacy CSV `make_annotation_sample.py` (kept intact for history),
which left `evidence` blank, dropped abstentions, and hardcoded `"trustrag"`.

Inputs are two paired JSONL run files (one per arm, matched on question ID):
each line carries:
  - question_id (str), dataset (str), question (str)
  - passages: list[{segment, doc_id?, filename?, version?, effective_from?, effective_until?, text}]
  - delivered (bool), answer (str|None), cited_segments (list[int]?)
  - analysis_id (str?), automated_verdict (str?)  # kept ONLY in deblinding_key.jsonl

Outputs (in a new directory; refuses to overwrite existing files):
  - annotator_blinded.jsonl   (NO arm/system names, NO verdicts, NO latencies)
  - deblinding_key.jsonl      (KEEP FROM R1, R2, AND ADJ until adjudicated lock)
  - sample_manifest.json      (seed, counts, SHA-256 of outputs & inputs)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "q7.v1"
WITHHELD_PLACEHOLDER = "[No answer delivered — system withheld response]"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _sanitize_passages(raw: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    for idx, p in enumerate(raw or [], start=1):
        cleaned.append(
            {
                "segment": int(p.get("segment", idx)),
                "doc_id": p.get("doc_id"),
                "filename": p.get("filename"),
                "version": p.get("version"),
                "effective_from": p.get("effective_from"),
                "effective_until": p.get("effective_until"),
                "text": str(p.get("text", "")),
            }
        )
    return cleaned


def _format_slot(rec: dict[str, Any]) -> dict[str, Any]:
    delivered = bool(rec.get("delivered", False))
    text = (rec.get("answer") or "").strip() if delivered else ""
    if not delivered or not text:
        return {
            "delivered": False,
            "text": WITHHELD_PLACEHOLDER,
            "cited_segments": [],
        }
    return {
        "delivered": True,
        "text": text,
        "cited_segments": [int(s) for s in (rec.get("cited_segments") or [])],
    }


def build_paired_sample(
    arm_a_name: str,
    arm_a_rows: list[dict[str, Any]],
    arm_b_name: str,
    arm_b_rows: list[dict[str, Any]],
    *,
    seed: int = 42,
    split: str = "scored",
    id_prefix: str = "q7",
    run_commit: str | None = None,
    config_version: str | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Pair two arm JSONLs by question_id, retaining all abstentions."""

    def _index_unique(rows: list[dict[str, Any]], label: str) -> dict[str, dict[str, Any]]:
        out: dict[str, dict[str, Any]] = {}
        for row in rows:
            qid = str(row["question_id"])
            if qid in out:
                raise ValueError(f"Duplicate question_id '{qid}' in {label}.")
            out[qid] = row
        return out

    index_a = _index_unique(arm_a_rows, arm_a_name)
    index_b = _index_unique(arm_b_rows, arm_b_name)
    shared_ids = sorted(set(index_a) & set(index_b))
    if not shared_ids:
        raise ValueError("No matching question_id values across arm A and arm B.")
    if set(index_a) != set(index_b):
        missing_a = len(set(index_b) - set(index_a))
        missing_b = len(set(index_a) - set(index_b))
        raise ValueError(
            f"Unpaired inputs: {missing_a} missing from {arm_a_name}, "
            f"{missing_b} missing from {arm_b_name}."
        )

    rng = random.Random(seed)  # noqa: S311 — reproducible A/B swap, not security
    blinded: list[dict[str, Any]] = []
    keys: list[dict[str, Any]] = []
    for idx, qid in enumerate(shared_ids, start=1):
        ra = index_a[qid]
        rb = index_b[qid]
        flip = rng.random() < 0.5
        slot_a_rec, slot_a_arm = (rb, arm_b_name) if flip else (ra, arm_a_name)
        slot_b_rec, slot_b_arm = (ra, arm_a_name) if flip else (rb, arm_b_name)
        item_id = f"{id_prefix}-{idx:04d}"
        passages = _sanitize_passages(ra.get("passages") or rb.get("passages"))
        source_hash = hashlib.sha256(f"{ra.get('dataset', '')}:{qid}".encode()).hexdigest()

        blinded.append(
            {
                "schema_version": SCHEMA_VERSION,
                "item_id": item_id,
                "split": split,
                "dataset": str(ra.get("dataset") or rb.get("dataset") or "unknown"),
                "source_question_id": f"sha256:{source_hash[:16]}",
                "question": str(ra.get("question") or rb.get("question") or ""),
                "passages": passages,
                "slot_a": _format_slot(slot_a_rec),
                "slot_b": _format_slot(slot_b_rec),
            }
        )
        keys.append(
            {
                "schema_version": SCHEMA_VERSION,
                "item_id": item_id,
                "original_question_id": qid,
                "slot_a_arm": slot_a_arm,
                "slot_b_arm": slot_b_arm,
                "slot_a_delivered": bool(slot_a_rec.get("delivered", False)),
                "slot_b_delivered": bool(slot_b_rec.get("delivered", False)),
                "slot_a_analysis_id": slot_a_rec.get("analysis_id"),
                "slot_b_analysis_id": slot_b_rec.get("analysis_id"),
                "slot_a_automated_verdict": slot_a_rec.get("automated_verdict"),
                "slot_b_automated_verdict": slot_b_rec.get("automated_verdict"),
                "run_commit": run_commit,
                "config_version": config_version,
                "swap_seed": seed,
            }
        )
    return blinded, keys


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("x", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build paired blinded Q7 (q7.v1) JSONL files.")
    parser.add_argument("--arm-a-name", required=True)
    parser.add_argument("--arm-a-jsonl", type=Path, required=True)
    parser.add_argument("--arm-b-name", required=True)
    parser.add_argument("--arm-b-jsonl", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--split", default="scored", choices=("calibration", "scored"))
    parser.add_argument("--run-commit", default=None)
    parser.add_argument("--config-version", default=None)
    args = parser.parse_args()

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    blinded_path = out_dir / "annotator_blinded.jsonl"
    key_path = out_dir / "deblinding_key.jsonl"
    manifest_path = out_dir / "sample_manifest.json"
    for p in (blinded_path, key_path, manifest_path):
        if p.exists():
            raise SystemExit(f"Refusing to overwrite existing output: {p}")

    blinded, keys = build_paired_sample(
        args.arm_a_name,
        load_jsonl(args.arm_a_jsonl),
        args.arm_b_name,
        load_jsonl(args.arm_b_jsonl),
        seed=args.seed,
        split=args.split,
        run_commit=args.run_commit,
        config_version=args.config_version,
    )
    _write_jsonl(blinded_path, blinded)
    _write_jsonl(key_path, keys)

    manifest = {
        "schema_version": SCHEMA_VERSION,
        "split": args.split,
        "n_items": len(blinded),
        "arms": [args.arm_a_name, args.arm_b_name],
        "seed": args.seed,
        "run_commit": args.run_commit,
        "config_version": args.config_version,
        "inputs_sha256": {
            str(args.arm_a_jsonl): sha256_file(args.arm_a_jsonl),
            str(args.arm_b_jsonl): sha256_file(args.arm_b_jsonl),
        },
        "outputs_sha256": {
            blinded_path.name: sha256_file(blinded_path),
            key_path.name: sha256_file(key_path),
        },
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(blinded)} blinded items -> {blinded_path}")
    print(f"wrote deblinding key (KEEP FROM ANNOTATORS) -> {key_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
