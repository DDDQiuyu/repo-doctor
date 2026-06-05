"""Tests for the IssueTriage module."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from repo_doctor.triage.classifier import PROMPT_TEMPLATE, IssueTriage


class TestIssueTriage:
    @patch("repo_doctor.triage.classifier.GitHubClient")
    @patch("repo_doctor.triage.classifier.CodexClient")
    def test_triage_classifies_issue(self, mock_codex_cls, mock_gh_cls):
        """Full triage pipeline with a valid Codex response."""
        mock_gh = mock_gh_cls.return_value
        mock_codex = mock_codex_cls.return_value

        # Mock issue
        mock_issue = MagicMock()
        mock_issue.title = "App crashes on startup"
        mock_issue.body = "When I launch the app, it crashes immediately."
        mock_issue.comments = 0
        mock_gh.get_issue.return_value = mock_issue

        # Mock Codex
        mock_codex.chat.return_value = json.dumps(
            {
                "category": "bug",
                "labels": ["bug", "needs-triage"],
                "response": "Thanks for reporting! Can you share a minimal reproduction?",
            }
        )

        triage = IssueTriage(mock_gh, mock_codex, "test/repo")
        result = triage.triage(issue_number=1)

        assert result["category"] == "bug"
        assert result["labels"] == ["bug", "needs-triage"]
        assert result["labeled"] is True
        assert result["commented"] is True
        mock_issue.add_to_labels.assert_called_once_with("bug", "needs-triage")
        mock_issue.create_comment.assert_called_once()

    @patch("repo_doctor.triage.classifier.GitHubClient")
    @patch("repo_doctor.triage.classifier.CodexClient")
    def test_triage_skips_comment_when_already_commented(self, mock_codex_cls, mock_gh_cls):
        """Do not post a response if the issue already has comments."""
        mock_gh = mock_gh_cls.return_value
        mock_codex = mock_codex_cls.return_value

        mock_issue = MagicMock()
        mock_issue.title = "Feature request: dark mode"
        mock_issue.body = "Please add dark mode support."
        mock_issue.comments = 2  # already has comments
        mock_gh.get_issue.return_value = mock_issue

        mock_codex.chat.return_value = json.dumps(
            {
                "category": "feature",
                "labels": ["enhancement"],
                "response": "Great idea! PRs welcome.",
            }
        )

        triage = IssueTriage(mock_gh, mock_codex, "test/repo")
        result = triage.triage(issue_number=2)

        assert result["category"] == "feature"
        assert result["commented"] is False
        mock_issue.create_comment.assert_not_called()

    def test_parse_codex_output_valid_json(self):
        result = IssueTriage._parse_codex_output(json.dumps({"category": "bug", "labels": [], "response": ""}))
        assert result["category"] == "bug"

    def test_parse_codex_output_fallback(self):
        """Fallback returns defaults when Codex output is garbage."""
        result = IssueTriage._parse_codex_output("garbage without json")
        assert result["category"] == "other"
        assert result["labels"] == []
        assert result["response"] == ""

    def test_prompt_template_formats_correctly(self):
        prompt = PROMPT_TEMPLATE.format(title="Bug", body="Details")
        assert "Bug" in prompt
        assert "Details" in prompt
        assert "category" in prompt
