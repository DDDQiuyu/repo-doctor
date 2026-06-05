#!/usr/bin/env python3
"""Doc Guard CLI – check PRs for missing doc updates.

Usage:
  doc_check.py <pr_number>

Environment variables:
  GITHUB_TOKEN      – GitHub personal access token
  GITHUB_REPOSITORY – owner/repo (e.g. DDDQiuyu/repo-doctor)
"""

import logging
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from repo_doctor.doc.sync_checker import DocSyncChecker  # noqa: E402
from repo_doctor.github_client import GitHubClient  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python scripts/doc_check.py <pr_number>", file=sys.stderr)
        sys.exit(1)

    pr_number = int(sys.argv[1])
    repo_name = os.environ.get("GITHUB_REPOSITORY", "")
    if not repo_name:
        print("GITHUB_REPOSITORY is not set", file=sys.stderr)
        sys.exit(1)

    gh = GitHubClient()
    checker = DocSyncChecker(gh, repo_name)

    result = checker.check(pr_number)

    print(f"Code files: {result['code_files']}")
    print(f"Doc files:  {result['doc_files']}")
    print(f"Needs docs: {result['needs_docs']}")
    print(f"Commented:  {result['commented']}")


if __name__ == "__main__":
    main()
