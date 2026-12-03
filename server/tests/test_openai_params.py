"""The extraction call must work on both gpt-4o-style and reasoning models.

Verified against the live API on 2026-12-03: gpt-4o and gpt-5.4-mini accept
temperature=0; gpt-5.5 and the gpt-6 family return 400 for it and accept
reasoning_effort instead. Every GPT-5+ model rejects max_tokens.
"""

from unittest.mock import MagicMock

import httpx
import pytest
from openai import BadRequestError

import ai_engine

MESSAGES = [{"role": "user", "content": "x"}]


def _bad_request(message: str) -> BadRequestError:
    request = httpx.Request("POST", "https://api.openai.com/v1/chat/completions")
    response = httpx.Response(400, request=request)
    return BadRequestError(message, response=response, body=None)


@pytest.fixture
def create(monkeypatch):
    mock = MagicMock(return_value="ok")
    monkeypatch.setattr(ai_engine.client.chat.completions, "create", mock)
    ai_engine._models_without_temperature.clear()
    yield mock
    ai_engine._models_without_temperature.clear()


def test_uses_max_completion_tokens_never_max_tokens(create):
    ai_engine._create_extraction_completion("gpt-4o", MESSAGES)
    kwargs = create.call_args.kwargs
    assert "max_tokens" not in kwargs
    assert kwargs["max_completion_tokens"] >= 8000
    assert kwargs["response_format"] == {"type": "json_object"}


def test_sends_temperature_zero_when_the_model_accepts_it(create):
    assert ai_engine._create_extraction_completion("gpt-5.4-mini", MESSAGES) == "ok"
    assert create.call_count == 1
    assert create.call_args.kwargs["temperature"] == 0
    assert "reasoning_effort" not in create.call_args.kwargs


def test_falls_back_once_and_remembers_models_that_reject_temperature(create):
    create.side_effect = [
        _bad_request("Unsupported value: 'temperature' does not support 0 with this model."),
        "ok",
        "ok",
    ]
    assert ai_engine._create_extraction_completion("gpt-6.2-sol", MESSAGES) == "ok"
    retry = create.call_args.kwargs
    assert "temperature" not in retry
    assert retry["reasoning_effort"] == "low"

    # Second call goes straight to the working parameters: no wasted 400.
    ai_engine._create_extraction_completion("gpt-6.2-sol", MESSAGES)
    assert create.call_count == 3
    assert "temperature" not in create.call_args.kwargs


def test_other_bad_requests_are_not_swallowed(create):
    create.side_effect = _bad_request("Invalid 'messages': empty array")
    with pytest.raises(BadRequestError):
        ai_engine._create_extraction_completion("gpt-4o", MESSAGES)
    assert create.call_count == 1
