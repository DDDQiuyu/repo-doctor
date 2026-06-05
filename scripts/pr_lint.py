#!/usr/bin/env python3
"""PR Doctor CLI – lint PR descriptions and generate summaries.

Usage:
  pr_lint.py <pr_number>

Environment variables:
  GITHUB_TOKEN      – GitHub personal access token
  GITHUB_REPOSITORY – owner/repo (e.g. DDDQiuyu/repo-doctor)
  OPENAI_API_KEY    – OpenAI API key
  CODEX_MODEL       – override the Codex model (default: codex-latest)
"""

import logging
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from repo_doctor.codex_client import CodexClient  # noqa: E402
from repo_doctor.github_client import GitHubClient  # noqa: E402
from repo_doctor.pr.linter import PRLinter  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python scripts/pr_lint.py <pr_number>", file=sys.stderr)
        sys.exit(1)

    pr_number = int(sys.argv[1])
    repo_name = os.environ.get("GITHUB_REPOSITORY", "")
    if not repo_name:
        print("GITHUB_REPOSITORY is not set", file=sys.stderr)
        sys.exit(1)

    gh = GitHubClient()
    codex = CodexClient()
    linter = PRLinter(gh, codex, repo_name)

    result = linter.lint(pr_number)

    print(result["report"])

    if result["issues"]:
        # Optionally post report as a comment
        try:
            pr = gh.get_pull_request(repo_name, pr_number)
            pr.create_issue_comment(result["report"])
            print("\n---\nReport posted to PR.")
        except Exception:
            print("\n---\nFailed to post report to PR. Make sure the token has write access.")


if __name__ == "__main__":
    main()
