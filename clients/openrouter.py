from __future__ import annotations

import asyncio
import json
import re
from types import TracebackType
from typing import Any

import httpx


# ---------------------------------------------------------------------------
# Custom exceptions
# ---------------------------------------------------------------------------


class OpenRouterError(Exception):
    """Base exception for OpenRouter API errors."""


class AuthenticationError(OpenRouterError):
    """401 — API key is invalid or missing."""


class InsufficientCreditsError(OpenRouterError):
    """402 — Insufficient credits on OpenRouter account."""


class RateLimitError(OpenRouterError):
    """429 — Rate limit exceeded after all retries."""


class ModelUnavailableError(OpenRouterError):
    """502/503/504 — Model is temporarily unavailable."""


class InvalidResponseError(OpenRouterError):
    """LLM response is not valid JSON or does not match expected format."""


# ---------------------------------------------------------------------------
# Token budget presets
# ---------------------------------------------------------------------------

TOKEN_BUDGETS: dict[str, dict[str, Any]] = {
    "keyword_research": {"max_tokens": 4096, "temperature": 0.3},
    "profile_analysis": {"max_tokens": 8192, "temperature": 0.2},
    "reanalysis": {"max_tokens": 8192, "temperature": 0.2},
}

# Status codes that should be retried
_RETRYABLE_STATUSES = {429, 502, 503, 504}
# Status codes that must never be retried
_NO_RETRY_STATUSES = {400, 401, 402, 404}

_MAX_RETRIES = 4
_BACKOFF_BASE = 1.5  # seconds


class OpenRouterClient:
    """Async HTTP client for the OpenRouter API.

    Manages a single shared httpx.AsyncClient with retry logic and JSON
    extraction. All LLM calls must go through this client.

    Usage::

        async with OpenRouterClient(api_key="sk-or-...") as client:
            response = await client.chat(model="anthropic/claude-opus-4-5", messages=[...])

    Attributes:
        BASE_URL: OpenRouter API base URL.
    """

    BASE_URL = "https://openrouter.ai/api/v1"

    def __init__(self, api_key: str) -> None:
        """Initialise the client.

        Args:
            api_key: OpenRouter API key (never logged).
        """
        self._api_key = api_key
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> OpenRouterClient:
        """Open the underlying HTTP client."""
        self._client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/linkedin-optimizer",
                "X-Title": "LinkedIn Profile Optimizer",
            },
            timeout=httpx.Timeout(connect=10.0, read=180.0, write=30.0, pool=10.0),
        )
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Close the underlying HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        budget_key: str = "profile_analysis",
        response_format: dict[str, str] | None = None,
        timeout: float | None = None,
    ) -> str:
        """Send a chat completion request.

        Args:
            model: OpenRouter model identifier.
            messages: List of message dicts with 'role' and 'content'.
            budget_key: Key into TOKEN_BUDGETS for max_tokens / temperature.
            response_format: Optional response_format dict (e.g. {"type": "json_object"}).
            timeout: Optional override for read timeout in seconds.

        Returns:
            The assistant's message content as a string.

        Raises:
            AuthenticationError: On 401.
            InsufficientCreditsError: On 402.
            RateLimitError: On 429 after all retries.
            ModelUnavailableError: On 502/503/504 after all retries.
            InvalidResponseError: On unexpected response shape.
            OpenRouterError: On other HTTP errors.
        """
        assert self._client is not None, "Client must be used as async context manager"

        budget = TOKEN_BUDGETS.get(budget_key, TOKEN_BUDGETS["profile_analysis"])
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "max_tokens": budget["max_tokens"],
            "temperature": budget["temperature"],
        }
        if response_format:
            payload["response_format"] = response_format

        effective_timeout: httpx.Timeout | None = None
        if timeout is not None:
            effective_timeout = httpx.Timeout(
                connect=10.0, read=timeout, write=30.0, pool=10.0
            )

        last_exc: Exception | None = None
        for attempt in range(_MAX_RETRIES + 1):
            try:
                response = await self._client.post(
                    "/chat/completions",
                    json=payload,
                    **({"timeout": effective_timeout} if effective_timeout else {}),
                )
            except httpx.TimeoutException as exc:
                raise OpenRouterError(f"Request timed out: {exc}") from exc
            except httpx.RequestError as exc:
                raise OpenRouterError(f"Network error: {exc}") from exc

            status = response.status_code

            if status == 200:
                return self._extract_content(response)

            if status == 401:
                raise AuthenticationError("Invalid or missing OpenRouter API key.")
            if status == 402:
                raise InsufficientCreditsError("Insufficient credits on OpenRouter account.")

            if status in _RETRYABLE_STATUSES:
                if attempt >= _MAX_RETRIES:
                    if status == 429:
                        raise RateLimitError(
                            "Rate limit exceeded after retries. Please wait and try again."
                        )
                    raise ModelUnavailableError(
                        f"Model {model} unavailable (HTTP {status}) after retries."
                    )
                wait = _BACKOFF_BASE ** attempt
                await asyncio.sleep(wait)
                last_exc = OpenRouterError(f"HTTP {status}")
                continue

            # Unexpected error status
            try:
                body = response.text[:500]
            except Exception:
                body = "<unreadable>"
            raise OpenRouterError(f"Unexpected HTTP {status}: {body}")

        raise OpenRouterError(f"All retries failed: {last_exc}")

    def _extract_content(self, response: httpx.Response) -> str:
        """Extract the assistant message content from the API response.

        Args:
            response: The raw httpx response.

        Returns:
            The content string from the first choice.

        Raises:
            InvalidResponseError: If the response shape is unexpected.
        """
        try:
            data = response.json()
        except Exception as exc:
            raise InvalidResponseError(
                f"Response is not valid JSON: {exc}"
            ) from exc

        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise InvalidResponseError(
                f"Unexpected response shape from OpenRouter: {exc}"
            ) from exc

        if content is None:
            raise InvalidResponseError("OpenRouter returned null content.")

        return str(content)

    @staticmethod
    def strip_markdown_fences(text: str) -> str:
        """Remove markdown code fences from LLM output before JSON parsing.

        Args:
            text: Raw LLM response that may contain ```json ... ``` blocks.

        Returns:
            Text with code fences stripped.
        """
        # Remove ```json ... ``` or ``` ... ```
        stripped = re.sub(r"^```(?:json|JSON)?\s*\n?", "", text.strip())
        stripped = re.sub(r"\n?```\s*$", "", stripped.strip())
        return stripped.strip()

    @staticmethod
    def extract_json(text: str) -> Any:
        """Strip markdown fences and parse JSON from LLM output.

        Args:
            text: Raw LLM response string.

        Returns:
            Parsed Python object from JSON.

        Raises:
            InvalidResponseError: If the content is not valid JSON after stripping.
        """
        cleaned = OpenRouterClient.strip_markdown_fences(text)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise InvalidResponseError(
                f"LLM response is not valid JSON after stripping fences: {exc}"
            ) from exc
