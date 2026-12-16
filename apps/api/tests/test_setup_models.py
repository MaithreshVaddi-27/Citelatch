"""Offline setup contracts. No weights, network, or GPU required."""

import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

SETUP = Path(__file__).resolve().parents[3] / "scripts" / "setup"


@pytest.mark.parametrize("mode", ["failure", "corrupt", "skip"])
def test_bootstrap_rejects_incomplete_cache(tmp_path, monkeypatch, mode):
    monkeypatch.syspath_prepend(str(SETUP))
    import ensure_onnx_models as setup

    monkeypatch.setenv("MODEL_CACHE_DIR", str(tmp_path))
    monkeypatch.setenv("SKIP_ONNX_EXPORT", "1" if mode == "skip" else "0")
    monkeypatch.setattr(sys, "argv", ["ensure"] + (["--verify"] if mode == "corrupt" else []))
    embedding, ranker = setup._model_paths(tmp_path, setup.get_model_config())
    embedding.touch()
    if mode == "corrupt":
        ranker.write_bytes(b"invalid graph")
    monkeypatch.setattr(setup, "_verify_l2_norm", lambda *_: True)
    monkeypatch.setattr(setup, "_export_reranker_onnx", lambda *_: False)
    assert setup.main() == 1


def test_failed_quantization_preserves_previous_export(tmp_path, monkeypatch):
    from transformers import AutoTokenizer

    from app.rag.retrieval import onnx_reranker as module

    target = tmp_path / "reranker_int8.onnx"
    target.write_bytes(b"last good graph")
    tokenizer = Mock(return_value=dict.fromkeys(["input_ids", "attention_mask", "token_type_ids"]))
    loader = Mock(return_value=tokenizer)
    monkeypatch.setattr(AutoTokenizer, "from_pretrained", loader)

    def export(_model, _inputs, path, **kwargs):
        Path(path).write_bytes(b"unquantized graph")

    def fail_quantization(source, destination, *, weight_type):
        raise ValueError("quantization failed")

    monkeypatch.setitem(sys.modules, "torch", Mock(onnx=Mock(export=export)))
    monkeypatch.setitem(
        sys.modules, "onnxruntime.quantization", Mock(quantize_dynamic=fail_quantization)
    )
    with pytest.raises(ValueError, match="quantization failed"):
        module.export_crossencoder_to_onnx(Mock(), str(target))
    assert (
        loader.call_args.kwargs["revision"] == module.get_settings().hf_reranker_tokenizer_revision
    )
    assert target.read_bytes() == b"last good graph"
