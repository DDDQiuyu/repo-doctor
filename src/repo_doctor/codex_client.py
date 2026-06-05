"""OpenAI Codex API client for AI-powered repository analysis."""

from __future__ import annotations

import logging
from typing import Any

from openai import (
    APIError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from repo_doctor.config import CODEX_MODEL, OPENAI_API_KEY

logger = logging.getLogger(__name__)


class CodexClient:
    """Thin wrapper around the OpenAI Chat Completions API.

    Uses the Codex model by default (configurable via ``CODEX_MODEL``).
    """

    def __init__(self, model: str | None = None) -> None:
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable is not set")

        self._model = model or CODEX_MODEL
        self._client = OpenAI(api_key=OPENAI_API_KEY)

    def chat(self, messages: list[dict[str, str]], **kwargs: Any) -> str:
        """Send a chat-completion request and return the assistant's reply.

        Parameters
        ----------
        messages:
            A list of message dicts with ``role`` and ``content`` keys.

        Returns
        -------
        The text content of the first choice, or an empty string on
        recoverable errors.  Callers should check for empty returns.

        Raises
        ------
        AuthenticationError
            When the API key is invalid (caller should abort).
        """
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=messages,  # type: ignore[arg-type]
                **kwargs,
            )
            choice = response.choices[0]
            return choice.message.content or ""
        except AuthenticationError:
            raise  # Let the caller handle auth failures
        except RateLimitError:
            logger.warning("Codex API rate limit hit, returning empty")
            return ""
        except APITimeoutError:
            logger.warning("Codex API timeout, returning empty")
            return ""
        except APIError as exc:
            logger.error("Codex API error: %s", exc)
            return ""
