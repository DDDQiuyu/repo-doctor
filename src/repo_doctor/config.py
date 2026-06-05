"""Central configuration loaded from environment variables."""

import os


def _env(key: str, default: str = "") -> str:
    return os.environ.get(key, default)


GITHUB_TOKEN = _env("GITHUB_TOKEN")
GITHUB_REPOSITORY = _env("GITHUB_REPOSITORY", "")
OPENAI_API_KEY = _env("OPENAI_API_KEY")
CODEX_MODEL = _env("CODEX_MODEL", "codex-latest")
