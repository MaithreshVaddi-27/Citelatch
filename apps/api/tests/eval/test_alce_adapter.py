"""ALCE adapter contract: citation rewrite, docs order, skip counting."""

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "alce_adapter",
    Path(__file__).resolve().parents[4] / "experiments" / "scripts" / "alce_adapter.py",
)
adapter = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(adapter)


def _rec(answer, provenance=None, q="What?"):
    return {
        "query_id": "q1",
        "answer": answer,
        "segment_provenance": provenance,
        "evaluation_sample": {"user_input": q, "response": answer, "retrieved_contexts": []},
    }


def test_rewrite_citations_segment_to_bracket():
    assert adapter.rewrite_citations("A [Segment 2] B [Segment 12].") == "A [2] B [12]."
    assert adapter.rewrite_citations("") == ""


def test_docs_ordered_by_segment_number():
    rec = _rec(
        "X [Segment 2]",
        provenance=[
            {"segment": 2, "text": "second", "filename": "b.txt"},
            {"segment": 1, "text": "first", "filename": "a.txt"},
        ],
    )
    docs = adapter.build_docs(rec)
    assert [d["text"] for d in docs] == ["first", "second"]
    assert docs[0]["title"] == "a.txt"


def test_convert_skips_answerless_and_maps_dataset_fields():
    alce = {"What?": {"question": "What?", "annotations": [{"long_answer": "gold"}], "qa_pairs": []}}
    items, skipped = adapter.convert(
        [_rec("Done [Segment 1]"), _rec("", provenance=None)], alce
    )
    assert len(items) == 1 and skipped == ["q1"]
    assert items[0]["output"] == "Done [1]"
    assert items[0]["annotations"] == [{"long_answer": "gold"}]
    assert items[0]["docs"] == []
