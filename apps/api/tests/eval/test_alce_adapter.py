"""ALCE adapter contract: citation rewrite, docs order, skip counting."""

import importlib.util
from pathlib import Path

import pytest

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
    alce = {
        "What?": {"question": "What?", "annotations": [{"long_answer": "gold"}], "qa_pairs": []}
    }
    items, skipped = adapter.convert([_rec("Done [Segment 1]"), _rec("", provenance=None)], alce)
    assert len(items) == 1 and skipped == ["q1"]
    assert items[0]["output"] == "Done [1]"
    assert items[0]["annotations"] == [{"long_answer": "gold"}]
    assert items[0]["docs"] == []


def test_scoped_answer_uses_reference_claims_and_excludes_abstention_text():
    rec = {
        "question": "Why?",
        "status": "completed",
        "sample_idx": 0,
        "answer": "X [Segment 1]",
        "claims": ["generated"],
        "segment_provenance": [{"segment": 1, "text": "evidence"}],
    }
    refs = {"Why?": {"question": "Why?", "claims": ["gold"]}}
    withheld = rec | {"sample_idx": 1, "status": "abstained", "answer": "I cannot answer."}
    rows, skipped = adapter.convert([rec, withheld], refs)
    assert skipped == ["1"] and len(rows) == 1
    assert rows[0]["question"] == "Why?" and rows[0]["claims"] == ["gold"]
    assert rows[0]["output"] == "X [1]"
    with pytest.raises(ValueError, match="question"):
        adapter.convert([rec], {})


@pytest.mark.parametrize("segments", [[1, 1], [0], [1, 3], [None]])
def test_never_renumber_invalid_segment_provenance(segments):
    with pytest.raises(ValueError, match="segment"):
        adapter.build_docs(_rec("X", [{"segment": i, "text": "evidence"} for i in segments]))
