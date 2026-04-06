from __future__ import annotations

import json

import httpx
import pytest
import respx

from clients.openrouter import (
    AuthenticationError,
    InsufficientCreditsError,
    InvalidResponseError,
    OpenRouterClient,
    RateLimitError,
)

BASE = "https://openrouter.ai/api/v1"


def _ok_response(content: str) -> dict:
    return {
        "choices": [{"message": {"content": content}}]
    }


@pytest.mark.asyncio
async def test_successful_request() -> None:
    with respx.mock(base_url=BASE) as mock:
        mock.post("/chat/completions").mock(
            return_value=httpx.Response(200, json=_ok_response('{"result": 1}'))
        )
        async with OpenRouterClient(api_key="sk-or-testkey12345") as client:
            content = await client.chat(
                model="test/model",
                messages=[{"role": "user", "content": "hi"}],
            )
    assert content == '{"result": 1}'


@pytest.mark.asyncio
async def test_401_raises_auth_error() -> None:
    with respx.mock(base_url=BASE) as mock:
        mock.post("/chat/completions").mock(
            return_value=httpx.Response(401)
        )
        async with OpenRouterClient(api_key="sk-or-testkey12345") as client:
            with pytest.raises(AuthenticationError):
                await client.chat(model="m", messages=[])


@pytest.mark.asyncio
async def test_402_raises_credits_error() -> None:
    with respx.mock(base_url=BASE) as mock:
        mock.post("/chat/completions").mock(
            return_value=httpx.Response(402)
        )
        async with OpenRouterClient(api_key="sk-or-testkey12345") as client:
            with pytest.raises(InsufficientCreditsError):
                await client.chat(model="m", messages=[])


@pytest.mark.asyncio
async def test_429_retries_then_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    # Speed up backoff for tests
    monkeypatch.setattr("clients.openrouter._BACKOFF_BASE", 0.01)

    call_count = 0

    def _handler(request: httpx.Request) -> httpx.Response:
        nonlocal call_count
        call_count += 1
        return httpx.Response(429)

    with respx.mock(base_url=BASE) as mock:
        mock.post("/chat/completions").mock(side_effect=_handler)
        async with OpenRouterClient(api_key="sk-or-testkey12345") as client:
            with pytest.raises(RateLimitError):
                await client.chat(model="m", messages=[])

    # 1 initial + 4 retries = 5 calls
    assert call_count == 5


@pytest.mark.asyncio
async def test_502_retries_then_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("clients.openrouter._BACKOFF_BASE", 0.01)

    with respx.mock(base_url=BASE) as mock:
        mock.post("/chat/completions").mock(return_value=httpx.Response(502))
        async with OpenRouterClient(api_key="sk-or-testkey12345") as client:
            from clients.openrouter import ModelUnavailableError

            with pytest.raises(ModelUnavailableError):
                await client.chat(model="m", messages=[])


@pytest.mark.asyncio
async def test_no_retry_on_401() -> None:
    call_count = 0

    def _handler(request: httpx.Request) -> httpx.Response:
        nonlocal call_count
        call_count += 1
        return httpx.Response(401)

    with respx.mock(base_url=BASE) as mock:
        mock.post("/chat/completions").mock(side_effect=_handler)
        async with OpenRouterClient(api_key="sk-or-testkey12345") as client:
            with pytest.raises(AuthenticationError):
                await client.chat(model="m", messages=[])

    assert call_count == 1  # No retries on 401


class TestStripMarkdownFences:
    def test_strips_json_fence(self) -> None:
        text = "```json\n{\"a\": 1}\n```"
        assert OpenRouterClient.strip_markdown_fences(text) == '{"a": 1}'

    def test_strips_plain_fence(self) -> None:
        text = "```\n{\"a\": 1}\n```"
        assert OpenRouterClient.strip_markdown_fences(text) == '{"a": 1}'

    def test_no_fence_passthrough(self) -> None:
        text = '{"a": 1}'
        assert OpenRouterClient.strip_markdown_fences(text) == '{"a": 1}'


class TestExtractJSON:
    def test_parses_plain_json(self) -> None:
        result = OpenRouterClient.extract_json('{"key": "value"}')
        assert result == {"key": "value"}

    def test_parses_fenced_json(self) -> None:
        result = OpenRouterClient.extract_json("```json\n{\"key\": \"value\"}\n```")
        assert result == {"key": "value"}

    def test_invalid_json_raises(self) -> None:
        with pytest.raises(InvalidResponseError):
            OpenRouterClient.extract_json("not json at all")
