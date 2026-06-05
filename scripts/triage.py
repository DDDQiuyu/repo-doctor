#!/usr/bin/env python3
"""Issue Triage CLI – run issue classification and auto-response.

Usage:
  triage.py <issue_number>

Environment variables:
  GITHUB_TOKEN      – GitHub personal access token
  GITHUB_REPOSITORY – owner/repo (e.g. DDDQiuyu/repo-doctor)
  OPENAI_API_KEY    – OpenAI API key
  CODEX_MODEL       – override the Codex model (default: codex-latest)
"""

import logging
import os
import sys

# Allow running via `python scripts/triage.py` without installing the package
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from repo_doctor.codex_client import CodexClient  # noqa: E402
from repo_doctor.github_client import GitHubClient  # noqa: E402
from repo_doctor.triage.classifier import IssueTriage  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python scripts/triage.py <issue_number>", file=sys.stderr)
        sys.exit(1)

    issue_number = int(sys.argv[1])
    repo_name = os.environ.get("GITHUB_REPOSITORY", "")
    if not repo_name:
        print("GITHUB_REPOSITORY is not set", file=sys.stderr)
        sys.exit(1)

    gh = GitHubClient()
    codex = CodexClient()
    triage = IssueTriage(gh, codex, repo_name)

    result = triage.triage(issue_number)
    print(f"Category: {result['category']}")
    print(f"Labels:   {result['labels']}")
    print(f"Labeled:  {result['labeled']}")
    print(f"Replied:  {result['commented']}")


if __name__ == "__main__":
    main()
