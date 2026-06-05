"""Tests for the central configuration module."""

from importlib import reload

import repo_doctor.config as config_module


class TestConfig:
    """Test config loading from environment variables."""

    def test_defaults(self, monkeypatch):
        monkeypatch.delenv("GITHUB_TOKEN", raising=False)
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("GITHUB_REPOSITORY", raising=False)
        monkeypatch.delenv("CODEX_MODEL", raising=False)
        reload(config_module)

        assert config_module.GITHUB_TOKEN == ""
        assert config_module.GITHUB_REPOSITORY == ""
        assert config_module.OPENAI_API_KEY == ""
        assert config_module.CODEX_MODEL == "codex-latest"

    def test_env_values(self, monkeypatch):
        monkeypatch.setenv("GITHUB_TOKEN", "ghp_test123")
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test456")
        monkeypatch.setenv("GITHUB_REPOSITORY", "owner/repo")
        monkeypatch.setenv("CODEX_MODEL", "gpt-4o")
        reload(config_module)

        assert config_module.GITHUB_TOKEN == "ghp_test123"
        assert config_module.OPENAI_API_KEY == "sk-test456"
        assert config_module.GITHUB_REPOSITORY == "owner/repo"
        assert config_module.CODEX_MODEL == "gpt-4o"
