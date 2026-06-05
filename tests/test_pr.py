"""Tests for the PRLinter module."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from repo_doctor.pr.linter import PRLinter


class TestPRLinter:
    @patch("repo_doctor.pr.linter.GitHubClient")
    @patch("repo_doctor.pr.linter.CodexClient")
    def test_valid_pr_passes_all_checks(self, mock_codex_cls, mock_gh_cls):
        """A well-written PR description passes all lint checks."""
        mock_gh = mock_gh_cls.return_value
        mock_codex = mock_codex_cls.return_value

        mock_pr = MagicMock()
        mock_pr.number = 1
        mock_pr.title = "Fix login timeout"
        mock_pr.body = (
            "This PR fixes the login timeout issue by increasing the session TTL.\n\n"
            "## Testing\n"
            "1. Log in and verify session lasts >2 hours.\n\n"
            "fixes #42"
        )
        mock_gh.get_pull_request.return_value = mock_pr

        linter = PRLinter(mock_gh, mock_codex, "test/repo")
        result = linter.lint(pr_number=1)

        assert result["issues"] == []
        mock_codex.chat.assert_not_called()

    @patch("repo_doctor.pr.linter.GitHubClient")
    @patch("repo_doctor.pr.linter.CodexClient")
    def test_short_description_triggers_ai_summary(self, mock_codex_cls, mock_gh_cls):
        """If the description is too short, Codex generates a summary."""
        mock_gh = mock_gh_cls.return_value
        mock_codex = mock_codex_cls.return_value

        mock_pr = MagicMock()
        mock_pr.number = 2
        mock_pr.title = "Fix"
        mock_pr.body = "fix"  # very short
        mock_gh.get_pull_request.return_value = mock_pr

        mock_file = MagicMock()
        mock_file.filename = "app.py"
        mock_file.patch = "+ print('hello')"
        mock_gh.get_pr_files.return_value = [mock_file]

        mock_codex.chat.return_value = "- Added print statement for debugging"

        linter = PRLinter(mock_gh, mock_codex, "test/repo")
        result = linter.lint(pr_number=2)

        assert len(result["issues"]) >= 2  # short desc + no issue link + no tests
        assert "AI-Generated Summary" in result["report"]
        assert "print statement" in result["report"]

    @patch("repo_doctor.pr.linter.GitHubClient")
    @patch("repo_doctor.pr.linter.CodexClient")
    def test_missing_issue_link_detected(self, mock_codex_cls, mock_gh_cls):
        """PR without 'fixes #NNN' triggers an issue."""
        mock_gh = mock_gh_cls.return_value
        mock_codex = mock_codex_cls.return_value

        mock_pr = MagicMock()
        mock_pr.number = 3
        mock_pr.title = "Refactor utils"
        mock_pr.body = (
            "Refactored utility functions for better readability.\n\n" "## Testing\n" "All existing tests pass."
        )
        mock_gh.get_pull_request.return_value = mock_pr

        linter = PRLinter(mock_gh, mock_codex, "test/repo")
        result = linter.lint(pr_number=3)

        issue_texts = [i.lower() for i in result["issues"]]
        assert any("issue" in t for t in issue_texts)

    def test_format_report_all_ok(self):
        linter = PRLinter(MagicMock(), MagicMock(), "test/repo")
        mock_pr = MagicMock()
        report = linter.format_report(mock_pr, [])
        assert "All checks passed" in report

    def test_format_report_with_issues(self):
        linter = PRLinter(MagicMock(), MagicMock(), "test/repo")
        mock_pr = MagicMock()
        report = linter.format_report(mock_pr, ["Too short"])
        assert "Issues Found" in report
        assert "Too short" in report
