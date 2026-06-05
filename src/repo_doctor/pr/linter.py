"""PR linting: validate descriptions and generate AI-powered summaries."""

from __future__ import annotations

import logging
import re
from typing import Any

from repo_doctor.codex_client import CodexClient
from repo_doctor.github_client import GitHubClient

logger = logging.getLogger(__name__)

BOT_SIGNATURE = "[repo-doctor]"

SUMMARY_PROMPT = """
You are a code-review assistant. Given the PR diff below, write a concise
summary (3-5 bullet points) explaining what changed and why. Use plain
English. Keep it under 300 words.

PR title: {title}
PR diff:
{diff}
"""


class PRLinter:
    """Lint PR descriptions and generate AI summaries when needed."""

    MIN_DESC_LENGTH = 50

    def __init__(self, gh: GitHubClient, codex: CodexClient, repo_name: str) -> None:
        self._gh = gh
        self._codex = codex
        self._repo_name = repo_name

    def lint(self, pr_number: int) -> dict[str, Any]:
        """Run the PR linting pipeline.

        Returns a dict with ``issues`` (list of problem descriptions) and
        ``report`` (Markdown string).
        """
        pr = self._gh.get_pull_request(self._repo_name, pr_number)
        desc = pr.body or ""
        issues: list[str] = []

        # 1. Description length
        desc_len = len(desc.strip())
        if desc_len < self.MIN_DESC_LENGTH:
            issues.append(f"PR description is too short ({desc_len} chars, " f"minimum {self.MIN_DESC_LENGTH})")

        # 2. Issue reference
        if not re.search(
            r"(?:fixes|closes|resolves)\s+(?:#\d+|https?://github\.com/\S+/issues/\d+)",
            desc,
            re.IGNORECASE,
        ):
            issues.append("No linked issue found. Consider adding `fixes #NNN` " "or `closes #NNN`.")

        # 3. Test section
        test_keywords = ["test", "testing", "verify", "how to test"]
        if not any(kw.lower() in desc.lower() for kw in test_keywords):
            issues.append("No testing instructions found. " "Please describe how to verify the changes.")

        return {
            "issues": issues,
            "report": self.format_report(pr, issues),
        }

    def format_report(self, pr: Any, issues: list[str]) -> str:
        """Generate a Markdown report for the PR."""
        report_lines = ["## 🤖 PR Doctor Report\n"]
        if not issues:
            report_lines.append("✅ All checks passed!\n")
            return "\n".join(report_lines)

        report_lines.append("### Issues Found\n")
        for issue in issues:
            report_lines.append(f"- ⚠️ {issue}")

        # Generate AI summary if description is too short
        if any("too short" in i for i in issues):
            report_lines.append("\n### AI-Generated Summary\n")
            try:
                files = self._gh.get_pr_files(self._repo_name, pr.number)
                diff_text = "\n".join(
                    f"```diff\n# {f.filename}\n" f"{f.patch or '(binary / no patch)'}\n```" for f in files[:20]
                )
                if diff_text:
                    summary = self._codex.chat(
                        [
                            {
                                "role": "user",
                                "content": SUMMARY_PROMPT.format(title=pr.title, diff=diff_text[:15000]),
                            }
                        ]
                    )
                    report_lines.append(summary or "_Unable to generate summary._")
            except Exception:
                logger.exception("Failed to generate PR summary")
                report_lines.append("_Failed to generate AI summary._")

        return "\n".join(report_lines)

    def post_report(self, pr_number: int, report: str) -> bool:
        """Post the lint report as a PR comment, skipping if already posted.

        Returns True if a new comment was created, False otherwise.
        """
        try:
            pr = self._gh.get_pull_request(self._repo_name, pr_number)
            existing = [c.body for c in pr.get_issue_comments()]
            if any(BOT_SIGNATURE in (c or "") for c in existing):
                logger.info(
                    "PR Doctor report already posted on PR #%d, skipping",
                    pr_number,
                )
                return False
            pr.create_issue_comment(report)
            return True
        except Exception:
            logger.exception("Failed to post report on PR #%d", pr_number)
            return False
