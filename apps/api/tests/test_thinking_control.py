"""
Tests for the thinking control (audit change B4).

A thinking model spends most of its wall-clock writing the reasoning trace.
Measured on qwen3:1.7b, the trace bought nothing for two of the pipeline's
three LLM tasks and cost 4-16x the time:

| Task | With thinking | Without |
|---|---|---|
| NLI — one claim vs the premise | 5687 ms | 1299 ms |
| Fused decompose + verify | 6369 ms | 1213 ms |
| Recovery query rewrite | ~16.5 s | ~0.3 s |

The switch is only sent to models that actually think (a non-thinking model
rejects the field), and the verifier's use of it is a config value.
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from app.llm.llm_ledger import _extract_usage
from app.llm.providers.capabilities import verification_cap_kwargs


def test_think_is_added_for_a_reasoning_model():
    kwargs = verification_cap_kwargs("ollama", "qwen3:1.7b", max_tokens=384, think=False)
    assert kwargs["think"] is False


def test_think_is_not_added_for_a_non_reasoning_model():
    """A non-thinking model rejects the field, so it must not be sent."""
    kwargs = verification_cap_kwargs("ollama", "gemma3:1b", max_tokens=384, think=False)
    assert "think" not in kwargs


def test_think_is_omitted_when_not_requested():
    kwargs = verification_cap_kwargs("ollama", "qwen3:1.7b", max_tokens=384)
    assert "think" not in kwargs


def test_think_is_never_added_to_a_cloud_provider():
    """Gemini rejects foreign parameters, so the switch must not leak."""
    kwargs = verification_cap_kwargs("gemini", "gemini-3.5-flash-lite", max_tokens=384, think=False)
    assert kwargs == {"max_output_tokens": 384}


def test_the_verification_thinking_setting_defaults_to_off():
    """The measured setting: the trace is not worth its cost."""
    from app.config import get_model_config

    assert get_model_config().verification_thinking is False


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("model", "options", "expected"),
    [
        ("qwen3:1.7b", {"think": False}, False),
        ("granite4.2:3b", {}, False),
        ("granite4.2:3b", {"think": True}, True),
        ("phi3.5:latest", {}, None),
    ],
)
async def test_the_ollama_client_sends_the_think_switch(monkeypatch, model, options, expected):
    """The switch has to reach the wire, not just the kwargs."""
    from app.llm.providers.ollama import ChatOllamaClient

    captured: dict = {}

    class _FakeResponse:
        status_code = 200

        def json(self):
            return {"message": {"content": "OK"}, "prompt_eval_count": 37, "eval_count": 4}

        def raise_for_status(self):
            return None

    class _FakeClient:
        async def post(self, endpoint, json=None):
            captured["payload"] = json
            return _FakeResponse()

    monkeypatch.setenv("DEEP_REASONING_MODE", "false")
    monkeypatch.setenv("LOCAL_LLM_NUM_CTX", "3072")
    client = ChatOllamaClient(base_url="http://127.0.0.1:11434", model=model)
    with patch("app.llm.providers.ollama.get_global_semaphore", MagicMock()):
        with patch(
            "app.llm.providers.ollama._get_shared_http_client",
            MagicMock(return_value=MagicMock(return_value=_FakeClient())),
        ):
            result = await client._agenerate(
                [("user", "hello")],  # type: ignore[arg-type]
                **options,
            )

    assert captured["payload"].get("think") is expected
    assert captured["payload"]["options"]["num_ctx"] == 3072
    assert _extract_usage(result.generations[0].message) == (37, 4)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("label", "model", "expected"),
    [
        ("MLX", "Qwen3.5-2B", {"enable_thinking": False}),
        ("llama.cpp", "SmolLM3-3B", {"enable_thinking": False}),
        ("llama.cpp", "LFM2.5-2.6B", None),
    ],
)
async def test_local_direct_answer_and_usage(monkeypatch, label, model, expected):
    from unittest.mock import AsyncMock

    from app.llm.providers.llama_cpp import ChatLlamaCppClient

    monkeypatch.setenv("DEEP_REASONING_MODE", "false")
    client = ChatLlamaCppClient(provider_label=label, model=model)
    response = MagicMock()
    response.json.return_value = {
        "choices": [
            {"message": {"content": None, "reasoning": "private"}, "finish_reason": "length"}
        ],
        "usage": {"prompt_tokens": 80, "completion_tokens": 512},
    }
    with patch("app.llm.providers.llama_cpp._shared_http_client") as http:
        post = http.return_value.post = AsyncMock(return_value=response)
        result = await client._agenerate([("user", "hello")])  # type: ignore[list-item]
    payload = post.await_args.kwargs["json"]
    assert payload.get("chat_template_kwargs") == expected
    message = result.generations[0].message
    assert message.content == ""
    assert message.response_metadata["finish_reason"] == "length"
    assert _extract_usage(message) == (80, 512)
