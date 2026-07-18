"""LLM wrapper for Mistral — either the free cloud API or a local Ollama model.

The rest of the code only calls `get_llm().complete(system, user)`, so the
backend can be switched with one line in .env (LLM_PROVIDER) without touching
anything else. This is the "G" (generation) in RAG.

Both backends are plain HTTP calls via `requests`. Using the REST API directly
(instead of an SDK) keeps dependencies light and shows exactly what the call
looks like.
"""

from __future__ import annotations

import time

import requests

from . import config

MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"

# Transient network blips (DNS, dropped connection, timeout) are retried.
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 1.5


class LLMError(RuntimeError):
    """Raised when the LLM backend is misconfigured or unreachable."""


def _post_with_retries(url: str, *, headers=None, json=None, timeout=90):
    """POST that retries on transient connection/DNS errors before giving up."""
    last_exc: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return requests.post(url, headers=headers, json=json, timeout=timeout)
        except (requests.ConnectionError, requests.Timeout) as exc:
            last_exc = exc
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_BACKOFF_SECONDS * attempt)
    raise last_exc  # exhausted retries


_NETWORK_HINT = (
    "This is a network error (the host could not be reached), not a code bug.\n"
    "  - Check your internet connection / VPN is up.\n"
    "  - If you are on a corporate network, a proxy may be required. Try, in the\n"
    "    SAME terminal before launching:\n"
    "      $env:HTTPS_PROXY = 'http://your-proxy:port'   (PowerShell)\n"
    "  - Or run fully offline with Ollama: set LLM_PROVIDER=ollama in .env.\n"
    "  - Often it is just a momentary DNS blip — simply try the question again."
)


class _MistralAPI:
    """Uses Mistral's cloud API (free tier)."""

    def __init__(self) -> None:
        if not config.MISTRAL_API_KEY:
            raise LLMError(
                "LLM_PROVIDER is 'mistral_api' but MISTRAL_API_KEY is empty.\n"
                "Get a free key at https://console.mistral.ai/ and put it in .env"
            )
        self._model = config.MISTRAL_MODEL
        self._headers = {
            "Authorization": f"Bearer {config.MISTRAL_API_KEY}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def complete(self, system: str, user: str) -> str:
        payload = {
            "model": self._model,
            "temperature": config.TEMPERATURE,
            "max_tokens": config.MAX_TOKENS,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        try:
            resp = _post_with_retries(
                MISTRAL_API_URL, headers=self._headers, json=payload, timeout=90
            )
            resp.raise_for_status()
        except requests.HTTPError as exc:
            detail = ""
            try:
                detail = resp.text[:300]
            except Exception:  # noqa: BLE001
                pass
            raise LLMError(
                f"Mistral API returned an error: {exc}\n{detail}\n"
                "(A 401 means a bad/missing API key; a 429 means you hit the "
                "free-tier rate limit — wait a moment and retry.)"
            ) from exc
        except requests.RequestException as exc:
            raise LLMError(
                f"Could not reach the Mistral API after {MAX_RETRIES} tries.\n"
                f"{_NETWORK_HINT}\n\nDetails: {exc}"
            ) from exc

        return resp.json()["choices"][0]["message"]["content"].strip()


class _Ollama:
    """Uses a local Mistral model served by Ollama (fully offline)."""

    def __init__(self) -> None:
        self._url = f"{config.OLLAMA_BASE_URL}/api/chat"
        self._model = config.OLLAMA_MODEL

    def complete(self, system: str, user: str) -> str:
        payload = {
            "model": self._model,
            "stream": False,
            "options": {"temperature": config.TEMPERATURE},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        try:
            resp = _post_with_retries(self._url, json=payload, timeout=120)
            resp.raise_for_status()
        except requests.RequestException as exc:
            raise LLMError(
                f"Could not reach Ollama at {self._url}.\n"
                "Is Ollama running? Try:  ollama pull mistral  &&  ollama serve\n"
                f"Original error: {exc}"
            ) from exc
        return resp.json()["message"]["content"].strip()


def get_llm():
    """Factory: return the configured LLM backend."""
    provider = config.LLM_PROVIDER
    if provider == "mistral_api":
        return _MistralAPI()
    if provider == "ollama":
        return _Ollama()
    raise LLMError(
        f"Unknown LLM_PROVIDER '{provider}'. Use 'mistral_api' or 'ollama'."
    )
