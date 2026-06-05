"""Documentation sync checker: warn when code changes lack doc updates."""

from __future__ import annotations

import logging
from typing import Any

from repo_doctor.github_client import GitHubClient

logger = logging.getLogger(__name__)

CODE_EXTENSIONS = {".py", ".js", ".ts", ".go", ".rs", ".java", ".cpp", ".c"}
DOC_PATTERNS = [
    "readme",
    "changelog",
    "docs/",
    "api.md",
    "contributing.md",
    "tutorial",
]

BOT_SIGNATURE = "[repo-doctor]"


class DocSyncChecker:
    """Check that PRs touching code files also update docs."""

    REMINDER_COMMENT = (
        "## 📄 Documentation Sync Reminder\n\n"
        "Hey @{author}! This PR modifies code files but doesn't appear to "
        "touch any documentation "
        "(`README`, `CHANGELOG`, `docs/`, `API.md`, `CONTRIBUTING.md`, tutorials)."
        "\n\nIf your changes affect the public API, user-facing behavior, "
        "or setup instructions, please consider updating the relevant docs too."
        "\n\n> 🤖 _Automated reminder by [repo-doctor]"
        "(https://github.com/DDDQiuyu/repo-doctor)_"
    )

    def __init__(self, gh: GitHubClient, repo_name: str) -> None:
        self._gh = gh
        self._repo_name = repo_name

    def check(self, pr_number: int) -> dict[str, Any]:
        """Check a PR for doc-sync issues.

        Returns a dict with ``code_files``, ``doc_files``, ``needs_docs``,
        and ``commented``.
        """
        files = self._gh.get_pr_files(self._repo_name, pr_number)
        code_files = [f.filename for f in files if any(f.filename.lower().endswith(ext) for ext in CODE_EXTENSIONS)]
        doc_files = [f.filename for f in files if any(pattern in f.filename.lower() for pattern in DOC_PATTERNS)]

        needs_docs = bool(code_files) and not bool(doc_files)

        result: dict[str, Any] = {
            "code_files": code_files,
            "doc_files": doc_files,
            "needs_docs": needs_docs,
            "commented": False,
        }

        if not needs_docs:
            return result

        # Post reminder comment (skip if bot already commented)
        try:
            pr = self._gh.get_pull_request(self._repo_name, pr_number)
            existing = [c.body for c in pr.get_issue_comments()]
            if any(BOT_SIGNATURE in (c or "") for c in existing):
                logger.info("Doc reminder already posted on PR #%d, skipping", pr_number)
                return result
            author = pr.user.login if pr.user else "unknown"
            pr.create_issue_comment(self.REMINDER_COMMENT.format(author=author))
            result["commented"] = True
        except Exception:
            logger.exception("Failed to post doc reminder on PR #%d", pr_number)

        return result
