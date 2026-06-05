"""Tests for the Codex client."""

from unittest.mock import MagicMock, patch

import pytest
from openai import AuthenticationError

import repo_doctor.codex_client as cc_mod
from repo_doctor.codex_client import CodexClient


class TestCodexClient:
    """Test the Codex AI client."""

    def test_init_requires_api_key(self):
        cc_mod.OPENAI_API_KEY = ""
        with pytest.raises(ValueError, match="OPENAI_API_KEY"):
            CodexClient()

    def test_init_with_env_key(self):
        cc_mod.OPENAI_API_KEY = "sk-test"
        client = CodexClient()
        assert client._model == "codex-latest"

    def test_init_custom_model(self):
        cc_mod.OPENAI_API_KEY = "sk-test"
        client = CodexClient(model="gpt-4o")
        assert client._model == "gpt-4o"

    def test_chat_returns_content(self):
        cc_mod.OPENAI_API_KEY = "sk-test"
        client = CodexClient()

        mock_choice = MagicMock()
        mock_choice.message.content = "Hello, world!"
        mock_response = MagicMock()
        mock_response.choices = [mock_choice]

        with patch.object(client._client.chat.completions, "create", return_value=mock_response):
            result = client.chat([{"role": "user", "content": "Hi"}])
        assert result == "Hello, world!"

    def test_chat_handles_empty_content(self):
        cc_mod.OPENAI_API_KEY = "sk-test"
        client = CodexClient()

        mock_choice = MagicMock()
        mock_choice.message.content = None
        mock_response = MagicMock()
        mock_response.choices = [mock_choice]

        with patch.object(client._client.chat.completions, "create", return_value=mock_response):
            result = client.chat([{"role": "user", "content": "Hi"}])
        assert result == ""

    def test_chat_auth_error_propagates(self):
        cc_mod.OPENAI_API_KEY = "sk-test"
        client = CodexClient()

        mock_resp = MagicMock()
        mock_resp.request = MagicMock()

        with (
            patch.object(
                client._client.chat.completions,
                "create",
                side_effect=AuthenticationError("Invalid API key", response=mock_resp, body=None),
            ),
            pytest.raises(AuthenticationError),
        ):
            client.chat([{"role": "user", "content": "Hi"}])
