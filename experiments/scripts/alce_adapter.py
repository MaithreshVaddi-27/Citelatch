#!/usr/bin/env python3
"""TrustRAG runner results -> ALCE eval.py input format (E2 scoped/official).

Input: a run_baseline_eval result JSON (queries[] with answer/claims/
segment_provenance, persisted since bbfa31a) plus the official ALCE dataset
file (ASQA/QAMPARI/ELI5 .jsonl or .json). Output: {"data":[...]} for
princeton-nlp/ALCE eval.py --f OUT --citations [--qa --mauve --claims_nli].

Mapping (pre-registered in CLOUD-GPU-PLAN.md):
- output: delivered answer_cited with [Segment n] rewritten to [n]
  (eval.py parses 1-indexed [n] into docs[n-1]).
- docs: segment_provenance ordered by segment number -> {title, text}.
  Fallback: evaluation_sample.retrieved_contexts in served order.
- question/annotations/qa_pairs/answer: from the ALCE dataset item matched
  by exact question text (runner rows carry the ALCE question verbatim).
Records without an answer (abstained/failed) are skipped and counted --
completed% is reported by the E2 analysis, never silently dropped.
"""

import argparse
import json
import re
from pathlib import Path

_SEGMENT_RE = re.compile(r"\[Segment\s+(\d+)\]")


def rewrite_citations(answer: str) -> str:
    return _SEGMENT_RE.sub(r"[\1]", answer or "")


def build_docs(record: dict) -> list[dict]:
    provenance = record.get("segment_provenance")
    if isinstance(provenance, list) and provenance:
        segs = [s for s in provenance if isinstance(s, dict) and s.get("segment") is not None]
        segs.sort(key=lambda s: int(s["segment"]))
        if segs:
            return [
                {
                    "title": str(s.get("filename") or s.get("title") or f"Segment {s['segment']}"),
                    "text": str(s.get("text") or ""),
                }
                for s in segs
            ]
    contexts = (record.get("evaluation_sample") or {}).get("retrieved_contexts") or []
    return [{"title": f"Segment {i + 1}", "text": str(t)} for i, t in enumerate(contexts)]


def load_alce(path: Path) -> dict[str, dict]:
    text = path.read_text(encoding="utf-8")
    items: list[dict]
    try:
        data = json.loads(text)
        items = data["data"] if isinstance(data, dict) else data
    except json.JSONDecodeError:
        items = [json.loads(line) for line in text.splitlines() if line.strip()]
    return {str(it.get("question")): it for it in items if isinstance(it, dict)}


def convert(records: list[dict], alce_by_question: dict[str, dict]) -> tuple[list[dict], list[str]]:
    items, skipped = [], []
    for rec in records:
        answer = rec.get("answer") or (rec.get("evaluation_sample") or {}).get("response") or ""
        sample_q = (rec.get("evaluation_sample") or {}).get("user_input") or ""
        src = alce_by_question.get(sample_q, {})
        if not str(answer).strip():
            skipped.append(str(rec.get("query_id")))
            continue
        items.append(
            {
                "question": src.get("question", sample_q),
                "output": rewrite_citations(str(answer)),
                "docs": build_docs(rec),
                "answer": src.get("answer", ""),
                "annotations": src.get("annotations"),
                "qa_pairs": src.get("qa_pairs"),
                "claims": src.get("claims"),
            }
        )
    return items, skipped


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--runner-result", required=True, type=Path)
    ap.add_argument("--alce-data", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    runner = json.loads(args.runner_result.read_text(encoding="utf-8"))
    records = runner.get("queries") or []
    items, skipped = convert(records, load_alce(args.alce_data))
    args.out.write_text(json.dumps({"data": items}, indent=1), encoding="utf-8")
    print(f"wrote {len(items)} items -> {args.out}; skipped(no answer)={len(skipped)} {skipped[:5]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
